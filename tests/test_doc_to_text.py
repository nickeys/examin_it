import os
import sys
import tempfile
import unittest
import zipfile
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import doc_to_text
from doc_to_text import extract, extract_file, extract_markdown

REPORT = """<html><head><style>p{color:red}</style><script>var a="코드";</script></head>
<body><h1>제목</h1><p>첫 문단 16 GB/s</p><h2>업계 현황</h2><p>둘째 문단</p>
<svg><text x="1" y="2">그림 글자</text></svg></body></html>"""

SLIDES = """<html><body>
<section class="slide"><h1>표지</h1><p>부제</p></section>
<section class="slide"><h2>둘째 장</h2><p>본문</p><aside class="notes">발표자 메모</aside></section>
<section class="slide"><h2>셋째 장</h2><p>본문 둘</p></section>
</body></html>"""

MD = "# 제목\n\n첫 문단\n\n## 업계 현황\n\n둘째 문단\n"


class TestExtractHtml(unittest.TestCase):
    def test_script_and_style_are_dropped(self):
        texts = " ".join(b["text"] for b in extract(REPORT)["blocks"])
        self.assertNotIn("코드", texts)
        self.assertNotIn("color", texts)

    def test_headings_carry_level(self):
        heads = [(b["level"], b["text"]) for b in extract(REPORT)["blocks"] if b["kind"] == "heading"]
        self.assertEqual(heads, [(1, "제목"), (2, "업계 현황")])

    def test_svg_text_is_separate_kind(self):
        svg = [b["text"] for b in extract(REPORT)["blocks"] if b["kind"] == "svg_text"]
        self.assertEqual(svg, ["그림 글자"])

    def test_ids_are_sequential(self):
        ids = [b["id"] for b in extract(REPORT)["blocks"]]
        self.assertEqual(ids, ["b%d" % i for i in range(1, len(ids) + 1)])

    def test_plain_document_is_report(self):
        self.assertEqual(extract(REPORT)["form"], "report")

    def test_empty_input(self):
        self.assertEqual(extract(""), {"form": "report", "blocks": []})

    def test_repeated_sections_are_slides(self):
        self.assertEqual(extract(SLIDES)["form"], "slides")

    def test_slide_section_numbers_follow_slides(self):
        d = extract(SLIDES)
        by_text = {b["text"]: b["section"] for b in d["blocks"]}
        self.assertEqual((by_text["표지"], by_text["둘째 장"], by_text["본문 둘"]), (1, 2, 3))

    def test_speaker_notes_are_note_kind(self):
        notes = [b["text"] for b in extract(SLIDES)["blocks"] if b["kind"] == "note"]
        self.assertEqual(notes, ["발표자 메모"])


class TestExtractMarkdown(unittest.TestCase):
    def test_markdown_headings_and_paragraphs(self):
        d = extract_markdown(MD)
        heads = [(b["level"], b["text"]) for b in d["blocks"] if b["kind"] == "heading"]
        self.assertEqual(heads, [(1, "제목"), (2, "업계 현황")])
        self.assertEqual(len([b for b in d["blocks"] if b["kind"] == "text"]), 2)
        self.assertEqual(d["form"], "report")

    def test_markdown_code_block_is_dropped(self):
        d = extract_markdown("문단\n\n```\nsecret_code = 1\n```\n\n끝\n")
        texts = " ".join(b["text"] for b in d["blocks"])
        self.assertNotIn("secret_code", texts)
        self.assertIn("끝", texts)


class TestExtractFile(unittest.TestCase):
    def test_extract_file_reports_format(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "한글 이름.md")
            with open(p, "w", encoding="utf-8") as f:
                f.write(MD)
            r = extract_file(p)
            self.assertEqual(r["format"], "md")
            self.assertEqual(r["blocks"][0]["text"], "제목")

    def test_extract_file_html(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "a.html")
            with open(p, "w", encoding="utf-8") as f:
                f.write(REPORT)
            self.assertEqual(extract_file(p)["format"], "html")

    def test_docx_headings_and_paragraphs(self):
        xml = ('<?xml version="1.0" encoding="UTF-8"?>'
               '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
               '<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>문서 제목</w:t></w:r></w:p>'
               '<w:p><w:r><w:t>본문 </w:t></w:r><w:r><w:t>한 줄</w:t></w:r></w:p>'
               '<w:p></w:p>'
               '</w:body></w:document>')
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "a.docx")
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("word/document.xml", xml)
            r = extract_file(p)
        self.assertEqual(r["format"], "docx")
        self.assertEqual([(b["kind"], b["level"], b["text"]) for b in r["blocks"]],
                         [("heading", 1, "문서 제목"), ("text", None, "본문 한 줄")])

    def test_pdf_without_pdftotext_reports_error(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "a.pdf")
            open(p, "wb").close()
            with mock.patch.object(doc_to_text.shutil, "which", return_value=None):
                r = extract_file(p)
        self.assertEqual(r, {"form": "report", "blocks": [], "format": "pdf", "error": "pdftotext 없음"})


SECTIONED_REPORT = """<html><body><h1>보고서</h1>
<section class="sec"><h2>1절</h2><p>가</p></section>
<section class="sec"><h2>2절</h2><p>나</p></section>
<section class="sec"><h2>3절</h2><p>다</p></section>
</body></html>"""

REPORT_WITH_CARDS = """<html><body><h2>1절</h2><div class="grid">
<div class="card"><h3>카드 1</h3><p>가</p></div><div class="card"><h3>카드 2</h3><p>나</p></div>
<div class="card"><h3>카드 3</h3><p>다</p></div></div>
<h2>2절</h2><p>라</p><h2>3절</h2><p>마</p></body></html>"""

DECK_WITH_CARDS = """<html><body>
<div class="slide"><h1>표지</h1></div>
<div class="slide"><h2>둘째 장</h2>
<div class="card"><h3>a</h3></div><div class="card"><h3>b</h3></div><div class="card"><h3>c</h3></div>
<div class="card"><h3>d</h3></div><div class="card"><h3>e</h3></div></div>
<div class="slide"><h2>셋째 장</h2><p>본문</p></div>
<div class="slide"><h2>넷째 장</h2><p>본문</p></div>
</body></html>"""

REVEAL = """<html><body><div class="reveal"><div class="slides">
<section><h1>표지</h1></section><section><h2>둘째 장</h2><p>가</p></section>
<section><h2>셋째 장</h2><p>나</p></section></div></div></body></html>"""


def _sections(result, kind="heading"):
    return [(b["section"], b["text"]) for b in result["blocks"] if b["kind"] == kind]


class SlideDetectionTest(unittest.TestCase):
    def test_sectioned_report_is_not_slides(self):
        r = extract(SECTIONED_REPORT)
        self.assertEqual(r["form"], "report")
        self.assertEqual(_sections(r)[1:], [(2, "1절"), (3, "2절"), (4, "3절")])

    def test_cards_in_report_do_not_become_slides(self):
        r = extract(REPORT_WITH_CARDS)
        self.assertEqual(r["form"], "report")
        self.assertEqual([s for s, t in _sections(r) if t.endswith("절")], [1, 2, 3])

    def test_cards_inside_a_slide_do_not_win(self):
        r = extract(DECK_WITH_CARDS)
        self.assertEqual(r["form"], "slides")
        self.assertEqual([s for s, t in _sections(r) if not len(t) == 1], [1, 2, 3, 4])
        self.assertEqual({s for s, t in _sections(r) if len(t) == 1}, {2})

    def test_classless_sections_under_deck_are_slides(self):
        r = extract(REVEAL)
        self.assertEqual(r["form"], "slides")
        self.assertEqual([s for s, _ in _sections(r)], [1, 2, 3])


def _docx(path, body, styles=None):
    ns = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", "<w:document %s><w:body>%s</w:body></w:document>" % (ns, body))
        if styles:
            z.writestr("word/styles.xml", "<w:styles %s>%s</w:styles>" % (ns, styles))


class DocxStyleNameTest(unittest.TestCase):
    def test_numeric_style_id_resolves_through_styles_xml(self):
        body = ('<w:p><w:pPr><w:pStyle w:val="1"/></w:pPr><w:r><w:t>개요</w:t></w:r></w:p>'
                '<w:p><w:r><w:t>본문</w:t></w:r></w:p>'
                '<w:p><w:pPr><w:pStyle w:val="2"/></w:pPr><w:r><w:t>배경</w:t></w:r></w:p>')
        styles = ('<w:style w:type="paragraph" w:styleId="1"><w:name w:val="heading 1"/></w:style>'
                  '<w:style w:type="paragraph" w:styleId="2"><w:name w:val="heading 2"/></w:style>')
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "한글 문서.docx")
            _docx(p, body, styles)
            r = extract_file(p)
        self.assertEqual([(b["kind"], b["level"], b["section"]) for b in r["blocks"]],
                         [("heading", 1, 1), ("text", None, 1), ("heading", 2, 2)])

    def test_numeric_style_id_without_heading_name_is_text(self):
        body = '<w:p><w:pPr><w:pStyle w:val="1"/></w:pPr><w:r><w:t>본문</w:t></w:r></w:p>'
        styles = '<w:style w:type="paragraph" w:styleId="1"><w:name w:val="List Paragraph"/></w:style>'
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "a.docx")
            _docx(p, body, styles)
            r = extract_file(p)
        self.assertEqual(r["blocks"][0]["kind"], "text")


class EncodingTest(unittest.TestCase):
    def test_bom_does_not_hide_first_heading(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "a.md")
            with open(p, "w", encoding="utf-8-sig") as f:
                f.write("# 제목\n\n본문\n")
            r = extract_file(p)
        self.assertEqual(r["blocks"][0]["kind"], "heading")


if __name__ == "__main__":
    unittest.main()
