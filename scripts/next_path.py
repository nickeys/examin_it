#!/usr/bin/env python3
"""결과 파일이 이미 있으면 확장자 앞에 .2, .3을 붙인 빈 경로를 돌려준다."""
import os
import sys


def next_path(path):
    if not os.path.exists(path):
        return path
    root, ext = os.path.splitext(path)
    n = 2
    while os.path.exists("%s.%d%s" % (root, n, ext)):
        n += 1
    return "%s.%d%s" % (root, n, ext)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("사용법: next_path.py <경로>", file=sys.stderr)
        sys.exit(2)
    print(next_path(sys.argv[1]))
