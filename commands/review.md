---
description: 한국어 문서를 검토해 의견서를 만든다. 번역투 표현, 구성, 사실관계를 점검하며 문서는 고치지 않는다.
argument-hint: "[파일 경로 | 폴더 | 문서 주소]"
disable-model-invocation: true
---

문서를 검토해 의견서 한 파일을 만든다. 원본은 고치지 않는다.

입력: $ARGUMENTS

plugin 폴더는 `${CLAUDE_PLUGIN_ROOT}`다. 읽은 파일에 `<PLUGIN_ROOT>`나 CLAUDE_PLUGIN_ROOT 변수가 글자 그대로 남아 있으면 이 경로로 바꿔서 쓴다. 이 변수는 shell 환경변수가 아니므로 명령에는 경로를 직접 적는다.

## 절차

1. `${CLAUDE_PLUGIN_ROOT}/skills/korean-doc-style/references/input-handling.md`를 읽고 그 절차대로 입력을 처리한다.
2. `${CLAUDE_PLUGIN_ROOT}/skills/korean-doc-style/references/agent-output.md`를 읽는다.
3. 세 sub-agent를 한 번에 실행한다. 각 prompt에는 `DOC_PATH` 한 줄만 넣는다. 대화 내용, 내 의견, 다른 agent의 결과를 넣지 않는다.
   - `examin_it:style-reviewer`
   - `examin_it:flow-reviewer`
   - `examin_it:fact-checker`
4. 세 결과가 모두 온 뒤에 진행한다. 결과는 `agent-output.md`의 "command가 결과를 받을 때" 절차로 받는다.
5. `${CLAUDE_PLUGIN_ROOT}/skills/korean-doc-style/report-template.html`을 뼈대로 의견서를 만든다. `{{TITLE}}`은 "<문서 제목> 검토 의견", `{{META}}`는 원본 경로와 검토한 날짜다.
6. `<OUT_DIR>/<STEM>.review.html`로 저장한다. 저장 경로는 `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/next_path.py" "<OUT_DIR>/<STEM>.review.html"`로 정한다.
7. 저장한 경로와 요약 세 줄을 사용자에게 보여 준다. 대화에 쓰는 문장도 `SKILL.md`의 규칙을 따른다.

## 의견서의 구성

1. **요약**: 가장 중요한 문제 세 가지. 순서는 틀린 사실과 논리 문제, 구성 문제, 표현 문제다.
2. **구성**: 결론이 앞에 있는지, 절별 주장 한 줄(`sections`), 끊기는 지점과 고칠 방법(`breaks`), 제안하는 순서(`proposed_order`)
3. **표현**: 위치(절 번호), 원문, 고친 표현, 규칙, 이유의 표. 규칙 번호순으로 묶는다.
4. **사실관계**: 맨 위에 점검한 범위(`scope`)와 확인에 쓴 자료의 범위(`sources_available`), 판정별 개수, 주장별 판정 표(문장, 판정, 출처, 고칠 문장), 논리 지적(`impact`가 "결론이 바뀜", "절의 주장이 바뀜", "참고"인 순서로 싣고 등급을 함께 적는다)

판정은 `report-template.html`의 class로 표시한다. 확인됨은 `ok`, 틀림은 `wrong`, 확인 불가는 `unknown`, 근거 누락은 `missing`이다.

의견서의 문장은 `${CLAUDE_PLUGIN_ROOT}/skills/korean-doc-style/SKILL.md`의 규칙을 따른다.

## 결과를 본 사용자의 표현 지적 처리

"이 표현은 이렇게 고쳐야지" 같은 말이 나오면 `SKILL.md`의 "사용자의 표현 지적 처리" 절차로 사용자 사전에 넣고, 넣은 항목을 한 줄로 알린다.
