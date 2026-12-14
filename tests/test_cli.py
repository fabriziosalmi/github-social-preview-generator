"""The command summary in ``gspg --help`` matches the commands that exist."""

from __future__ import annotations

import argparse
import unittest

from gspg import cli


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
