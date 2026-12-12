"""Command-line error paths stay short instead of leaking tracebacks."""

from __future__ import annotations

import os
import tempfile
import unittest
from argparse import Namespace
from unittest.mock import patch

from gspg import cli
from gspg.errors import ConfigError


class ImportErrors(unittest.TestCase):
    """`gspg import` reads the existing manifest before it fetches anything."""

    def setUp(self):
        self.directory = tempfile.mkdtemp()
        self.path = os.path.join(self.directory, "previews.json")

    def tearDown(self):
        import shutil

        shutil.rmtree(self.directory, ignore_errors=True)

    def args(self):
        return Namespace(
            owner="someone",
            timeout=15.0,
            include_forks=False,
            manifest=self.path,
            quiet=True,
            dry_run=True,
        )

    def test_a_broken_manifest_gives_a_config_error_not_a_traceback(self):
        with open(self.path, "w", encoding="utf-8") as handle:
            handle.write("{not json")
        with patch.object(cli.importer_module, "fetch", return_value=[]):
            with self.assertRaises(ConfigError) as caught:
                cli.command_import(self.args())
        self.assertIn("not valid JSON", str(caught.exception))

    def test_a_broken_manifest_is_not_overwritten(self):
        broken = "{not json"
        with open(self.path, "w", encoding="utf-8") as handle:
            handle.write(broken)
        with patch.object(cli.importer_module, "fetch", return_value=[]):
            with self.assertRaises(ConfigError):
                cli.command_import(self.args())
        with open(self.path, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), broken)

    def test_main_turns_that_error_into_a_short_exit_code(self):
        with open(self.path, "w", encoding="utf-8") as handle:
            handle.write("{not json")
        argv = [
            "import", "someone",
            "--manifest", self.path,
            "--quiet", "--dry-run",
        ]
        with patch.object(cli.importer_module, "fetch"):
            with patch.object(cli, "error") as report:
                code = cli.main(argv)
        self.assertEqual(code, 1)
        report.assert_called_once()
        self.assertIn("not valid JSON", report.call_args[0][0])
