"""Unit tests for the GitHub provider adapter transport."""
from __future__ import annotations

import io
import json
import os
import sys
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from adapters.github.patron_approval import fetch_github_json  # noqa: E402


class GitHubAdapterTransportTests(unittest.TestCase):
    def test_fetch_github_json_sends_read_only_identity_and_optional_token(self):
        payload = {"full_name": "owner/repository"}
        response = io.BytesIO(json.dumps(payload).encode("utf-8"))
        with patch.dict(os.environ, {"GITHUB_TOKEN": "test-read-token"}):
            with patch(
                "adapters.github.patron_approval.urllib.request.urlopen",
                return_value=response,
            ) as urlopen:
                result = fetch_github_json("https://api.github.com/repos/owner/repository")

        self.assertEqual(payload, result)
        request = urlopen.call_args.args[0]
        self.assertEqual("Bearer test-read-token", request.get_header("Authorization"))
        self.assertEqual("application/vnd.github+json", request.get_header("Accept"))
        self.assertEqual("mo-chen-standard-audit-validator", request.get_header("User-agent"))
        self.assertEqual(15, urlopen.call_args.kwargs["timeout"])

    def test_fetch_github_json_works_without_token_for_public_read(self):
        response = io.BytesIO(b'{"ok": true}')
        with patch.dict(os.environ, {}, clear=True):
            with patch(
                "adapters.github.patron_approval.urllib.request.urlopen",
                return_value=response,
            ) as urlopen:
                result = fetch_github_json("https://api.github.com/repos/owner/repository")

        self.assertEqual({"ok": True}, result)
        request = urlopen.call_args.args[0]
        self.assertIsNone(request.get_header("Authorization"))

    def test_fetch_github_json_rejects_non_object_response(self):
        response = io.BytesIO(b'["not", "an", "object"]')
        with patch(
            "adapters.github.patron_approval.urllib.request.urlopen",
            return_value=response,
        ):
            with self.assertRaisesRegex(ValueError, "non-object JSON response"):
                fetch_github_json("https://api.github.com/repos/owner/repository")

    def test_fetch_github_json_wraps_network_failures(self):
        with patch(
            "adapters.github.patron_approval.urllib.request.urlopen",
            side_effect=OSError("connection refused"),
        ):
            with self.assertRaisesRegex(ValueError, "cannot verify PATRON approval"):
                fetch_github_json("https://api.github.com/repos/owner/repository")


if __name__ == "__main__":
    unittest.main()
