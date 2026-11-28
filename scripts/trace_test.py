#!/usr/bin/env python3
"""Tests for scripts/trace. Run: python3 scripts/trace_test.py"""

import importlib.machinery
import importlib.util
import json
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

TRACE = Path(__file__).resolve().parent / "trace"

_loader = importlib.machinery.SourceFileLoader("trace_script", str(TRACE))
_spec = importlib.util.spec_from_loader("trace_script", _loader)
trace = importlib.util.module_from_spec(_spec)
_loader.exec_module(trace)

# A small valid tree; tests copy it and break one thing.
BASE = {
    "docs/requirements.md": """
        # System requirements
        | ID | Requirement |
        |---|---|
        | SYS-01 | When the user taps an action, the system shall record it. |
    """,
    "docs/decisions/001-first.md": """
        # DEC-001: First decision

        - **Status:** accepted
        - **Driven by:** [SYS-01](../requirements.md)

        ## Decision
        Something.
    """,
    "docs/features/log/requirements.md": """
        # log

        Constraints:
        - [SYS-01](../../requirements.md)
        - [DEC-001: First decision](../../decisions/001-first.md)

        | ID | Requirement | Why |
        |---|---|---|
        | LOG-01 | When the user taps an action, the core shall store it. | [SYS-01](../../requirements.md) |
    """,
    "docs/architecture.md": """
        # Architecture
        - [DEC-001: First decision](decisions/001-first.md)

        ```mermaid
        flowchart LR
          %% DEC-001
          a --> b
        ```
    """,
    "core/design.md": """
        # Core design

        ## Constraints
        - [log](../docs/features/log/requirements.md)
    """,
    "core/src/lib.rs": """
        // verifies LOG-01
        fn test() {}
    """,
}


class TraceTest(unittest.TestCase):
    def tree(self, changes=None, drop=()):
        files = dict(BASE)
        files.update(changes or {})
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
        return subprocess.run(
            [sys.executable, str(TRACE), "--root", str(root), *args],
            input=stdin, capture_output=True, text=True,
        )

    def check(self, root):
        return self.run_trace(root, "check")

    def assert_error(self, root, fragment):
        res = self.check(root)
        self.assertEqual(res.returncode, 1, res.stdout)
        self.assertIn(fragment, res.stdout)

    def test_valid_tree_passes(self):
        res = self.check(self.tree())
        self.assertEqual(res.returncode, 0, res.stdout)
        self.assertIn("0 errors, 0 warnings", res.stdout)

    def test_undefined_id(self):
        root = self.tree({"docs/features/x/requirements.md": "# x\n\nConstraints: [SYS-99](../../requirements.md)\n"})
        self.assert_error(root, "SYS-99 is not defined")

    def test_duplicate_id(self):
        root = self.tree({"docs/features/x/requirements.md": """
            | ID | Requirement | Why |
            |---|---|---|
            | LOG-01 | Again. | [SYS-01](../../requirements.md) |
        """})
        self.assert_error(root, "duplicate ID LOG-01")

    def test_wrong_link_target(self):
        root = self.tree({"docs/features/x/requirements.md": "# x\n\nConstraints: [SYS-01](../../roadmap.md)\n",
                          "docs/roadmap.md": "# Roadmap\n"})
        self.assert_error(root, "link for SYS-01 should point to docs/requirements.md")

    def test_bare_id_in_prose(self):
        root = self.tree({"docs/roadmap.md": "# Roadmap\n\nSee SYS-01 for details.\n"})
        self.assert_error(root, "bare ID SYS-01")

    def test_decision_link_title_must_match_heading(self):
        root = self.tree({"docs/features/x/requirements.md":
                          "# x\n\nConstraints:\n- [DEC-001: Old name](../../decisions/001-first.md)\n"})
        self.assert_error(root, 'link title for DEC-001 should be "First decision"')

    def test_only_decisions_have_titles(self):
        root = self.tree({"docs/features/x/requirements.md":
                          "# x\n\nConstraints:\n- [SYS-01: Record taps](../../requirements.md)\n"})
        self.assert_error(root, "only decisions have titles: cite SYS-01 as [SYS-01](...)")

    def test_broken_link(self):
        root = self.tree({"docs/roadmap.md": "# Roadmap\n\n[missing](features/nope/requirements.md)\n"})
        self.assert_error(root, "broken link: features/nope/requirements.md")

    def test_superseded_decision_citation(self):
        root = self.tree({
            "docs/decisions/001-first.md": "# DEC-001: First\n\n- **Status:** superseded by [DEC-002](002-second.md)\n",
            "docs/decisions/002-second.md": "# DEC-002: Second\n\n- **Status:** accepted\n\nReplaces [DEC-001](001-first.md).\n",
        })
        res = self.check(root)
        self.assertEqual(res.returncode, 1)
        self.assertIn("docs/features/log/requirements.md:5: error: DEC-001 is superseded by DEC-002", res.stdout)
        self.assertNotIn("docs/decisions/002-second.md", res.stdout)  # decisions may cite history

    def test_decision_file_number_mismatch(self):
        root = self.tree({"docs/decisions/002-other.md": "# DEC-003: Other\n\n- **Status:** accepted\n"})
        self.assert_error(root, "DEC-003 doesn't match the file number 002")

    def test_decision_without_status(self):
        root = self.tree({"docs/decisions/002-other.md": "# DEC-002: Other\n\nNo status here.\n"})
        self.assert_error(root, "decision has no Status line")

    def test_decision_invalid_status(self):
        root = self.tree({"docs/decisions/002-other.md": "# DEC-002: Other\n\n- **Status:** maybe\n"})
        self.assert_error(root, 'invalid Status "maybe"')

    def test_component_doc_must_cite_features(self):
        root = self.tree({"core/design.md": "# Core\n\n## Constraints\n- [DEC-001](../docs/decisions/001-first.md)\n"})
        self.assert_error(root, "component docs cite features, not DEC-001")

    def test_mermaid_ids_are_checked_and_may_be_bare(self):
        ok = self.check(self.tree())
        self.assertEqual(ok.returncode, 0, ok.stdout)
        root = self.tree({"docs/architecture.md": "# A\n\n```mermaid\nflowchart LR\n  %% DEC-009\n  a --> b\n```\n"})
        self.assert_error(root, "DEC-009 is not defined")

    def test_code_blocks_and_inline_code_are_ignored(self):
        root = self.tree({"docs/roadmap.md": "# Roadmap\n\nFormat: `[SYS-77](x.md)`\n\n```text\nSYS-88 and [DEC-099](nope.md)\n```\n"})
        res = self.check(root)
        self.assertEqual(res.returncode, 0, res.stdout)

    def test_readme_and_ideas_are_ignored(self):
        root = self.tree({"README.md": "SYS-99 [x](nowhere.md)\n", "core/README.md": "DEC-999\n",
                          "docs/ideas.md": "SYS-98 [y](nowhere.md)\n"})
        res = self.check(root)
        self.assertEqual(res.returncode, 0, res.stdout)

    def test_unknown_prefix_is_not_an_id(self):
        root = self.tree({"docs/roadmap.md": "# Roadmap\n\nHashes use SHA-256 and UTF-8.\n"})
        self.assertEqual(self.check(root).returncode, 0)

    def test_missing_verifies_warns_only(self):
        root = self.tree(drop=("core/src/lib.rs",))
        res = self.check(root)
        self.assertEqual(res.returncode, 0, res.stdout)
        self.assertIn("warning: LOG-01 has no `verifies` tag", res.stdout)

    def test_verifies_unknown_id(self):
        root = self.tree({"android/src/Test.kt": "// verifies LOG-01, LOG-02\n"})
        self.assert_error(root, "LOG-02 is not defined")

    def test_d2_diagram_freshness(self):
        root = self.tree({
            "docs/diagrams/styles.d2": "classes: {planned: {style.stroke-dash: 4}}\n",
            "docs/diagrams/arch.d2": "...@styles\n# DEC-001\na -> b\n",
        })
        self.assert_error(root, "diagram not rendered")
        stamp = trace.d2_sources_hash(root, "docs/diagrams/arch.d2")
        (root / "docs/diagrams/arch.svg").write_text(f"<svg/>\n<!-- d2-sources-sha256: {stamp} -->\n")
        self.assertEqual(self.check(root).returncode, 0)
        (root / "docs/diagrams/styles.d2").write_text("classes: {planned: {style.stroke-dash: 6}}\n")
        self.assert_error(root, "rendered SVG is out of date")

    def test_d2_ids_are_checked(self):
        root = self.tree({"docs/diagrams/arch.d2": "# DEC-042\na -> b\n"})
        self.assert_error(root, "DEC-042 is not defined")

    def broken(self):
        return self.tree({"docs/roadmap.md": "# Roadmap\n\n[SYS-99](requirements.md)\n"})

    def test_hook_post_tool_use_reports_as_context(self):
        res = self.run_trace(self.broken(), "check", "--hook",
                             stdin=json.dumps({"hook_event_name": "PostToolUse", "tool_name": "Edit"}))
        self.assertEqual(res.returncode, 0)
        out = json.loads(res.stdout)["hookSpecificOutput"]
        self.assertEqual(out["hookEventName"], "PostToolUse")
        self.assertIn("SYS-99 is not defined", out["additionalContext"])

    def test_hook_stop_blocks_once(self):
        root = self.broken()
        res = self.run_trace(root, "check", "--hook", stdin=json.dumps({"hook_event_name": "Stop", "stop_hook_active": False}))
        self.assertEqual(res.returncode, 2)
        self.assertIn("SYS-99 is not defined", res.stderr)
        res = self.run_trace(root, "check", "--hook", stdin=json.dumps({"hook_event_name": "Stop", "stop_hook_active": True}))
        self.assertEqual(res.returncode, 0)
        self.assertEqual(res.stdout, "")

    def test_hook_silent_when_clean(self):
        res = self.run_trace(self.tree(), "check", "--hook", stdin=json.dumps({"hook_event_name": "Stop"}))
        self.assertEqual((res.returncode, res.stdout, res.stderr), (0, "", ""))


if __name__ == "__main__":
    unittest.main()
