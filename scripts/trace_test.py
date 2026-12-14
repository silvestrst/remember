#!/usr/bin/env python3
"""Tests for scripts/trace. Run: python3 scripts/trace_test.py"""

import json
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

TRACE = Path(__file__).resolve().parent / "trace"

# A small valid tree; tests copy it and break one thing.
BASE = {
    "docs/features/log/requirements.md": """
        # log

        ## Introduction
        Record an action with one tap.

        ## Requirements

        ### Requirement 1: Tap to record
        **User Story:** As a user, I want to tap an action, so that it's recorded.

        #### Acceptance Criteria
        1. LOG-01: WHEN the user taps an action THE core SHALL store it.

        ### Requirement 2: See today's actions
        **User Story:** As a user, I want to see what I recorded today, so that I don't repeat it.

        #### Acceptance Criteria
        1. LOG-02: THE app SHALL show which actions have been recorded today.
    """,
    "core/design.md": """
        # Core design

        ## Features
        - [log](../docs/features/log/requirements.md): ALL
    """,
    "core/src/lib.rs": """
        // verifies LOG-01, LOG-02
        fn test() {}
    """,
}


class TraceTest(unittest.TestCase):
    def tree(self, changes=None, drop=()):
        files = {**BASE, **(changes or {})}
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        for rel, text in files.items():
            if rel in drop:
                continue
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(textwrap.dedent(text).lstrip("\n"), encoding="utf-8")
        return root

    def run_trace(self, root, *args, stdin=None):
        return subprocess.run([sys.executable, str(TRACE), "--root", str(root), *args],
                              input=stdin, capture_output=True, text=True)

    def check(self, root):
        return self.run_trace(root, "check")

    def assert_passes(self, root):
        res = self.check(root)
        self.assertEqual(res.returncode, 0, res.stdout)
        return res

    def assert_error(self, root, fragment):
        res = self.check(root)
        self.assertEqual(res.returncode, 1, res.stdout)
        self.assertIn(fragment, res.stdout)

    def design(self, scope):
        return {"core/design.md": f"# Core\n\n## Features\n- [log](../docs/features/log/requirements.md){scope}\n"}

    def test_valid_tree_passes(self):
        self.assertIn("0 errors, 0 warnings", self.assert_passes(self.tree()).stdout)

    def test_hyphenated_criterion_ids(self):
        self.assert_passes(self.tree({
            "docs/features/log-action/requirements.md": "### Requirement 1: Tap\n1. LOG-ACTION-01: THE app SHALL x.\n",
            "android/src/Test.kt": "// verifies LOG-ACTION-01\n",
        }))

    def test_duplicate_criterion(self):
        root = self.tree({"docs/features/other/requirements.md": "### Requirement 1: Again\n1. LOG-01: THE app SHALL y.\n"})
        self.assert_error(root, "duplicate criterion LOG-01 (first at docs/features/log/requirements.md:12)")

    def test_verifies_must_name_a_criterion(self):
        for tag in ("LOG-03", "SYS-01"):
            with self.subTest(tag=tag):
                self.assert_error(self.tree({"android/src/Test.kt": f"// verifies {tag}\n"}),
                                  f"{tag} is not a feature criterion")

    def test_missing_verifies_warns_only(self):
        res = self.assert_passes(self.tree({"core/src/lib.rs": "// verifies LOG-01\n"}))
        self.assertIn("docs/features/log/requirements.md:18: warning: LOG-02 has no `verifies` tag", res.stdout)

    def test_foundation_only_design_passes(self):
        self.assert_passes(self.tree({"core/design.md": "# Core\n\n## Foundation\nA skeleton.\n\n## Features\nNone designed yet.\n"},
                                     drop=("core/src/lib.rs",)))

    def test_reference_to_missing_feature(self):
        root = self.tree({"core/design.md": "# Core\n\n- [nope](../docs/features/nope/requirements.md): ALL\n"})
        self.assert_error(root, "core/design.md:3: error: no such feature: nope")

    def test_scope_is_required(self):
        for scope in ("", ": all", ": 1 and 2", ": ALL EXCEPT", ": ALL, 2"):
            with self.subTest(scope=scope):
                self.assert_error(self.tree(self.design(scope)), "say which requirements of log this implements")

    def test_valid_scopes(self):
        for scope in (": ALL", ": 1", ": 1, 2", ": ALL EXCEPT 2", ": ALL EXCEPT 1,2"):
            with self.subTest(scope=scope):
                self.assert_passes(self.tree(self.design(scope)))

    def test_unknown_requirement_number(self):
        for scope in (": 3", ": 1, 3", ": ALL EXCEPT 3"):
            with self.subTest(scope=scope):
                self.assert_error(self.tree(self.design(scope)), "core/design.md:4: error: log has no Requirement 3")

    def test_everything_else_is_ignored(self):
        self.assert_passes(self.tree({
            "docs/requirements.md": "| SYS-01 | The system shall record taps. |\n",
            "docs/decisions/001-x.md": "# DEC-001: X\n\nSee SYS-99 and [gone](nowhere.md).\n",
            "docs/features/log/design.md": "# log design\n\nPer SYS-01 and [DEC-001](../../decisions/001-x.md).\n",
            "AGENTS.md": "Tests carry `// verifies LOG-99`.\n",
            "scripts/helper.py": "# verifies NOPE-1\n",
            "core/target/gen.rs": "// verifies NOPE-2\n",
        }))

    def broken(self):
        return self.tree({"android/src/Test.kt": "// verifies LOG-99\n"})

    def test_hook_post_tool_use_reports_as_context(self):
        res = self.run_trace(self.broken(), "check", "--hook",
                             stdin=json.dumps({"hook_event_name": "PostToolUse", "tool_name": "Edit"}))
        self.assertEqual(res.returncode, 0)
        out = json.loads(res.stdout)["hookSpecificOutput"]
        self.assertEqual(out["hookEventName"], "PostToolUse")
        self.assertIn("LOG-99 is not a feature criterion", out["additionalContext"])

    def test_hook_stop_blocks_once(self):
        root = self.broken()
        res = self.run_trace(root, "check", "--hook", stdin=json.dumps({"hook_event_name": "Stop", "stop_hook_active": False}))
        self.assertEqual(res.returncode, 2)
        self.assertIn("LOG-99 is not a feature criterion", res.stderr)
        res = self.run_trace(root, "check", "--hook", stdin=json.dumps({"hook_event_name": "Stop", "stop_hook_active": True}))
        self.assertEqual((res.returncode, res.stdout), (0, ""))

    def test_hook_silent_when_clean(self):
        res = self.run_trace(self.tree(), "check", "--hook", stdin=json.dumps({"hook_event_name": "Stop"}))
        self.assertEqual((res.returncode, res.stdout, res.stderr), (0, "", ""))


if __name__ == "__main__":
    unittest.main()
