---
description: 번역투 표현과 고친 표현을 사용자 표현 사전에 넣는다. 형식 없이 평소 말하듯 쓰면 된다.
argument-hint: "<번역투 표현에 대해 하고 싶은 말>"
---

사용자의 말에서 번역투 표현과 고친 표현을 찾아 사용자 표현 사전에 넣는다.

사용자의 말: $ARGUMENTS

plugin 폴더는 `${CLAUDE_PLUGIN_ROOT}`다. 읽은 파일에 `<PLUGIN_ROOT>`나 CLAUDE_PLUGIN_ROOT 변수가 글자 그대로 남아 있으면 이 경로로 바꿔서 쓴다. 이 변수는 shell 환경변수가 아니므로 명령에는 경로를 직접 적는다.

`${CLAUDE_PLUGIN_ROOT}/skills/korean-doc-style/SKILL.md`를 읽고 "사용자의 표현 지적 처리" 절차를 따른다.

- 말이 비어 있으면 "어떤 표현을 어떻게 고치면 되는지 말씀해 주세요"라고 묻는다.
- 말에 표현이 여러 개 있으면 각각 한 항목으로 넣는다.
- 원문이 기본 제공분(`${CLAUDE_PLUGIN_ROOT}/skills/korean-doc-style/expressions.md`)에만 있으면 묻지 않고 사용자 사전에 넣는다. 사용자 사전의 항목이 우선한다.
