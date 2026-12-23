# examin_it

한국어 기술 문서를 검토하고 고쳐 쓰는 Claude Code plugin이다. Claude로 작성한 문서에서 번역투 문장을 고치고, 결론이 앞에 오도록 구성을 바꾸고, 수치와 논리가 맞는지 확인한다. 사실 확인은 문서 작성 과정을 전혀 모르는 sub-agent가 맡는다.

## 명령

| 명령 | 기능 | 결과물 |
|---|---|---|
| `/examin_it:rewrite [파일 \| 폴더 \| 주소]` | 문서의 구성, 문장, 그림, 사실관계를 고쳐서 새 문서를 만든다. | `<이름>.rewritten.<확장자>` |
| `/examin_it:review [파일 \| 폴더 \| 주소]` | 문서는 고치지 않고 검토 의견서를 만든다. | `<이름>.review.html` |
| `/examin_it:summary [파일 \| 폴더 \| 주소]` | 문서를 요약한다. 원본의 그림은 그대로 싣고, 세부 내용은 접어 두어 필요할 때 펼쳐 볼 수 있다. | `<이름>.summary.html` |
| `/examin_it:resolve <파일> [항목 번호]` | 문서에 남은 "확인 필요" 항목을 조사한다. 확인된 항목은 출처를 붙이고 표시를 지우며, 틀린 문장은 고친다. | `<이름>.resolved.<확장자>` |
| `/examin_it:write <주제>` | 주제를 조사해서 보고서를 작성한다. | HTML 보고서 |
| `/examin_it:term <표현>` | 번역투 표현과 고친 표현을 사용자 사전에 추가한다. | `~/.claude/examin_it/expressions.md` |

- html, md, txt, pdf, docx 파일을 읽는다. 입력을 생략하면 현재 폴더에 있는 문서를 찾아서 처리한다.
- 원본 파일은 수정하지 않는다. 결과 파일과 같은 이름의 파일이 이미 있으면 이름 뒤에 `.2`, `.3`을 붙인다.
- 결과 파일의 형식은 html, md, txt이면 원본과 같고, pdf와 docx이면 HTML이다.
- 슬라이드로 만든 HTML은 고친 뒤에도 슬라이드로 남는다.
- 대화 중에 "이 표현은 번역투야"라고 말하면 `term` 명령을 쓰지 않아도 사용자 사전에 추가한다.

## 설치

Claude Code 안에서 아래 명령을 실행한다. Claude Code 2.1.275 이상이 필요하다.

```
/plugin install examin_it --marketplace nickeys/examin_it
```

설치하지 않고 써 보거나 plugin을 고치면서 쓰려면 저장소를 clone한 뒤 폴더를 지정해서 Claude Code를 실행한다.

```sh
git clone git@github.com:nickeys/examin_it.git
claude --plugin-dir ./examin_it
```

Python 3가 필요하다. PDF를 읽으려면 `pdftotext`도 설치한다. 따로 설치할 Python package는 없다.

## 권한 설정

문서 하나를 검토하는 동안 script 실행, 웹 검색, 웹 페이지 읽기를 여러 번 하기 때문에 권한 확인 창이 자주 뜬다. 창을 줄이려면 `~/.claude/settings.json`에 아래 항목을 추가한다.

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

Jira, Confluence 같은 사내 자료는 MCP 도구가 연결되어 있고 조회 권한이 있을 때만 사실 확인에 쓴다. 사내 자료를 보지 못했으면 결과 요약에 적는다.

## 동작 방식과 제약

- plugin 폴더 안에 있는 문서는 처리하지 못한다. Claude Code가 plugin 폴더에는 파일을 쓰지 못하게 막아서 결과 파일을 저장할 수 없다.
- claude.ai 주소는 artifact를 읽는 도구가 연결된 session에서만 읽는다. 도구가 없으면 문서를 파일로 내려받은 뒤 파일 경로를 입력한다.
- 웹 검색어에는 공개된 기술 용어만 쓴다. 제품 코드명이나 문서에 있는 문장은 검색어에 넣지 않는다.
- 논리는 문서 전체를 점검한다. 결론이 근거로 뒷받침되는지, 모순이나 비약이 없는지 확인한다.
- 출처를 찾아 확인하는 대상은 수치와 규격·제품 사양이고, 문서 하나에 5개까지 확인한다. 확인하지 않은 항목이 얼마나 되는지는 결과 요약에 적는다.
- 근거를 찾지 못한 문장은 지우지 않고 문장 끝에 "확인 필요 1"처럼 번호를 단다. 이유와 찾아본 자료는 문서 맨 끝의 "확인이 필요한 항목" 절에 정리한다.
- sub-agent는 Opus로 실행한다.

## 표현 사전에 항목 추가하기

표현 사전은 두 곳에 있다.

| 사전 | 위치 | 쓰는 사람 |
|---|---|---|
| 공용 사전 | 저장소의 `skills/korean-doc-style/expressions.md` | plugin을 쓰는 모든 사람 |
| 사용자 사전 | `~/.claude/examin_it/expressions.md` | 본인 |

문서를 검토하다가 번역투 표현을 발견하면 `/examin_it:term`으로 사용자 사전에 추가한다. 사용자 사전은 본인이 실행할 때만 적용된다.

공용 사전은 저장소 관리자가 관리한다. 다른 사람에게도 쓸모가 있는 항목은 저장소의 GitHub issue에 아래 형식으로 제안한다.

```
- 원문: 번역투 표현이 들어간 문장
  고침: 고쳐 쓴 문장
  유형: 규칙 번호와 이름
  이유: 고친 이유
```

issue는 다른 사람도 읽는다. 제품 코드명, 프로젝트 이름, 사내 문서의 문장은 적지 않고, 예문은 공개된 기술 소재로 바꿔서 적는다.

## 폴더 구조

```
.claude-plugin/plugin.json
commands/            review, rewrite, summary, resolve, write, term
agents/              style-reviewer, flow-reviewer, fact-checker, claim-researcher, diff-checker
skills/korean-doc-style/
  SKILL.md           문체 규칙 10개와 구성 규칙
  expressions.md     기본 표현 사전
  references/        입력 처리 방법, agent 결과 형식
scripts/             본문 추출, 내용 대조, 결과 파일 경로 계산
tests/               unittest와 시험용 문서
```

## test 실행

```sh
python3 -m unittest discover -s tests
```
