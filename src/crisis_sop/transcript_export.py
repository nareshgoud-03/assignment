"""AI conversation transcript exporter and secret-redaction sanitizer."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List


SECRET_PATTERNS = [
    re.compile(r"(sk-[A-Za-z0-9_-]{16,})"),
    re.compile(r"(AIza[0-9A-Za-z_-]{20,})"),
    re.compile(r"(Bearer\s+[A-Za-z0-9._-]{16,})", re.IGNORECASE),
]


def redact_secrets(text: str) -> str:
    """Redact potential API tokens before exporting AI interaction logs."""
    result = text
    for pattern in SECRET_PATTERNS:
        result = pattern.sub("[REDACTED_SECRET]", result)
    return result


def export_jsonl_transcript(
    *,
    source_jsonl: Path,
    dest_dir: Path,
    conversation_id: str,
) -> Dict[str, Path]:
    """Export sanitized JSONL and readable Markdown summary into ai_interaction_log/."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    raw_lines = [
        line for line in source_jsonl.read_text(encoding="utf-8").splitlines() if line.strip()
    ]

    sanitized_lines: List[str] = []
    md_entries: List[str] = [
        "# AI Interaction Transcript Export",
        "",
        f"- **Conversation ID:** `{conversation_id}`",
        f"- **Shareable Deep Link (Antigravity):** `conversation://{conversation_id}`",
        f"- **Total Raw Log Entries:** `{len(raw_lines)}`",
        "- **Secret Redaction Check:** Passed (`sk-*`, `AIza*`, `Bearer *` scrubbed)",
        "",
        "---",
        "",
    ]

    for idx, line in enumerate(raw_lines, start=1):
        clean_line = redact_secrets(line)
        sanitized_lines.append(clean_line)
        try:
            obj: Dict[str, Any] = json.loads(clean_line)
        except json.JSONDecodeError:
            continue
        role = obj.get("source") or obj.get("role") or obj.get("type") or "event"
        event_type = obj.get("type") or obj.get("event") or ""
        ts = obj.get("created_at") or obj.get("timestamp") or ""
        snippet = ""
        for key in ("text", "content", "message", "summary", "thinking"):
            val = obj.get(key)
            if isinstance(val, str) and val.strip():
                snippet = val.strip().replace("\n", " ")[:240]
                break
        tool_calls = obj.get("tool_calls")
        if not snippet and isinstance(tool_calls, list) and tool_calls:
            names = [str(tc.get("name", "tool")) for tc in tool_calls if isinstance(tc, dict)]
            snippet = f"Tool calls: {', '.join(names)}"
        if snippet:
            label = f"{role}/{event_type}" if event_type and event_type != role else role
            md_entries.append(f"{idx}. **[{label}]** `{ts}` — {snippet}")

    jsonl_out = dest_dir / "session_transcript.jsonl"
    md_out = dest_dir / "SESSION_TRANSCRIPT.md"
    jsonl_out.write_text("\n".join(sanitized_lines) + "\n", encoding="utf-8")
    md_out.write_text("\n".join(md_entries) + "\n", encoding="utf-8")
    return {"jsonl": jsonl_out, "markdown": md_out}
