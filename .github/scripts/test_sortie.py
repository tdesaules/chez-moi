"""Exercise the publication boundary without contacting GitHub or gopass."""
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from chezmoi_testlib import Fixture


class PublicationTests(unittest.TestCase):
    def setUp(self):
        fixture = Fixture()
        self.addCleanup(fixture.close)
        self.pub = {"__name__": "publisher"}
        exec(fixture.render("dot_local/bin/private_executable_sortie-publish.tmpl"), self.pub)
        root = self.pub["ROOT"]
        self.checkout = root / "42"
        self.checkout.mkdir(parents=True)
        self.branch = "sortie/42"
        self.calls = []
        self.prs = []
        self.pub["token"] = lambda: "mock"

    def command(self, args, **kwargs):
        self.calls.append(args)
        if args[:2] == ("git", "rev-parse"):
            return str(self.checkout) if args[-1] == "--show-toplevel" else "abc"
        if args[:2] == ("git", "branch"):
            return self.branch
        if args[:2] == ("git", "remote"):
            return "https://github.com/tdesaules/chez-moi.git"
        if args[:2] == ("git", "rev-list"):
            return "1"
        if "push" in args:
            self.assertEqual(args[-1], "HEAD:refs/heads/sortie/42")
        if args[:2] == ("gh", "api"):
            return json.dumps(self.prs)
        if args[:3] == ("gh", "pr", "create"):
            self.assertIn("--draft", args)
            self.prs.append(dict(state="open", number=17, draft=True))
            return "https://github.com/tdesaules/chez-moi/pull/17"
        return ""

    def publish(self):
        with patch("sys.argv", ["sortie-publish", "progress"]), \
                patch("subprocess.check_output", side_effect=self.command):
            self.pub["main"]()

    def test_pushes_only_matching_branch_and_reuses_draft(self):
        self.publish()
        self.publish()
        self.assertEqual(sum(call[:3] == ("gh", "pr", "create") for call in self.calls), 1)
        self.assertEqual(json.loads((self.checkout / ".sortie/scm.json").read_text())["pr_number"], 17)

    def test_branch_mismatch_fails_before_credentials(self):
        self.pub["token"] = lambda: self.fail("requested credentials")
        for self.branch in ("main", "sortie/43"):
            with self.assertRaises(SystemExit):
                self.publish()
