"""Focused tests for the installed Smart Router token usage reporter."""
from __future__ import annotations

import importlib.util
import io
from unittest.mock import patch
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
REPORT_PATH = ROOT / "global" / ".agents" / "skills" / "smart-router" / "scripts" / "token_report.py"
SPEC = importlib.util.spec_from_file_location("token_report", REPORT_PATH)
token_report = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(token_report)


def rollout(path: Path, meta: dict, root_turn_id: str, model: str, usage: dict) -> None:
    """Write the smallest valid rollout fixture for one root or child session."""
    records = [
        {"type": "session_meta", "payload": meta},
        {"type": "turn_context", "payload": {"root_turn_id": root_turn_id, "model": model}},
        {"type": "token_usage_record", "payload": {
            "root_turn_id": root_turn_id,
            "session_id": "root-session",
            "usage": usage,
        }},
    ]
    path.write_text("\n".join(json.dumps(record) for record in records) + "\n", encoding="utf-8")


class TokenReportTest(unittest.TestCase):
    def test_reports_real_subagent_identity_and_estimates(self):
        with tempfile.TemporaryDirectory() as tmp:
            sessions = Path(tmp)
            root_turn_id = "turn-1"
            rollout(sessions / "rollout-root.jsonl", {"id": "root-session"}, root_turn_id,
                    "gpt-5.6-terra", {"input_tokens": 1_000_000, "cached_input_tokens": 500_000,
                                        "output_tokens": 100_000, "total_tokens": 1_100_000})
            rollout(sessions / "rollout-child.jsonl", {
                "id": "child-session", "agent_role": "explorer", "agent_nickname": "Ampere",
                "agent_path": "/root/token_log_analysis",
            }, root_turn_id, "gpt-5.6-luna", {
                "input_tokens": 100_000, "cached_input_tokens": 50_000,
                "output_tokens": 10_000, "total_tokens": 110_000,
            })
            rows = token_report.report(sessions, root_turn_id)

        self.assertEqual([row["agent"] for row in rows], ["root", "token_log_analysis · explorer (Ampere)"])
        root = rows[0]
        self.assertEqual(root["cache_hit_rate"], 0.5)
        self.assertAlmostEqual(root["estimated_usd"], 2.3)
        self.assertAlmostEqual(root["estimated_credits"], 57.5)
        self.assertNotEqual(rows[0]["agent"], rows[1]["agent"])

    def test_unknown_model_is_explicitly_unpriced(self):
        result = token_report.estimate({"input_tokens": 10, "cached_input_tokens": 4, "output_tokens": 2}, "unknown")
        self.assertEqual(result, {"cache_hit_rate": 0.4})

    def test_current_models_use_official_api_and_credit_rates(self):
        usage = {"input_tokens": 1_000_000, "cached_input_tokens": 100_000, "output_tokens": 100_000}
        self.assertEqual(token_report.estimate(usage, "gpt-6.3-astra")["estimated_usd"], 11.24)
        self.assertEqual(token_report.estimate(usage, "gpt-6.3-astra")["estimated_credits"], 281.0)
        self.assertEqual(token_report.estimate(usage, "gpt-6.2-sol")["estimated_usd"], 2.81)
        self.assertEqual(token_report.estimate(usage, "gpt-6.1-terra")["estimated_credits"], 35.125)
        self.assertEqual(token_report.estimate(usage, "gpt-6-luna")["estimated_usd"], 0.141)

    def test_compact_report_does_not_claim_full_share_with_unknown_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            sessions = Path(tmp) / "sessions"
            sessions.mkdir()
            rollout(sessions / "rollout-known.jsonl", {"id": "known"}, "turn-1", "gpt-6-luna",
                    {"input_tokens": 100, "output_tokens": 10, "total_tokens": 110})
            rollout(sessions / "rollout-unknown.jsonl", {"id": "unknown"}, "turn-1", "not-priced",
                    {"input_tokens": 100, "output_tokens": 10, "total_tokens": 110})
            rows = token_report.report(sessions, "turn-1")
            self.assertEqual(len(rows), 2)
            self.assertIsNone(rows[1].get("estimated_credits"))

            argv = ["token_report.py", "--root-turn-id", "turn-1", "--codex-home", tmp, "--cwd", tmp]
            output = io.StringIO()
            with patch("sys.argv", argv), redirect_stdout(output):
                self.assertEqual(token_report.main(), 0)
            self.assertIn("| Tokens | Credits | 任务占比 |", output.getvalue())
            self.assertNotIn("100.0%", output.getvalue())

    def test_compact_json_thread_selection_and_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            sessions = Path(tmp)
            events = [
                {"type": "session_meta", "payload": {"id": "a", "agent_path": "/root/check"}},
                {"type": "turn_context", "payload": {"root_turn_id": "z", "cwd": tmp}},
                {"type": "turn_context", "payload": {"root_turn_id": "a", "cwd": tmp}},
                {"type": "token_usage_record", "payload": {"root_turn_id": "a", "response_id": "r",
                    "model": "gpt-6-luna", "usage": {"input_tokens": 50}}},
            ]
            data = "\n".join(json.dumps(e, separators=(",", ":")) for e in events) + '\n{"type":"turn_context"'
            for suffix in ("a", "copy"):
                (sessions / f"rollout-{suffix}.jsonl").write_text(data, encoding="utf-8")
            self.assertEqual(token_report.newest_root_turn(sessions, sessions, "a"), "a")
            rows = token_report.report(sessions, "a")
            self.assertEqual([(r["agent"], r["input_tokens"]) for r in rows], [("check", 50)])

    def test_quota_budget_reads_project_before_global(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            project = Path(tmp) / "project"
            (home / ".codex").mkdir(parents=True)
            (project / ".codex").mkdir(parents=True)
            (home / ".codex" / "smart-router.toml").write_text("quota_budget_credits = 100\n", encoding="utf-8")
            (project / ".codex" / "smart-router.toml").write_text("quota_budget_credits = 25\n", encoding="utf-8")
            self.assertEqual(token_report.quota_budget(project, home / ".codex"), 25.0)

if __name__ == "__main__":
    unittest.main()
