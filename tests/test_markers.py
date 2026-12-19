"""Hand-labelled examples based on the original checklist at a4158fb."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/slopotron"


def check(text, *args):
    return json.loads(subprocess.check_output(
        [sys.executable, "-B", str(SKILL / "scripts/markers.py"), *args],
        input=text, encoding="utf-8",
    ))


class Markers(unittest.TestCase):
    def test_checklist_examples(self):
        examples = [
            ("В современном мире данный метод является передовой разработкой.",
             ["В современном мире", "данный", "является", "передовой"]),
            ("Ответ [cite: 3] и turn7search22.\nЕщё 【4†source】", ["[cite: 3]", "turn7search22", "【4†source】"]),
            ("См. [ссылка] &mdash; [дата]", ["[ссылка]", "&mdash;", "[дата]"]),
            ("А\u202fБ\ue200X\ue201\ue202", ["\u202f", "\ue200", "\ue201", "\ue202"]),
            ("https://site.ru/?utm_source=chatgpt.com", ["utm_source=chatgpt.com"]),
            ("<think>текст</think>\n:::writing{variant=email}", ["<think>", "</think>", ":::writing{variant="]),
            ("В 9:15 открыл окно. Холодно.", []),
            ("Вчера появился ключевойслог. Преданный друг.", []),
            ("Пример `oaicite`, «Важно отметить».\n```md\n<think>\n```\n> [дата]", []),
        ]
        for text, expected in examples:
            with self.subTest(text=text):
                self.assertEqual([h["match"] for h in check(text)], expected)

    def test_special_types_keep_technical_hits_and_positions(self):
        for kind in ("academic", "legal", "news"):
            self.assertEqual(check("Данный метод является новым.\n«Цитата» oaicite", "--text-type", kind),
                             [dict(kind="citation", line=2, column=10, match="oaicite")])

    def test_thresholds_and_channel(self):
        self.assertEqual(check("Однако. " * 4 + "Кроме того, также."), [])
        self.assertEqual(len(check("Однако. " * 5)), 5)
        self.assertEqual(len(check("Также. Кроме того. При этом.")), 3)
        self.assertEqual(check("- Чай"), [])
        self.assertEqual(check("- Чай", "--post")[0]["kind"], "post")

    def test_references_and_coverage(self):
        core = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        full = core
        for name in ("source", "technical", "language", "structure", "calibration", "voice"):
            path = f"references/{name}.md"
            self.assertIn(path, core)
            full += (SKILL / path).read_text(encoding="utf-8")
        self.assertEqual(full.count("- [ ]"), 125)
