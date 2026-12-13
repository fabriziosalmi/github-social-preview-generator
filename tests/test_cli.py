"""The `gspg --help` summary must list every subcommand (see issue #20)."""

from __future__ import annotations

import argparse
import re
import unittest

from gspg import cli


def documented_commands():
    """Subcommands named in the module docstring summary, in order."""
    return re.findall(r"^    gspg (\S+)", cli.__doc__, re.MULTILINE)


def registered_commands(parser):
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            return list(action.choices)
    return []


class HelpSummary(unittest.TestCase):
    def test_docstring_lists_every_subcommand_in_registration_order(self):
        # The docstring is the epilog of `gspg --help`, so a subcommand that
        # is not listed there is invisible in the summary the user reads.
        self.assertEqual(documented_commands(), registered_commands(cli.build_parser()))

    def test_import_is_in_the_summary(self):
        self.assertIn("import", documented_commands())
        help_text = cli.build_parser().format_help()
        epilog = help_text.split("options:", 1)[1]
        self.assertIn("gspg import", epilog)
