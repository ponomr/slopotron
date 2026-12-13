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

    def test_report(self):
        report = SKILL.split("## Формат вывода", 1)[1].split("```", 2)[1]
        self.assertIn("| # | Серьёзность | Категория | Нарушение | Цитата | Правка |", report)
        self.assertIn("только в Fix-режиме", report)
        checklist = SKILL.split("### Живой текст (минимум 5/7)", 1)[1].split("---", 1)[0]
        self.assertEqual(checklist.count("- [ ]"), 7)
        self.assertIn("X/7", report)

    def test_readme_assets(self):
        for image in ("banner", "hero", "demo"):
            path = f"assets/{image}.jpg"
            self.assertIn(f'src="{path}"', README)
            self.assertTrue((ROOT / path).is_file())
        for path in ("LICENSE", ".claude/skills/slopotron/SKILL.md"):
            self.assertIn(f"]({path})", README)
            self.assertTrue((ROOT / path).is_file())

    def test_install_sources(self):
        install = README.split("## Установка", 1)[1].split("## Использование", 1)[0]
        for path in (".claude/skills/slopotron", ".claude/commands/slopotron.md"):
            self.assertIn("slopotron/" + path, install)
            self.assertTrue((ROOT / path).exists())
