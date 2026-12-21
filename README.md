# examin_it

한국어 기술 문서를 검토하고 고쳐 쓰는 Claude Code plugin이다. Claude가 쓴 문서에 남는 번역투 표현과 미괄식 구성을 고치고, 작성 과정을 모르는 sub-agent가 사실관계를 다시 확인한다.

## 명령

| 명령 | 하는 일 | 결과물 |
|---|---|---|
| `/examin_it:rewrite [파일 \| 폴더 \| 주소]` | 구성, 문장, 그림, 사실관계를 고쳐 쓴다. | `<이름>.rewritten.<확장자>` |
| `/examin_it:review [파일 \| 폴더 \| 주소]` | 고치지 않고 검토 의견만 낸다. | `<이름>.review.html` |
| `/examin_it:summary [파일 \| 폴더 \| 주소]` | 문서를 요약해 정리한다. 원본의 그림은 본문에 살리고, 세부 정보는 접어 두고 펼쳐 본다. | `<이름>.summary.html` |
| `/examin_it:write <주제>` | 주제를 조사해 보고서를 쓴다. | HTML 보고서 |
| `/examin_it:term <하고 싶은 말>` | 번역투 표현과 고친 표현을 사용자 사전에 넣는다. | `~/.claude/examin_it/expressions.md` |

- 입력 형식은 html, md, txt, pdf, docx다. 입력을 생략하면 현재 폴더에서 문서를 찾는다.
- 원본은 고치지 않는다. 같은 이름의 결과 파일이 있으면 `.2`, `.3`을 붙인다.
- html, md, txt는 같은 형식으로, pdf와 docx는 HTML로 결과가 나온다.
- 슬라이드 형태의 HTML은 슬라이드 형태를 유지한다.
- 대화 중에 "이 표현은 번역투야"처럼 말하면 명령 없이도 사용자 사전에 넣는다.

## 설치

```sh
claude --plugin-dir /path/to/examin_it
```

필요한 것은 Python 3와 `pdftotext`(PDF를 읽을 때만)다. Python package는 따로 설치하지 않는다.

## 권한

검토 한 번에 script 실행, 웹 검색, 웹 페이지 읽기가 여러 번 일어나서 권한 확인 창이 자주 뜬다. 자주 쓴다면 `~/.claude/settings.json`에 아래 항목을 넣는다.

```json
{
  "permissions": {
    "allow": [
      "Bash(python3 /path/to/examin_it/scripts/*)",
      "Read(~/.claude/examin_it/**)",
      "WebSearch",
      "WebFetch"
    ]
  }
}
```

사내 자료(Jira, Confluence 등)는 해당 MCP 도구가 연결되어 있고 조회 권한을 허용했을 때만 사실 확인에 쓴다. 쓰지 못한 경우에는 결과 요약에 그 사실이 나온다.

## 알아 둘 점

- plugin 폴더 안에 있는 문서에는 결과 파일을 저장하지 못한다. Claude Code가 plugin 폴더에 쓰는 일을 막기 때문이다.
- claude.ai 주소는 그 주소를 읽는 도구가 session에 연결되어 있을 때만 읽는다. 읽지 못하면 파일로 내려받아 경로를 넘긴다.
- 웹 검색어에는 공개된 기술 용어만 넣는다. 제품 코드명이나 문서의 문장은 넣지 않는다.
- 논리는 개수 제한 없이 문서 전체를 점검한다. 결론이 근거에서 나오는지, 모순이나 비약이 없는지 본다.
- 출처로 하는 사실 확인은 수치와 규격·제품 사양만 대상으로 하고 많아도 5개까지 본다. 그 밖의 사실은 확인하지 않으며, 결과 요약에 그 범위가 나온다.
- sub-agent는 Opus로 실행한다.
- 사실 확인에서 근거를 찾지 못한 문장은 지우지 않고 번호가 붙은 "확인 필요" 표시를 붙인다. 이유와 찾아본 자료는 문서 맨 끝의 "확인이 필요한 항목" 절에 모은다.

## 구조

```
.claude-plugin/plugin.json
commands/            review, rewrite, summary, write, term
agents/              style-reviewer, flow-reviewer, fact-checker, diff-checker
skills/korean-doc-style/
  SKILL.md           문체 규칙 8개와 구성 규칙
  expressions.md     기본 표현 사전
  references/        입력 처리, agent 결과 형식
scripts/             본문 추출, 내용 대조, 경로 처리
tests/               unittest와 시험용 문서
```

## test

```sh
python3 -m unittest discover -s tests
```
