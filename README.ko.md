# claude-code-cost-crew

일의 종류마다 그 일을 잘하는 가장 싼 모델로 보내는 Claude Code 하위 에이전트 4개와, 메인 모델에게 언제 쓰라고 알려 주는 짧은 `CLAUDE.md` 규칙이에요.

| 에이전트 | 모델 | 쓰는 일 | 파일 수정 |
|---|---|---|---|
| `haiku-scout` | Haiku | 파일 찾기, grep, 개수 세기, 사실 하나 확인 | 안 함 |
| `sonnet-researcher` | Sonnet, effort medium | 웹 조사·요약, 사실마다 출처 | 안 함 |
| `sonnet-worker` | Sonnet, effort medium | 명확히 정해진 수정, 스크립트, 테스트 실행 | 함 |
| `fable-critic` | Fable, effort high | 반대편에서 보는 최종 검수, 아래 세 경우만 | 안 함 |

메인 모델(예: Opus)은 계획·판단·통합을 맡아요. 조회와 정해진 수정은 아래로 넘기고, 짧은 요약만 받아서 직접 확인한 뒤에 써요.

## fable-critic을 부르는 세 경우
1. 되돌리기 어려운 큰 설계를 확정하기 직전
2. 하위 에이전트가 같은 에러로 두 번 실패했을 때
3. 되돌리기 어려운 최종 결과(공개 수치·시험 정답·배포) 직전

## 설치
```sh
git clone https://github.com/Cray5TP/claude-code-cost-crew
sh claude-code-cost-crew/install.sh ko         # Windows: .\claude-code-cost-crew\install.ps1 -Lang ko
```
`~/.claude/agents/`(또는 `$CLAUDE_CONFIG_DIR/agents/`)에 복사해요. 이미 있는 파일은 덮어쓰지 않고 `skip`으로 알려요.
그다음 [CLAUDE.snippet.md](CLAUDE.snippet.md)를 `~/.claude/CLAUDE.md`에 붙여 넣고, Claude Code를 다시 켠 뒤 `/agents`로 확인해요.

## 고쳐 쓰기
- 에이전트 하나가 마크다운 파일 하나예요. 머리말에서 `model`·`effort`·`tools`를 정하고, 본문이 지시문이에요.
- 요금제에 없는 모델이면 `model:`을 바꿔요(예: `fable` 대신 `sonnet`).
- 고친 뒤 `python check.py`로 형식을 확인해요.

## 라이선스
MIT
