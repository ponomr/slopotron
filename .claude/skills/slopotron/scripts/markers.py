"""Find candidates offline. Never rewrite or classify a document."""
import argparse
import json
import re
import sys
from collections import Counter


def phrases(items):
    choices = "|".join(re.escape(s).replace(r"\ ", r"\s+") for s in items.split("|"))
    return rf"(?<!\w)(?:{choices})(?!\w)"


RULES = {
    "unicode": r"[\u202f\ue200-\ue202]",
    "nbsp": r"\u00a0",
    "citation": (
        r"contentReference|oaicite|oai_citation|attributableIndex|(?:cite)?turn\d+search\d+"
        r"|\[(?:cite|citation):\s*\d+\]|\[span_\d+\]\(start_span\)|grok_(?:card|render_citation_card_json)"
        r"|【\d+†source】|[【】†]|attached_file|ppl-ai-file-upload|\]\(sandbox:/mnt/data/"
        r"|vertexaisearch\.cloud\.google\.com/grounding-api-redirect|(?<!\S)\+1(?!\S)"
    ),
    "tracking": r"utm_source=(?:openai|chatgpt\.com)(?![\w.-])",
    "wrapper": r"</?think>|:::writing\{variant=|<\|(?:im_)?end\|>|\[MASK\]",
    "placeholder": r"\[(?:конкретные примеры|скриншот|ссылка|ваше имя|дата|источник:[^]\n]+)\]|https://example\.com\b",
    "entity": r"&(?:mdash|ndash|nbsp|thinsp|laquo|raquo|ldquo|rdquo);",
    "word": phrases(
        "является|данный|указанный|вышеупомянутый|осуществлять|обеспечивать|позволяет|способствует|"
        "демонстрирует|свидетельствует|ключевой|значительный|существенный|фундаментальный|"
        "беспрецедентный|ландшафт|экосистема|синергия|левередж|уникальный|инновационный|революционный|"
        "передовой|бесшовный"
    ),
    "phrase": phrases(
        "важно отметить|следует учитывать|стоит подчеркнуть|в современном мире|не секрет, что|"
        "всем известно|подводя итог|таким образом можно сделать вывод|в заключение|"
        "давайте разберёмся|давайте разберемся|представьте себе|данные говорят|практика показывает|"
        "рынок диктует|как я уже упоминал выше|как отмечалось ранее|на момент моего обучения"
    ),
    "however": phrases("однако"),
    "connector": phrases(
        "также|кроме того|помимо этого|при этом|в свою очередь|более того|вместе с тем|таким образом|тем не менее"
    ),
    "post": r"^\s*(?:[-*•]\s+|#{2,}\s+|---\s*$)|\*\*[^*\n]+:\*\*",
}
PATTERNS = {key: re.compile(rule, re.I) for key, rule in RULES.items()}
INLINE = re.compile(r'(?<!`)`+[^`\n]+`+|«[^»\n]+»|“[^”\n]+”|"[^"\n]+"')


def scan(text, text_type="general", post=False):
    hits = []
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        if fence:
            if not line.strip().rstrip(fence[0]) and len(line.strip()) >= len(fence):
                fence = None
            continue
        match = re.match(r"^\s*(`{3,}|~{3,})", line)
        if match:
            fence = match[1]
            continue
        if line.lstrip().startswith(">"):
            continue
        visible = INLINE.sub(lambda m: "\0" * len(m[0]), line)
        for kind, pattern in PATTERNS.items():
            if (kind == "word" and text_type != "general") or (kind == "post" and not post):
                continue
            for m in pattern.finditer(visible):
                if "\0" not in m[0]:
                    hits.append(dict(kind=kind, line=number, column=m.start() + 1, match=m[0]))
    counts = Counter(h["kind"] for h in hits)
    minimum = {"however": 5, "connector": 3}
    return sorted(
        (h for h in hits if counts[h["kind"]] >= minimum.get(h["kind"], 1)),
        key=lambda h: (h["line"], h["column"]),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--post", action="store_true")
    parser.add_argument("--text-type", choices=["general", "news", "academic", "legal"], default="general")
    args = parser.parse_args()
    print(json.dumps(scan(sys.stdin.read(), args.text_type, args.post), ensure_ascii=False))
