#!/usr/bin/env python3
"""폴더 바로 아래의 문서 파일을 이름순으로 찾는다. 이 plugin이 만든 결과 파일은 뺀다."""
import os
import sys

EXTENSIONS = (".html", ".htm", ".md", ".txt", ".pdf", ".docx")
OUTPUT_MARKS = (".rewritten.", ".review.", ".summary.", ".resolved.")


def find_docs(folder):
    found = []
    for name in sorted(os.listdir(folder)):
        path = os.path.join(folder, name)
        if not os.path.isfile(path) or not name.lower().endswith(EXTENSIONS):
            continue
        if any(mark in name for mark in OUTPUT_MARKS):
            continue
        found.append(path)
    return found


if __name__ == "__main__":
    for p in find_docs(sys.argv[1] if len(sys.argv) > 1 else "."):
        print(p)
