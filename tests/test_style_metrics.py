import json
import os
import re
import statistics
import subprocess
import sys
import unittest
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts import style_metrics


SCRIPT = Path(style_metrics.__file__).resolve()
WORD_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


class StyleMetricsTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)

    def text_file(self, filename, content, *, encoding="utf-8"):
        path = self.directory / filename
        path.write_text(content, encoding=encoding)
        return path

    def archive(self, filename, entries):
        path = self.directory / filename
        with zipfile.ZipFile(path, "w") as archive:
            for name, data in entries.items():
                archive.writestr(name, data)
        return path

    def cli(self, *args, encoding="utf-8"):
        environment = dict(os.environ, PYTHONIOENCODING=encoding)
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)],
            capture_output=True,
            encoding=encoding,
            env=environment,
            check=False,
        )

    def test_markdown_skips_frontmatter_matched_fences_and_table_separator(self):
        path = self.text_file(
            "sample.markdown",
            """---
title: ensure robust
...
# Setup
The runner saves data.
  ````text
hidden robust
   ```
hidden robust
  ~~~~
hidden robust
   `````
A check starts.
   ~~~~text
hidden robust
  ~~~
hidden robust
  ~~~~ more
hidden robust
   ~~~~~
| Column | Value |
| :--- | ---: |
| one | robust |
""",
            encoding="utf-8-sig",
        )
        result = style_metrics.analyze_file(path)
        self.assertEqual(result["words"], 12)
        self.assertEqual(result["all_words"], 12)
        self.assertEqual(result["ai_vocab_hits"], 1)
        self.assertEqual(result["ai_vocab_top"], [["robust", 1]])
        self.assertEqual(result["starter_the_count"], 1)
        self.assertEqual(result["starter_a_count"], 1)
        self.assertNotIn("| :--- | ---: |", style_metrics._markdown_lines(path.read_text(encoding="utf-8-sig")))
        self.assertEqual(style_metrics._markdown_lines("a | b\n--- | :---:\nx | y"), ["a | b", "x | y"])

    def test_plain_text_rhythm_openers_figure_patterns_punctuation_and_vocab(self):
        path = self.text_file(
            "sample.txt",
            "The render is robust; the queue waits, ensuring stability.\n"
            "A widget works! An endpoint responds.\n"
            "Figure 12 shows a seamless path.\n"
            "The result is shown in Figure 12.\n",
        )
        metrics = style_metrics.analyze_file(path)
        lengths = [9, 3, 3, 6, 7]
        self.assertEqual(metrics["words"], 28)
        self.assertEqual(metrics["all_words"], 28)
        self.assertEqual(metrics["sentences"], 5)
        self.assertEqual(metrics["mean_sentence_len"], statistics.mean(lengths))
        self.assertEqual(metrics["median_sentence_len"], 6)
        self.assertAlmostEqual(metrics["stdev_sentence_len"], statistics.stdev(lengths))
        self.assertEqual(metrics["len_buckets"], {"<10": 5, "10-19": 0, "20-29": 0, "30+": 0})
        self.assertEqual(metrics["starter_the_count"], 2)
        self.assertEqual(metrics["starter_the_pct"], 40.0)
        self.assertEqual(metrics["starter_a_count"], 1)
        self.assertEqual(metrics["starter_a_pct"], 20.0)
        self.assertEqual(metrics["figure_shows_count"], 1)
        self.assertEqual(metrics["shown_in_figure_count"], 1)
        self.assertEqual(metrics["punctuation"]["semicolons"], 1)
        self.assertEqual(metrics["markers"]["comma_ving"], 1)
        self.assertEqual(metrics["ai_vocab_hits"], 3)
        self.assertEqual(metrics["ai_vocab_top"], [["ensuring", 1], ["robust", 1], ["seamless", 1]])

    def test_sentence_bucket_boundaries(self):
        lengths = [9, 10, 19, 20, 29, 30, 31]
        path = self.text_file("buckets.txt", " ".join(" ".join(["word"] * length) + "." for length in lengths))
        result = style_metrics.analyze_file(path)
        self.assertEqual(result["len_buckets"], {"<10": 1, "10-19": 2, "20-29": 2, "30+": 2})
        self.assertEqual(result["unique_words"], 1)
        self.assertEqual(result["ttr"], round(1 / sum(lengths), 4))

    def test_docx_exact_spacing_merge_cells_and_nested_cells(self):
        xml = f"""<w:document xmlns:w="{WORD_NS}"><w:body>
          <w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>Setup</w:t></w:r></w:p>
          <w:p><w:pPr><w:tabs><w:tab w:val="left" w:pos="720"/></w:tabs></w:pPr>
            <w:r><w:t>The</w:t><w:t xml:space="preserve"> system</w:t></w:r>
            <w:r><w:t xml:space="preserve">  </w:t><w:t>works.</w:t></w:r></w:p>
          <w:p><w:r><w:t>A</w:t><w:tab/><w:t>gate</w:t><w:br/><w:t>opens.</w:t></w:r></w:p>
          <w:tbl>
            <w:tr>
              <w:tc><w:tcPr><w:gridSpan w:val="2"/></w:tcPr>
                <w:p><w:r><w:t>ro</w:t></w:r><w:r><w:t>bust</w:t>
                  <w:t xml:space="preserve"> </w:t><w:t>check</w:t>
                  <w:tab/><w:t>passes</w:t><w:br/><w:t>today.</w:t></w:r></w:p>
              </w:tc>
              <w:tc><w:tcPr><w:vMerge w:val="restart"/></w:tcPr>
                <w:p><w:r><w:t>shared data</w:t></w:r></w:p></w:tc>
            </w:tr>
            <w:tr>
              <w:tc><w:p><w:r><w:t>shared data</w:t></w:r></w:p></w:tc>
              <w:tc><w:tcPr><w:vMerge/></w:tcPr>
                <w:p><w:r><w:t>hidden robust</w:t></w:r></w:p></w:tc>
            </w:tr>
            <w:tr>
              <w:tc><w:p><w:r><w:t>outer via</w:t></w:r></w:p>
                <w:tbl><w:tr><w:tc><w:p><w:r><w:t>inner robust</w:t></w:r></w:p></w:tc></w:tr></w:tbl>
                <w:p><w:r><w:t>parent</w:t></w:r></w:p>
              </w:tc>
              <w:tc><w:tcPr><w:vMerge w:val="continue"/></w:tcPr>
                <w:p><w:r><w:t>hidden ensures</w:t></w:r></w:p></w:tc>
            </w:tr>
          </w:tbl>
        </w:body></w:document>"""
        path = self.archive("sample.docx", {"word/document.xml": xml})
        document = style_metrics._read_document(path)
        self.assertEqual(document.prose, ["The system  works.", "A\tgate\nopens."])
        self.assertEqual(document.headings, ["Setup"])
        self.assertEqual(
            document.cells,
            ["robust check\tpasses\ntoday.", "shared data", "shared data", "outer via\nparent", "inner robust"],
        )
        metrics = style_metrics.analyze_file(path)
        self.assertEqual(metrics["words"], 7)
        self.assertEqual(metrics["all_words"], 20)
        self.assertEqual(metrics["unique_words"], 17)
        self.assertEqual(metrics["ttr"], 0.85)
        self.assertEqual(metrics["ai_vocab_top"], [["robust", 2]])
        self.assertEqual(metrics["markers"]["via"], 1)
        self.assertEqual(metrics["red_flags"]["trailing_stopword_lines"], [])
        self.assertEqual(metrics["sentences"], 2)
        self.assertEqual(metrics["mean_sentence_len"], 3)
        self.assertEqual(metrics["starter_the_count"], 1)
        self.assertEqual(metrics["starter_a_count"], 1)

    def test_red_flags_and_unicode_punctuation(self):
        path = self.text_file(
            "flags.md",
            "# Notes and\n\n"
            "Reference for\n-------------\n\n"
            "The tool will shows the the status — and\n"
            "A worker must prevents errors – or\n"
            "This gate can remains open.\n"
            "The tool will checks and can access the log.\n"
            "A worker will displays \u201cthe\u201d \u2018note\u2019 and \"logs\".\n"
            "Café CAFÉ.\n\n"
            "The note is clear.\n\n"
            "The log ends here.",
        )
        metrics = style_metrics.analyze_file(path)
        self.assertEqual(
            metrics["red_flags"],
            {
                "em_or_en_dash_hits": 2,
                "trailing_stopword_lines": [
                    "The tool will shows the the status — and",
                    "A worker must prevents errors – or",
                ],
                "repeated_adjacent_words": ["the the", "café café"],
                "will_third_person_verb_hits": 5,
            },
        )
        self.assertEqual(
            metrics["punctuation"],
            {"semicolons": 0, "em_dashes": 1, "en_dashes": 1, "curly_quotes": 4, "straight_quotes": 2},
        )
        result = self.cli(path, encoding="ascii")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(r"\u2014 and", result.stdout)
        self.assertEqual(result.stderr, "")

    def test_markers_lexical_vocabulary_and_unit_boundaries(self):
        path = self.text_file(
            "markers.txt",
            "Check that the state of the log is still valid and then wait.\n"
            "When there are two entries, its worker must be able to choose via one route.\n"
            "There is a fallback upon reset, but it needs to pass through the gate.\n"
            "While it remains open, the worker can send it; the log should be present.\n"
            "Start,tracking is compact; \"check, tracking exits\" is spaced.\n"
            "Robust robust ensures seamless operation.\n"
            "The paragraph ends of\n\n"
            "the second paragraph.",
        )
        metrics = style_metrics.analyze_file(path)
        self.assertEqual(
            metrics["markers"],
            {
                "of": 2, "of_the": 1, "that": 1, "that_the": 1, "check_that": 1,
                "its": 1, "when": 1, "must": 1, "can": 1, "needs_to": 1,
                "should_be": 1, "able_to": 1, "there_is_are": 2, "through": 1,
                "via": 1, "upon": 1, "remains": 1, "is_still": 1, "while": 1,
                "and_then": 1, "comma_ving": 1,
            },
        )
        self.assertEqual(metrics["ai_vocab_hits"], 4)
        self.assertEqual(metrics["ai_vocab_top"], [["robust", 2], ["ensures", 1], ["seamless", 1]])

    def test_compare_api_and_cli_report_signed_deltas(self):
        before = self.text_file(
            "before.txt",
            "The job must check.\n"
            "The result of the test remains robust; it needs to exit via a gate upon failure.\n"
            "Figure 1 shows a step.\n"
            "There is a gap — and and\n"
            "The job will shows a note\n",
        )
        after = self.text_file("after.txt", "A job stops.\nA step is shown in Figure 1.")
        comparison = style_metrics.compare_files(before, after)
        self.assertEqual(set(comparison), {"before", "after", "deltas"})
        deltas = comparison["deltas"]
        self.assertEqual(deltas["words"], -27)
        self.assertAlmostEqual(deltas["stdev_sentence_len"], statistics.stdev([3, 7]) - statistics.stdev([4, 16, 5, 12]))
        self.assertEqual(deltas["starter_the_count"], -2)
        self.assertEqual(deltas["starter_the_pct"], -50.0)
        self.assertEqual(deltas["starter_a_count"], 2)
        self.assertEqual(deltas["starter_a_pct"], 100.0)
        self.assertEqual(deltas["figure_shows_count"], -1)
        self.assertEqual(deltas["shown_in_figure_count"], 1)
        self.assertEqual(deltas["markers"], dict.fromkeys(
            ("must", "of", "needs_to", "there_is_are", "via", "upon", "remains"), -1
        ))
        self.assertEqual(deltas["punctuation"], {"semicolons": -1, "em_dashes": -1})
        self.assertEqual(deltas["ai_vocab_hits"], -1)
        self.assertEqual(deltas["red_flags"], dict.fromkeys(comparison["before"]["red_flags"], -1))

        result = self.cli("--compare", before, after)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertRegex(result.stdout, r"Before +After +Delta")
        self.assertRegex(result.stdout, r"words +37 +10 +-27")
        self.assertRegex(result.stdout, r"starter_a_count +0 +2 +\+2")
        json_result = self.cli("--json", "--compare", before, after)
        self.assertEqual(json_result.returncode, 0, json_result.stderr)
        self.assertEqual(json_result.stderr, "")
        self.assertEqual(json.loads(json_result.stdout), comparison)

    def test_single_json_and_empty_schema(self):
        path = self.text_file("empty.txt", "", encoding="utf-8-sig")
        result = self.cli(path, "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        metrics = json.loads(result.stdout)
        self.assertEqual(metrics, style_metrics.analyze_file(path))
        self.assertEqual(
            set(metrics),
            {
                "file", "words", "all_words", "unique_words", "ttr", "sentences",
                "mean_sentence_len", "median_sentence_len", "stdev_sentence_len",
                "len_buckets", "starter_the_count", "starter_the_pct", "starter_a_count",
                "starter_a_pct", "figure_shows_count", "shown_in_figure_count",
                "markers", "punctuation", "ai_vocab_hits", "ai_vocab_top", "red_flags",
            },
        )
        self.assertEqual(metrics["file"], "empty.txt")
        for key, value in metrics.items():
            if isinstance(value, (int, float)):
                self.assertEqual(value, 0, key)
        for group in ("len_buckets", "markers", "punctuation"):
            self.assertTrue(all(value == 0 for value in metrics[group].values()), group)
        self.assertEqual(metrics["ai_vocab_top"], [])
        self.assertEqual(
            metrics["red_flags"],
            {
                "em_or_en_dash_hits": 0, "trailing_stopword_lines": [],
                "repeated_adjacent_words": [], "will_third_person_verb_hits": 0,
            },
        )
        one = style_metrics.analyze_file(self.text_file("single.txt", "A sentence."))
        self.assertEqual(one["stdev_sentence_len"], 0.0)

    def test_invalid_inputs_have_useful_stderr_without_traceback(self):
        corrupt = self.directory / "corrupt.docx"
        corrupt.write_bytes(b"plain bytes")
        unreadable = self.directory / "directory.txt"
        unreadable.mkdir()
        invalid_utf8 = self.directory / "encoding.txt"
        invalid_utf8.write_bytes(b"\xff\xfe\xff")
        cases = {
            self.directory / "missing.txt": "file not found",
            self.text_file("unsupported.csv", "text"): "unsupported format",
            corrupt: "cannot read DOCX archive",
            self.archive("missing-part.docx", {"other.xml": "<root/>"}): "missing word/document.xml",
            self.archive("malformed.docx", {"word/document.xml": "<document>"}): "malformed DOCX word/document.xml",
            self.archive("no-body.docx", {"word/document.xml": f'<w:document xmlns:w="{WORD_NS}"/>'}): "no WordprocessingML document body",
            unreadable: "cannot read file",
            invalid_utf8: "valid UTF-8",
        }
        for path, message in cases.items():
            with self.subTest(path=path.name):
                with self.assertRaisesRegex(style_metrics.InputError, re.escape(message)):
                    style_metrics.analyze_file(path)
                result = self.cli("--json", path)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertIn(path.name, result.stderr)
                self.assertIn(message, result.stderr)
                self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
