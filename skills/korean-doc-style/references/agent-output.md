# sub-agent의 결과 형식

각 agent는 답의 마지막에 ```json block 하나로 결과를 낸다. block 밖의 설명은 짧게 쓴다. 문자열 안의 큰따옴표는 `\"`로 쓴다.

## style-reviewer

```json
{"findings": [
  {"block_id": "b12", "original": "문서에서 그대로 따온 표현", "rule": 3,
   "suggestion": "고친 표현", "reason": "한 줄"}
]}
```

- `block_id`: `doc_to_text.py`가 매긴 block의 id
- `rule`: `SKILL.md`의 규칙 번호 1~11
- 규칙 1에 걸린 제목이 주장을 담고 있으면 `suggestion`을 "제목: …\n첫 문장: …" 두 줄로 쓴다.

## flow-reviewer

```json
{"conclusion_first": false,
 "sections": [{"section": 3, "title": "절의 제목", "claim": "그 절의 주장 한 줄",
               "link_from_previous": "앞 절에서 이어지는 이유"}],
 "breaks": [{"section": 5, "problem": "무엇이 끊기는지", "proposal": "어떻게 고칠지"}],
 "proposed_order": [11, 2, 3, 4]}
```

- `section`: `doc_to_text.py`가 매긴 절 번호(슬라이드 형태에서는 장 번호)
- `conclusion_first`: 첫 절(슬라이드 형태면 표지 다음 장)에 독자가 내릴 판단이나 알아야 할 답이 있을 때만 `true`
- `link_from_previous`: 말할 수 없으면 `null`
- `claim`을 "…에 대한 정보"로밖에 쓸 수 없는 절은 `breaks`에 넣는다.
- `proposed_order`: 구성 규칙에 맞는 절 순서. 새로 써야 할 절(예: 결론)은 `breaks`의 `proposal`에 적는다.

## fact-checker

```json
{"scope": "수치와 사양 5건 점검, 그 밖의 수치와 사양 약 20건은 점검하지 않음",
 "sources_available": {"web": true, "internal": ["Jira", "Confluence"]},
 "claims": [{"quote": "문서에서 그대로 따온 문장", "kind": "수치",
             "verdict": "틀림", "source": "https://…", "fix": "고칠 문장"}],
 "logic": [{"quote": "문서에서 그대로 따온 문장", "problem": "무엇이 맞지 않는지",
            "impact": "결론이 바뀜"}]}
```

- `kind`: `"수치"`, `"외부 사실"`, `"결론의 근거"` 중 하나
- `verdict`: `"확인됨"`, `"틀림"`, `"확인 불가"`, `"근거 누락"` 중 하나
- `source`: URL, "파일 경로:위치", 사내 문서의 제목과 주소 중 하나. `"확인됨"`과 `"틀림"`에는 반드시 있어야 한다. 없으면 `null`
- `fix`: `"틀림"`이면 고칠 문장. `"확인됨"`인데 문서에 출처가 없으면 붙일 출처 표기. 그 밖에는 `null`
- `impact`: `"결론이 바뀜"`, `"절의 주장이 바뀜"`, `"참고"` 중 하나. 기준은 `fact-checker.md`의 "논리 지적의 등급"을 따른다.
- `scope`: 점검한 핵심 주장의 수와 점검하지 않은 주장의 대략적인 수.
- `sources_available.internal`: 실제로 쓸 수 있었던 사내 자료의 종류. 없으면 빈 배열

## claim-researcher

```json
{"sources_available": {"web": true, "internal": []},
 "items": [{"number": 3, "quote": "문서에서 그대로 따온 문장", "verdict": "틀림",
            "source": "https://…", "fix": "고칠 문장",
            "searched": ["이번에 열어 본 자료의 제목과 주소"], "note": null}]}
```

- `number`: 문서의 "확인 필요" 번호
- `verdict`: `"확인됨"`, `"틀림"`, `"확인 불가"`, `"작성자 판단 필요"` 중 하나
- `source`: `"확인됨"`과 `"틀림"`에는 반드시 있어야 한다. 없으면 `null`
- `fix`: `"틀림"`이면 고칠 문장. 그 밖에는 `null`
- `searched`: 열어 봤지만 판정에 쓰지 못한 자료까지 모두 적는다.
- `note`: 일부만 확인됐거나 2차 자료로 판정했을 때 그 내용. 없으면 `null`

## diff-checker

```json
{"missing": [{"original_quote": "원문에만 있는 주장이나 수치", "note": "한 줄"}],
 "added": [{"rewritten_quote": "수정본에만 있는 주장", "note": "한 줄"}],
 "strength_changed": [{"original_quote": "…", "rewritten_quote": "…", "note": "한 줄"}]}
```

## command가 결과를 받을 때

1. 답에서 마지막 ```json block을 꺼내 형식을 확인한다.
2. block이 없거나 형식이 맞지 않으면 그 agent를 한 번 다시 실행한다.
3. 또 실패하면 그 부분을 비워 두고, 결과물이나 요약에 "이 항목은 검토 결과를 얻지 못했습니다"라고 적는다.
