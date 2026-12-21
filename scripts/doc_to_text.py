#!/usr/bin/env python3
"""문서 파일에서 본문 block과 문서 형태를 뽑는다.

지원 형식: HTML, Markdown, 텍스트, docx, PDF(pdftotext 필요).
결과: {"form": "slides" | "report", "blocks": [...], "format": ...}
block: {"id", "kind": heading | text | note | svg_text, "level", "section", "text"}
"""
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from html.parser import HTMLParser
from xml.etree import ElementTree

SKIP = {"script", "style", "head", "template", "noscript"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
INLINE = {"a", "abbr", "b", "bdi", "bdo", "br", "cite", "code", "data", "dfn", "em", "i", "kbd", "mark",
          "q", "s", "samp", "small", "span", "strong", "sub", "sup", "time", "u", "var", "wbr", "font"}
HEADING = re.compile(r"^h([1-6])$")
NOTE_CLASS = re.compile(r"^(speaker[-_]?)?notes?$", re.I)
MIN_SLIDES = 3


class Node:
    def __init__(self, tag, attrs=None, parent=None):
        self.tag = tag
        self.attrs = dict(attrs or [])
        self.parent = parent
        self.children = []  # Node 또는 str

    @property
    def classes(self):
        return (self.attrs.get("class") or "").split()


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root")
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        if self.cur.tag == "p" and tag not in INLINE and tag not in VOID:
            self.cur = self.cur.parent
        if self.cur.tag == "li" and tag == "li":
            self.cur = self.cur.parent
        node = Node(tag, attrs, self.cur)
        self.cur.children.append(node)
        if tag not in VOID:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def _norm(s):
    return re.sub(r"\s+", " ", s).strip()


def _all_text(node):
    out = []
    for c in node.children:
        if isinstance(c, str):
            out.append(c)
        elif c.tag not in SKIP:
            out.append(" " if c.tag == "br" else _all_text(c))
    return "".join(out)


def _has_heading(node):
    for c in node.children:
        if isinstance(c, Node) and (HEADING.match(c.tag) or _has_heading(c)):
            return True
    return False


SLIDE_CLASS = re.compile(r"(^|[-_])(slide|page)s?($|[-_])", re.I)
DECK_CLASS = re.compile(r"(^|[-_])(deck|slides|slideshow|reveal)($|[-_])", re.I)


def _find_slides(root):
    """슬라이드 묶음을 찾는다.

    같은 부모 아래에서 제목을 가진 형제가 MIN_SLIDES개 이상이고, class 이름이 slide 계열이거나
    부모의 class가 deck 계열일 때만 슬라이드로 본다. 후보가 여럿이면 가장 바깥의 묶음을 고른다.
    """
    best = (None, [])  # (깊이, 묶음)

    def visit(node, depth):
        nonlocal best
        groups = {}
        deck = any(DECK_CLASS.search(c) for c in node.classes)
        for c in node.children:
            if isinstance(c, Node) and c.tag not in SKIP:
                for cls in c.classes:
                    if SLIDE_CLASS.search(cls):
                        groups.setdefault((c.tag, cls), []).append(c)
                if deck:
                    groups.setdefault((c.tag, None), []).append(c)
        for members in groups.values():
            titled = [m for m in members if _has_heading(m)]
            if len(titled) < MIN_SLIDES or len(titled) * 2 < len(members):
                continue
            if best[0] is None or depth < best[0] or (depth == best[0] and len(members) > len(best[1])):
                best = (depth, members)
        for c in node.children:
            if isinstance(c, Node) and c.tag not in SKIP:
                visit(c, depth + 1)

    visit(root, 0)
    return best[1]


def _is_note(node):
    return any(NOTE_CLASS.match(c) for c in node.classes)


def extract(html):
    builder = TreeBuilder()
    builder.feed(html or "")
    builder.close()
    slides = _find_slides(builder.root)
    slide_ids = {id(s): i + 1 for i, s in enumerate(slides)}
    form = "slides" if slides else "report"
    blocks = []
    state = {"section": 0}

    def emit(kind, text, level=None):
        text = _norm(text)
        if text:
            blocks.append({"id": "b%d" % (len(blocks) + 1), "kind": kind, "level": level,
                           "section": state["section"], "text": text})

    def svg(node):
        for c in node.children:
            if isinstance(c, Node):
                if c.tag == "text":
                    emit("svg_text", _all_text(c))
                elif c.tag not in ("title", "desc", "style", "script"):
                    svg(c)

    def walk(node, in_note):
        if id(node) in slide_ids:
            state["section"] = slide_ids[id(node)]
        in_note = in_note or _is_note(node)
        m = HEADING.match(node.tag)
        if m:
            level = int(m.group(1))
            if form == "report" and level <= 2 and not in_note:
                state["section"] += 1
            emit("note" if in_note else "heading", _all_text(node), None if in_note else level)
            return
        buf = []

        def flush():
            if buf:
                emit("note" if in_note else "text", "".join(buf))
                buf.clear()

        def gather(n):
            for c in n.children:
                if isinstance(c, str):
                    buf.append(c)
                elif c.tag in SKIP:
                    continue
                elif c.tag == "br":
                    buf.append(" ")
                elif c.tag == "svg":
                    flush()
                    svg(c)
                elif c.tag in INLINE and not _is_note(c) and id(c) not in slide_ids:
                    gather(c)
                else:
                    flush()
                    walk(c, in_note)

        gather(node)
        flush()

    walk(builder.root, False)
    return {"form": form, "blocks": blocks}


LIST_ITEM = re.compile(r"^\s*([-*+]|\d+[.)])\s+")


def extract_markdown(text):
    blocks = []
    section = 0
    para = []
    in_code = False

    def emit(kind, body, level=None):
        body = _norm(body)
        if body:
            blocks.append({"id": "b%d" % (len(blocks) + 1), "kind": kind, "level": level,
                           "section": section, "text": body})

    def flush():
        if para:
            emit("text", " ".join(para))
            para.clear()

    for line in (text or "").splitlines():
        if line.lstrip().startswith("```") or line.lstrip().startswith("~~~"):
            flush()
            in_code = not in_code
            continue
        if in_code:
            continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if m:
            flush()
            level = len(m.group(1))
            if level <= 2:
                section += 1
            emit("heading", m.group(2), level)
        elif not line.strip():
            flush()
        elif LIST_ITEM.match(line) or line.lstrip().startswith("|"):
            flush()
            para.append(LIST_ITEM.sub("", line))
        else:
            para.append(line)
    flush()
    return {"form": "report", "blocks": blocks}


W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
DOCX_HEADING = re.compile(r"^(?:heading|제목)\s*([1-6])$", re.I)


def _docx_style_names(z):
    """styleId -> style 이름. 한국어 Word는 styleId를 "1", "2" 같은 숫자로 쓴다."""
    try:
        styles = ElementTree.fromstring(z.read("word/styles.xml"))
    except KeyError:
        return {}
    names = {}
    for s in styles.iter(W + "style"):
        name = s.find(W + "name")
        if name is not None:
            names[s.get(W + "styleId", "")] = name.get(W + "val", "")
    return names


def extract_docx(path):
    with zipfile.ZipFile(path) as z:
        root = ElementTree.fromstring(z.read("word/document.xml"))
        names = _docx_style_names(z)
    blocks = []
    section = 0
    for p in root.iter(W + "p"):
        text = _norm("".join(t.text or "" for t in p.iter(W + "t")))
        if not text:
            continue
        style = p.find(W + "pPr/" + W + "pStyle")
        m = None
        if style is not None:
            sid = style.get(W + "val", "")
            m = DOCX_HEADING.match(names.get(sid, "")) or (None if sid in names else DOCX_HEADING.match(sid))
        level = int(m.group(1)) if m else None
        if level and level <= 2:
            section += 1
        blocks.append({"id": "b%d" % (len(blocks) + 1), "kind": "heading" if level else "text",
                       "level": level, "section": section, "text": text})
    return {"form": "report", "blocks": blocks}


def extract_pdf(path):
    if not shutil.which("pdftotext"):
        return {"form": "report", "blocks": [], "error": "pdftotext 없음"}
    out = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, check=True).stdout
    blocks = []
    for para in re.split(r"\n\s*\n", out.decode("utf-8", "replace")):
        para = _norm(para)
        if para:
            blocks.append({"id": "b%d" % (len(blocks) + 1), "kind": "text", "level": None,
                           "section": 0, "text": para})
    return {"form": "report", "blocks": blocks}


FORMATS = {".html": "html", ".htm": "html", ".md": "md", ".txt": "txt", ".docx": "docx", ".pdf": "pdf"}


def extract_file(path):
    ext = os.path.splitext(path)[1].lower()
    fmt = FORMATS.get(ext)
    if fmt is None:
        raise ValueError("지원하지 않는 형식: %s" % ext)
    if fmt == "docx":
        result = extract_docx(path)
    elif fmt == "pdf":
        result = extract_pdf(path)
    else:
        with open(path, encoding="utf-8-sig", errors="replace") as f:
            body = f.read()
        result = extract(body) if fmt == "html" else extract_markdown(body)
    result["format"] = fmt
    return result


def main(argv):
    if len(argv) != 2:
        print("사용법: doc_to_text.py <파일>", file=sys.stderr)
        return 2
    try:
        result = extract_file(argv[1])
    except (OSError, ValueError, zipfile.BadZipFile, KeyError, subprocess.CalledProcessError) as e:
        print("읽기 실패: %s" % e, file=sys.stderr)
        return 1
    json.dump(result, sys.stdout, ensure_ascii=False, indent=1)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
