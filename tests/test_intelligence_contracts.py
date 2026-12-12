"""Validation tests for Intelligence Plane machine contracts."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from jsonschema import Draft202012Validator, FormatChecker  # noqa: E402
from validate_contracts import SCHEMAS, load, semantic_errors, validate_path  # noqa: E402


class IntelligenceContractTests(unittest.TestCase):
    KINDS = (
        "task-envelope", "agent-assignment", "agent-message", "task-event",
        "agent-result", "memory-snapshot", "memory-change-proposal",
    )

    def test_all_intelligence_schemas_are_valid_json_schemas(self):
        for kind in self.KINDS:
            with self.subTest(kind=kind):
                Draft202012Validator.check_schema(load(SCHEMAS[kind]))

    def test_positive_and_negative_fixtures_are_executable_contracts(self):
        valid_dir = ROOT / "contracts/examples/valid"
        invalid_dir = ROOT / "contracts/examples/invalid"
        for kind in self.KINDS:
            with self.subTest(kind=kind, fixture="valid"):
                validate_path(valid_dir / f"{kind}.valid.json", expected_valid=True)
            with self.subTest(kind=kind, fixture="invalid"):
                validate_path(invalid_dir / f"{kind}.invalid.json", expected_valid=False)

    def test_agent_message_expiry_cannot_precede_send_time(self):
        data = load(ROOT / "contracts/examples/valid/agent-message.valid.json")
        data["expiresAt"] = "2026-12-12T17:00:00Z"
        self.assertTrue(semantic_errors("agent-message", data))

    def test_task_event_rejects_impossible_state_transition(self):
        data = load(ROOT / "contracts/examples/valid/task-event.valid.json")
        data["toState"] = "COMPLETED"
        self.assertTrue(semantic_errors("task-event", data))

    def test_accepted_main_snapshot_cannot_mix_commit_revisions(self):
        data = load(ROOT / "contracts/examples/valid/memory-snapshot.valid.json")
        data["files"][0]["sourceCommitSha"] = "a" * 40
        self.assertTrue(semantic_errors("memory-snapshot", data))

    def test_memory_change_proposal_requires_patron_approval(self):
        data = load(ROOT / "contracts/examples/valid/memory-change-proposal.valid.json")
        data["patronApprovalRequired"] = False
        schema = load(SCHEMAS["memory-change-proposal"])
        errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(data))
        self.assertTrue(errors)


if __name__ == "__main__":
    unittest.main()
