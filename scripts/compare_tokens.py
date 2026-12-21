#!/usr/bin/env python3
"""원문과 수정본의 숫자, 영문 식별자를 개수로 대조한다. 위치는 따지지 않는다."""
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from doc_to_text import extract_file  # noqa: E402

TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9_./-]*|\d+(?:,\d{3})*(?:\.\d+)?")


def tokens(text):
    found = (m.group(0).rstrip("./-") for m in TOKEN.finditer(text))
    return Counter(t for t in found if t)


def _file_tokens(path):
    return tokens(" ".join(b["text"] for b in extract_file(path)["blocks"]))


def compare(original_path, rewritten_path):
    a, b = _file_tokens(original_path), _file_tokens(rewritten_path)
    return {"missing": sorted((a - b).elements()), "added": sorted((b - a).elements())}


def main(argv):
    if len(argv) != 3:
        print("사용법: compare_tokens.py <원문> <수정본>", file=sys.stderr)
        return 2
    result = compare(argv[1], argv[2])
    json.dump(result, sys.stdout, ensure_ascii=False, indent=1)
    print()
    return 0 if not result["missing"] and not result["added"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
