"""Measure writing style in UTF-8 text, Markdown, and Word documents.

Words include Unicode letters and digits, including internal apostrophes and
hyphens. Lexical metrics include retained headings and DOCX table cells.
Markdown removes its opening YAML block, fenced code, and table separators.
Other Markdown syntax is read as plain text. DOCX counts each physical table
cell once, including nested cells, and omits vertical-merge continuations.

Sentence metrics use body paragraphs and split on periods, question marks, or
exclamation marks followed by whitespace or the end of the paragraph. This
heuristic can split at abbreviations. An unpunctuated paragraph or fragment
with words counts as a sentence. Sentence deviation is the sample standard
deviation. The A opener matches only the leading word A, never An. Starter
percentages use two decimals; type-token ratio uses four.

Multiword patterns and doubled words stay within a paragraph, heading, or
cell. Dangling stopwords are checked on non-heading body lines and whole
cells, with a stopword required at the end. Modal agreement checks cover
common obvious third-person verb forms; they are not a grammar parser.
"""

import argparse
import json
import re
import statistics
import sys
import zipfile
import zlib
from collections import Counter
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
from xml.etree import ElementTree


WORD = re.compile(r"[^\W_]+(?:['’-][^\W_]+)*")
SENTENCE_BREAK = re.compile(r"""(?<=[.!?])["'”’)\]]*(?:\s+|$)""")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
ATX_HEADING = re.compile(r"^ {0,3}#{1,6}(?:[ \t]+|$)")
SETEXT_UNDERLINE = re.compile(r"^ {0,3}(?:=+|-+)[ \t]*$")
TABLE_DELIMITER = re.compile(r":?-+:?")
STOPWORD_END = re.compile(r"\b(?:and|or|of|the|to|for|with|in)$", re.IGNORECASE)

FIGURE_SHOWS = re.compile(r"\bfigure\s+\d+(?:[.-]\d+)*\s+shows\b", re.IGNORECASE)
SHOWN_IN_FIGURE = re.compile(r"\bshown\s+in\s+figure\s+\d+(?:[.-]\d+)*\b", re.IGNORECASE)

MODAL_AGREEMENT = re.compile(
    r"\b(?:can|could|may|might|must|shall|should|will|would)\s+"
    r"(?:accepts|adds|allows|appears|applies|becomes|begins|calls|changes|checks|"
    r"closes|completes|contains|creates|deletes|detects|displays|does|downloads|"
    r"ends|ensures|executes|fails|filters|finds|generates|gets|gives|handles|has|"
    r"helps|includes|indicates|is|keeps|leaves|loads|logs|makes|matches|moves|"
    r"needs|opens|passes|performs|prevents|prints|produces|provides|reads|receives|"
    r"records|reduces|rejects|remains|removes|replaces|reports|requires|resets|"
    r"responds|returns|runs|saves|selects|sends|sets|shows|skips|starts|stays|"
    r"stops|stores|supports|takes|tests|triggers|updates|uses|validates|works|writes)\b",
    re.IGNORECASE,
)

MARKER_TEXT = {
    "of": "of",
    "of_the": r"of\s+the",
    "that": "that",
    "that_the": r"that\s+the",
    "check_that": r"check\s+that",
    "its": "its",
    "when": "when",
    "must": "must",
    "can": "can",
    "needs_to": r"needs\s+to",
    "should_be": r"should\s+be",
    "able_to": r"able\s+to",
    "there_is_are": r"there\s+(?:is|are)",
    "through": "through",
    "via": "via",
    "upon": "upon",
    "remains": "remains",
    "is_still": r"is\s+still",
    "while": "while",
    "and_then": r"and\s+then",
}
MARKER_PATTERNS = {
    key: re.compile(r"\b" + pattern + r"\b", re.IGNORECASE)
    for key, pattern in MARKER_TEXT.items()
}
MARKER_PATTERNS["comma_ving"] = re.compile(r",\s+(?ai:[a-z]+ing\b)")

PUNCTUATION = {
    "semicolons": ";",
    "em_dashes": "—",
    "en_dashes": "–",
    "curly_quotes": "‘’“”",
    "straight_quotes": '"',
}

AI_VOCAB = frozenset(
    """
    ensure ensures ensuring robust seamless seamlessly comprehensive leverage
    leveraging furthermore moreover additionally facilitate facilitating utilize
    utilizing crucial pivotal delve delves delving streamline streamlining enhance
    enhancing mitigate mitigating holistic landscape tapestry interplay testament
    underscoring highlighting fostering consequently specifically notably thereby
    thus hence whilst
    """.split()
)

BUCKETS = ("<10", "10-19", "20-29", "30+")
WORD_NAMESPACES = (
    "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}",
    "{http://purl.oclc.org/ooxml/wordprocessingml/main}",
)

DELTA_KEYS = (
    "words",
    "stdev_sentence_len",
    "starter_the_count",
    "starter_the_pct",
    "starter_a_count",
    "starter_a_pct",
    "figure_shows_count",
    "shown_in_figure_count",
    "ai_vocab_hits",
)
DELTA_GROUPS = {
    "markers": ("must", "of", "needs_to", "there_is_are", "via", "upon", "remains"),
    "punctuation": ("semicolons", "em_dashes"),
    "red_flags": (
        "em_or_en_dash_hits",
        "trailing_stopword_lines",
        "repeated_adjacent_words",
        "will_third_person_verb_hits",
    ),
}


@dataclass
class Document:
    prose: list[str]
    headings: list[str]
    cells: list[str]


class InputError(ValueError):
    """An input file could not be interpreted as a supported document."""


def _is_table_separator(line: str) -> bool:
    stripped = line.strip()
    return "|" in stripped and all(
        TABLE_DELIMITER.fullmatch(column.strip())
        for column in stripped.removeprefix("|").removesuffix("|").split("|")
    )


def _markdown_lines(text: str) -> list[str]:
    lines = text.splitlines()
    if lines and lines[0].rstrip() == "---":
        for index, line in enumerate(lines[1:], start=1):
            if line.rstrip() in {"---", "..."}:
                lines = lines[index + 1 :]
                break

    kept = []
    opening = ""
    for line in lines:
        fence = FENCE.fullmatch(line)
        if opening:
            if fence:
                marker, tail = fence.groups()
                if marker[0] == opening[0] and len(marker) >= len(opening) and not tail.strip():
                    opening = ""
            continue
        if fence:
            marker, tail = fence.groups()
            if marker[0] == "~" or "`" not in tail:
                opening = marker
                kept.append("")
                continue
        if not _is_table_separator(line):
            kept.append(line)
    return kept


def _text_document(text: str, markdown: bool) -> Document:
    lines = _markdown_lines(text) if markdown else text.splitlines()
    prose = []
    headings = []
    paragraph = []
    for index, line in enumerate(lines):
        atx_heading = markdown and ATX_HEADING.match(line)
        setext_underline = (
            markdown and paragraph and SETEXT_UNDERLINE.fullmatch(line)
        )
        if not line.strip() or atx_heading or setext_underline:
            if paragraph:
                blocks = headings if setext_underline else prose
                blocks.append("\n".join(paragraph))
                paragraph.clear()
            if atx_heading:
                headings.append(line)
        else:
            paragraph.append(line)
    if paragraph:
        prose.append("\n".join(paragraph))
    return Document(prose, headings, [])


def _word_blocks(container: ElementTree.Element, ns: str):
    """Yield paragraph and table blocks without descending into either."""
    for child in container:
        if child.tag in {ns + "p", ns + "tbl"}:
            yield child
        else:
            yield from _word_blocks(child, ns)


def _paragraph_text(paragraph: ElementTree.Element, ns: str) -> str:
    fragments = []
    for child in paragraph:
        if child.tag == ns + "r":
            for element in child:
                if element.tag == ns + "t":
                    fragments.append(element.text or "")
                elif element.tag == ns + "tab":
                    fragments.append("\t")
                elif element.tag in {ns + "br", ns + "cr"}:
                    fragments.append("\n")
        elif child.tag not in {ns + "pPr", ns + "p", ns + "tbl", ns + "txbxContent"}:
            fragments.append(_paragraph_text(child, ns))
    return "".join(fragments)


def _is_word_heading(paragraph: ElementTree.Element, ns: str) -> bool:
    outline = paragraph.find(ns + "pPr/" + ns + "outlineLvl")
    if outline is not None and outline.get(ns + "val") in set("012345678"):
        return True
    style = paragraph.find(ns + "pPr/" + ns + "pStyle")
    if style is None:
        return False
    name = style.get(ns + "val", "").casefold()
    return name in {"title", "subtitle"} or bool(re.fullmatch(r"heading ?[1-9]", name))


def _docx_document(path: Path) -> Document:
    with zipfile.ZipFile(path) as archive:
        try:
            xml = archive.read("word/document.xml")
        except KeyError as error:
            raise InputError("DOCX is missing word/document.xml") from error

    try:
        root = ElementTree.fromstring(xml)
    except (ElementTree.ParseError, LookupError, ValueError) as error:
        raise InputError(f"malformed DOCX word/document.xml ({error})") from error
    ns = next((ns for ns in WORD_NAMESPACES if root.tag == ns + "document"), "")
    body = root.find(ns + "body") if ns else None
    if body is None:
        raise InputError("DOCX word/document.xml has no WordprocessingML document body")

    prose = []
    headings = []
    cells = []
    for block in _word_blocks(body, ns):
        if block.tag == ns + "p":
            blocks = headings if _is_word_heading(block, ns) else prose
            blocks.append(_paragraph_text(block, ns))
            continue
        for cell in block.iter(ns + "tc"):
            merge = cell.find(ns + "tcPr/" + ns + "vMerge")
            if merge is not None and merge.get(ns + "val") != "restart":
                continue
            # One element is one cell even when gridSpan covers several columns.
            # Nested tables have their own cells and contribute no outer text.
            cells.append(
                "\n".join(
                    _paragraph_text(child, ns)
                    for child in _word_blocks(cell, ns)
                    if child.tag == ns + "p"
                )
            )
    return Document(prose, headings, cells)


def _read_document(path: Path) -> Document:
    try:
        extension = path.suffix.lower()
        if extension == ".docx":
            return _docx_document(path)
        if extension in {".md", ".markdown", ".txt"}:
            return _text_document(path.read_text(encoding="utf-8-sig"), extension != ".txt")
        raise InputError(f"unsupported format {extension or '(no extension)'}; use .md, .markdown, .txt, or .docx")
    except FileNotFoundError as error:
        raise InputError(f"{path}: file not found") from error
    except UnicodeDecodeError as error:
        problem = "invalid DOCX archive encoding" if extension == ".docx" else "text must be valid UTF-8"
        raise InputError(f"{path}: {problem} ({error})") from error
    except (zipfile.BadZipFile, zipfile.LargeZipFile, zlib.error, EOFError, RuntimeError) as error:
        raise InputError(f"{path}: cannot read DOCX archive ({error})") from error
    except OSError as error:
        raise InputError(f"{path}: cannot read file ({error.strerror or error})") from error
    except InputError as error:
        raise InputError(f"{path}: {error}") from error


def _count_matches(pattern: re.Pattern, units: list[str]) -> int:
    return sum(sum(1 for _ in pattern.finditer(unit)) for unit in units)


def _repeat_pairs(units: list[str]) -> list[str]:
    pairs = []
    for unit in units:
        for first, second in pairwise(WORD.finditer(unit)):
            word = first.group().casefold()
            if word == second.group().casefold() and unit[first.end() : second.start()].isspace():
                pairs.append(f"{word} {word}")
    return pairs


def analyze_file(path: str | Path) -> dict:
    """Return metrics for one file, raising InputError on unreadable input."""
    path = Path(path)
    document = _read_document(path)
    prose = document.prose + document.headings
    all_units = prose + document.cells
    word_counts = Counter(
        word.group().casefold() for unit in all_units for word in WORD.finditer(unit)
    )
    all_words = word_counts.total()
    words = all_words - sum(len(WORD.findall(cell)) for cell in document.cells)
    sentence_words = [
        tokens
        for paragraph in document.prose
        for fragment in SENTENCE_BREAK.split(paragraph)
        if (tokens := WORD.findall(fragment))
    ]
    lengths = [len(sentence) for sentence in sentence_words]
    sentences = len(lengths)
    buckets = dict.fromkeys(BUCKETS, 0)
    for length in lengths:
        buckets[BUCKETS[min(length // 10, 3)]] += 1
    starter_the = sum(sentence[0].casefold() == "the" for sentence in sentence_words)
    starter_a = sum(sentence[0].casefold() == "a" for sentence in sentence_words)
    punctuation = {
        key: sum(unit.count(character) for unit in all_units for character in characters)
        for key, characters in PUNCTUATION.items()
    }
    ai_top = sorted(
        ([word, count] for word, count in word_counts.items() if word in AI_VOCAB),
        key=lambda pair: (-pair[1], pair[0]),
    )
    prose_lines = [line for unit in document.prose for line in unit.splitlines()]
    return {
        "file": path.name,
        "words": words,
        "all_words": all_words,
        "unique_words": len(word_counts),
        "ttr": round(len(word_counts) / all_words, 4) if all_words else 0.0,
        "sentences": sentences,
        "mean_sentence_len": statistics.mean(lengths) if lengths else 0.0,
        "median_sentence_len": statistics.median(lengths) if lengths else 0.0,
        "stdev_sentence_len": statistics.stdev(lengths) if sentences > 1 else 0.0,
        "len_buckets": buckets,
        "starter_the_count": starter_the,
        "starter_the_pct": round(100 * starter_the / sentences, 2) if sentences else 0.0,
        "starter_a_count": starter_a,
        "starter_a_pct": round(100 * starter_a / sentences, 2) if sentences else 0.0,
        "figure_shows_count": _count_matches(FIGURE_SHOWS, all_units),
        "shown_in_figure_count": _count_matches(SHOWN_IN_FIGURE, all_units),
        "markers": {key: _count_matches(pattern, all_units) for key, pattern in MARKER_PATTERNS.items()},
        "punctuation": punctuation,
        "ai_vocab_hits": sum(count for _, count in ai_top),
        "ai_vocab_top": ai_top,
        "red_flags": {
            "em_or_en_dash_hits": punctuation["em_dashes"] + punctuation["en_dashes"],
            "trailing_stopword_lines": [
                stripped
                for line in prose_lines + document.cells
                if STOPWORD_END.search(stripped := line.strip())
            ],
            "repeated_adjacent_words": _repeat_pairs(all_units),
            "will_third_person_verb_hits": _count_matches(MODAL_AGREEMENT, all_units),
        },
    }


def _number(value):
    return len(value) if isinstance(value, list) else value


def compare_files(before: str | Path, after: str | Path) -> dict:
    """Return both analyses and signed after-minus-before deltas."""
    old = analyze_file(before)
    new = analyze_file(after)
    deltas = {key: new[key] - old[key] for key in DELTA_KEYS}
    for key in ("starter_the_pct", "starter_a_pct"):
        deltas[key] = round(deltas[key], 2)
    for group, keys in DELTA_GROUPS.items():
        deltas[group] = {
            key: _number(new[group][key]) - _number(old[group][key])
            for key in keys
        }
    return {"before": old, "after": new, "deltas": deltas}


def _print_section(title: str, data: dict) -> None:
    print(title)
    for key, value in data.items():
        if isinstance(value, float):
            value = f"{value:.4f}".rstrip("0").rstrip(".")
        elif isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=False)
        print(f"  {key}: {value}")
    print()


def _print_analysis(metrics: dict) -> None:
    _print_section(
        "Overview",
        {key: metrics[key] for key in ("file", "words", "all_words", "unique_words", "ttr")},
    )
    _print_section(
        "Openers & Rhythm",
        {
            key: metrics[key]
            for key in (
                "sentences", "mean_sentence_len", "median_sentence_len",
                "stdev_sentence_len", "len_buckets", "starter_the_count",
                "starter_the_pct", "starter_a_count", "starter_a_pct",
                "figure_shows_count", "shown_in_figure_count",
            )
        },
    )
    _print_section("Syntactic Markers", metrics["markers"])
    _print_section(
        "Punctuation & AI Vocabulary",
        {
            **metrics["punctuation"],
            "ai_vocab_hits": metrics["ai_vocab_hits"],
            "ai_vocab_top": metrics["ai_vocab_top"],
        },
    )
    _print_section("Red-Flag Checks", metrics["red_flags"])


def _print_comparison(comparison: dict) -> None:
    old, new, deltas = (comparison[key] for key in ("before", "after", "deltas"))
    print(f"Before: {old['file']}")
    print(f"After:  {new['file']}")
    print(f"{'Metric':<45} {'Before':>12} {'After':>12} {'Delta':>12}")

    def print_row(label: str, before, after, delta) -> None:
        print(f"{label:<45} {_number(before):>12.6g} {_number(after):>12.6g} {delta:>+12.6g}")

    for key in DELTA_KEYS:
        print_row(key, old[key], new[key], deltas[key])
    for group, keys in DELTA_GROUPS.items():
        for key in keys:
            print_row(f"{group}.{key}", old[group][key], new[group][key], deltas[group][key])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Measure English writing style in .md, .markdown, .txt, or .docx files.",
        epilog="The A opener counts a leading A only. An is excluded.",
    )
    parser.add_argument("file", nargs="?", help="document to analyze")
    parser.add_argument("--compare", nargs=2, metavar=("BEFORE", "AFTER"), help="compare two documents")
    parser.add_argument("--json", action="store_true", help="emit a JSON object")
    args = parser.parse_args(argv)
    if bool(args.file) == bool(args.compare):
        parser.error("provide either a file or --compare BEFORE AFTER")

    try:
        result = compare_files(*args.compare) if args.compare else analyze_file(args.file)
    except InputError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(result, indent=2))
    elif args.compare:
        _print_comparison(result)
    else:
        _print_analysis(result)
    return 0


if __name__ == "__main__":
    # Escape unencodable characters on redirected legacy Windows streams.
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="backslashreplace")
    raise SystemExit(main())
