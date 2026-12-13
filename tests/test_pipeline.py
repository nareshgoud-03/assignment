"""Automated test suite for the Mental Wellness Crisis Response SOP Pipeline."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

from click.testing import CliRunner

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from crisis_sop.agents import ComplianceReviewerAgent, RubricEvaluatorAgent
from crisis_sop.chapters import CHAPTER_SPECS, get_chapter_map
from crisis_sop.cli import main as cli_main
from crisis_sop.config import PipelineConfig, RUBRIC_DIMENSIONS
from crisis_sop.models import ChapterDraft, SyntheticScenario
from crisis_sop.pipeline import SOPPipelineOrchestrator
from crisis_sop.providers.base import LLMRequest
from crisis_sop.providers.gemini_provider import GeminiProvider
from crisis_sop.providers.mock_provider import DeterministicMockProvider
from crisis_sop.providers.openai_provider import OpenAICompatibleProvider
from crisis_sop.scenarios import REQUIRED_SYNTHETIC_MARKER, ScenarioRepository
from crisis_sop.sources import SourceRegistry
from crisis_sop.transcript_export import export_jsonl_transcript, redact_secrets


class TestSourcesAndScenarios(unittest.TestCase):
    def test_sources_registry_integrity(self) -> None:
        registry = SourceRegistry.load_default()
        all_sources = registry.all_sources()
        self.assertGreaterEqual(len(all_sources), 10)
        for src in all_sources:
            self.assertTrue(src.source_id.startswith("SRC-"))
            self.assertTrue(src.url.startswith("https://"))
            self.assertTrue(src.publication_date)
            self.assertTrue(src.provision_or_page)

        # Ensure every chapter's required_sources exist in the registry
        for ch in CHAPTER_SPECS:
            for req in ch.required_sources:
                self.assertTrue(
                    registry.contains(req),
                    f"Chapter {ch.chapter_id} references unknown required source {req}",
                )

    def test_synthetic_scenarios_require_marker(self) -> None:
        repo = ScenarioRepository.load_default()
        self.assertEqual(len(repo.all_scenarios()), 6)
        bad_scenario = SyntheticScenario(
            scenario_id="SCN-BAD",
            title="Invalid",
            synthetic_marker="REAL_DATA",
            persona_name="Nobody",
            role_context="Test",
            setting="Test",
            presenting_indicators=[],
            risk_factors=[],
            privacy_constraints=[],
            expected_tier="Tier 1",
            expected_citations=[],
            expected_actions=[],
        )
        with self.assertRaises(ValueError):
            ScenarioRepository([bad_scenario])


class TestDeterministicPipeline(unittest.TestCase):
    def test_rubric_weights_sum_to_one(self) -> None:
        total = sum(d.weight for d in RUBRIC_DIMENSIONS)
        self.assertAlmostEqual(total, 1.0, places=6)

    def test_mock_pipeline_is_reproducible_and_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp1, tempfile.TemporaryDirectory() as tmp2:
            out1 = Path(tmp1) / "run1"
            out2 = Path(tmp2) / "run2"

            res1 = SOPPipelineOrchestrator(
                PipelineConfig(provider="mock", output_dir=out1, deterministic=True)
            ).generate_sop()
            res2 = SOPPipelineOrchestrator(
                PipelineConfig(provider="mock", output_dir=out2, deterministic=True)
            ).generate_sop()

            self.assertTrue(res1.all_passed)
            self.assertGreaterEqual(res1.overall_score, 85.0)
            self.assertEqual(len(res1.drafts), 8)

            # Byte-identical reproducibility across independent runs
            self.assertEqual(
                (out1 / "SOP_MASTER.md").read_text(encoding="utf-8"),
                (out2 / "SOP_MASTER.md").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                (out1 / "agent_trace.jsonl").read_text(encoding="utf-8"),
                (out2 / "agent_trace.jsonl").read_text(encoding="utf-8"),
            )

    def test_compliance_and_rubric_reject_flawed_draft(self) -> None:
        registry = SourceRegistry.load_default()
        provider = DeterministicMockProvider()
        reviewer = ComplianceReviewerAgent(provider)
        evaluator = RubricEvaluatorAgent(provider)
        spec = get_chapter_map()["CH-04"]

        flawed = ChapterDraft(
            chapter_id="CH-04",
            title=spec.title,
            revision=0,
            markdown_content=(
                "## Draft\n"
                "Staff must obtain a signed no-suicide contract and cite [SRC-FAKE-999].\n"
            ),
            cited_source_ids=["SRC-FAKE-999"],
            word_count=12,
        )
        comp = reviewer.review_chapter(spec=spec, draft=flawed, registry=registry)
        self.assertFalse(comp.passed)
        self.assertGreaterEqual(comp.critical_count, 2)
        self.assertIn("SRC-FAKE-999", comp.unknown_citations)

        rubric = evaluator.evaluate_chapter(spec=spec, draft=flawed, compliance=comp)
        self.assertFalse(rubric.passed)
        self.assertGreater(len(rubric.revision_directives), 0)

    def test_scenario_drills_cover_all_six_scenarios(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            orch = SOPPipelineOrchestrator(
                PipelineConfig(provider="mock", output_dir=out_dir, deterministic=True)
            )
            orch.generate_sop()
            results = orch.simulate_scenarios(
                sop_path=out_dir / "SOP_MASTER.md",
                scenario_selector="all",
                output_dir=out_dir,
            )
            self.assertEqual(len(results), 6)
            self.assertTrue(all(r.passed for r in results))
            part2 = next(r for r in results if r.scenario_id == "SCN-004")
            self.assertEqual(part2.assigned_tier, "Tier 4")
            self.assertIn("SRC-42CFR-2-51", part2.applicable_citations)
            self.assertIn("DENIED", part2.privacy_disclosure_decision)


class TestCLIAndTranscriptExport(unittest.TestCase):
    def test_cli_end_to_end(self) -> None:
        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "cli_out"
            gen = runner.invoke(
                cli_main,
                ["generate", "--provider", "mock", "--output-dir", str(out_dir)],
            )
            self.assertEqual(gen.exit_code, 0, msg=gen.output)
            self.assertTrue((out_dir / "SOP_MASTER.md").exists())

            ev = runner.invoke(
                cli_main,
                ["evaluate", "--provider", "mock", "--target-dir", str(out_dir)],
            )
            self.assertEqual(ev.exit_code, 0, msg=ev.output)

            sim = runner.invoke(
                cli_main,
                [
                    "simulate",
                    "--provider",
                    "mock",
                    "--sop-path",
                    str(out_dir / "SOP_MASTER.md"),
                    "--output-dir",
                    str(out_dir),
                ],
            )
            self.assertEqual(sim.exit_code, 0, msg=sim.output)
            self.assertTrue((out_dir / "scenario_drill_report.md").exists())

            srcs = runner.invoke(cli_main, ["sources"])
            self.assertEqual(srcs.exit_code, 0, msg=srcs.output)
            self.assertIn("SRC-SAMHSA-2025", srcs.output)

    def test_transcript_secret_redaction(self) -> None:
        raw = "Authorization: Bearer abcdefghijklmnopqrstuvwxyz123456 and sk-testsecretkey1234567890"
        cleaned = redact_secrets(raw)
        self.assertNotIn("abcdefghijklmnopqrstuvwxyz", cleaned)
        self.assertNotIn("sk-testsecretkey", cleaned)
        self.assertIn("[REDACTED_SECRET]", cleaned)

        with tempfile.TemporaryDirectory() as tmp:
            src_jsonl = Path(tmp) / "raw.jsonl"
            src_jsonl.write_text(
                json.dumps({"role": "user", "text": "hello AIzaSyDummySecretToken1234567890"}) + "\n",
                encoding="utf-8",
            )
            dest = Path(tmp) / "log_out"
            out = export_jsonl_transcript(
                source_jsonl=src_jsonl,
                dest_dir=dest,
                conversation_id="test-conv-1",
            )
            exported_text = out["jsonl"].read_text(encoding="utf-8")
            self.assertNotIn("AIzaSyDummySecretToken", exported_text)
            self.assertIn("[REDACTED_SECRET]", exported_text)

    def test_placeholder_api_keys_fail_cleanly(self) -> None:
        req = LLMRequest(system_prompt="sys", user_prompt="usr", agent_role="PolicyArchitectAgent", stage="plan")
        with self.assertRaises(RuntimeError) as ctx_g:
            GeminiProvider(api_key="your-key-here").generate(req)
        self.assertIn("placeholder", str(ctx_g.exception))

        with self.assertRaises(RuntimeError) as ctx_o:
            OpenAICompatibleProvider(api_key="your-key-here").generate(req)
        self.assertIn("placeholder", str(ctx_o.exception))


if __name__ == "__main__":
    unittest.main()
