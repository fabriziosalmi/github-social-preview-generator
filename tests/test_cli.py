"""The command summary in ``gspg --help`` matches the commands that exist."""

from __future__ import annotations

import argparse
import os
import tempfile
import unittest
from argparse import Namespace
from unittest.mock import patch

from gspg import cli
from gspg.errors import ConfigError


def registered_commands():
    parser = cli.build_parser()
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            return list(action.choices)
    raise AssertionError("build_parser() registers no subcommands")


def summarised_commands():
    """The command names listed in the module docstring, in order."""
    names = []
    for line in cli.__doc__.splitlines():
        words = line.split()
        if len(words) >= 2 and words[0] == "gspg":
            names.append(words[1])
    return names


class HelpSummary(unittest.TestCase):
    def test_every_registered_command_is_summarised(self):
        self.assertEqual(sorted(summarised_commands()), sorted(registered_commands()))

    def test_the_summary_follows_the_registration_order(self):
        self.assertEqual(summarised_commands(), registered_commands())

    def test_help_lists_import(self):
        self.assertIn("gspg import", cli.build_parser().format_help())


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

    def test_a_non_object_manifest_gives_a_config_error(self):
        with open(self.path, "w", encoding="utf-8") as handle:
            handle.write("[]")
        with patch.object(cli.importer_module, "fetch", return_value=[]):
            with self.assertRaises(ConfigError) as caught:
                cli.command_import(self.args())
        self.assertIn("must contain a JSON object", str(caught.exception))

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
