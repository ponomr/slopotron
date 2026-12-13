"""Static checks for the shipped instructions. No model or network calls."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
SKILL = (ROOT / ".claude/skills/slopotron/SKILL.md").read_text(encoding="utf-8")
COMMAND = (ROOT / ".claude/commands/slopotron.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")


class PackageTests(unittest.TestCase):
    def test_discovery(self):
        self.assertEqual(MANIFEST["name"], "slopotron")
        self.assertEqual(MANIFEST["skills"], ["./.claude/skills/"])
        self.assertIn("name: slopotron", SKILL.split("---", 2)[1].splitlines())
        self.assertIn("`slopotron`", COMMAND)
        self.assertEqual(COMMAND.splitlines().count("$ARGUMENTS"), 1)

    def test_modes(self):
        self.assertIn("**Fix** (default)", SKILL)
        self.assertIn("**Fix** (по умолчанию)", README)
        for text in (COMMAND, SKILL, README):
            self.assertIn("«только флаги»", text)
            self.assertIn("«detect»", text)
            self.assertIn("Detect", text)
            self.assertIn("Fix", text)
