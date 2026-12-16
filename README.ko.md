<p align="center"><img src="assets/hero.ko.png" alt="5주 실측 $2,369 절약" width="100%"></p>

<h1 align="center">💸 Opus에게 grep을 안 시켰더니<br>5주에 $2,369를 아꼈어요</h1>

<h3 align="center">Claude Code 하위 에이전트 4개가 일마다 그 일을 잘하는 가장 싼 모델로 보내요.<br>추정이 아니라 실제 1,437번 실행을 잰 결과예요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>💰 −50%</h2><b>넘긴 호출마다 비용 절반</b><br><sub>Opus였다면 $4,731 → 실제 $2,362</sub></td>
<td align="center" width="33%"><h2>🕳️ 97%</h2><b>새는 비용이 한 종류에서</b><br><sub><code>model:</code> 안 정한 <code>general-purpose</code></sub></td>
<td align="center" width="33%"><h2>🎲 $1,865+</h2><b>1만 번 시뮬레이션의 95%</b><br><sub>Opus가 토큰을 덜 썼다고 가정해도</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 30초 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#-내-기록으로-재-보기">🔬 내 기록으로 재 보기</a> · <a href="README.md">🇺🇸 English</a></p>

<p align="center"><img src="assets/savings.ko.png" alt="비용 구성" width="100%"></p>

> [!TIP]
> **이미 하위 에이전트를 쓰고 있다면** `python measure.py`부터 돌려 보세요. 내 기록에서 얼마나 아꼈고, 얼마가 아직 Opus로 새는지 보여 줘요.

<p align="center"><img src="assets/flow.gif" alt="Opus가 계획하고, 찾기는 Haiku, 읽기·수정은 Sonnet, 드문 최종 검수는 Fable" width="88%"></p>

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="Before and after" width="100%"></p>

왼쪽은 서브에이전트 원본 기록 줄(합성 데이터), 오른쪽은 같은 기록에 `python measure.py`를 돌린 실제 출력이에요. `python analysis/before_after.py`로 다시 만들 수 있어요.

## 🤖 에이전트 4개

| 에이전트 | 모델 | 쓰는 일 | 파일 수정 | 출력 $/100만 토큰 |
|---|---|---|:-:|--:|
| 🟢 `haiku-scout` | Haiku 5.5 | 파일 찾기, grep, 개수 세기, 사실 하나 확인 | 안 함 | 0.50 |
| 🟠 `sonnet-researcher` | Sonnet 5.5 | 웹 조사, 사실마다 출처 | 안 함 | 10 |
| 🟠 `sonnet-worker` | Sonnet 5.5 | 정해진 수정, 스크립트, 테스트 | 함 | 10 |
| 🟡 `fable-critic` | Fable 5.2 | 최종 검수, 세 경우만 | 안 함 | 40 |
| 🔵 메인 | Opus 5.5 | 계획·판단·통합 | 함 | 20 |

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="설치와 측정 실제 화면" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/claude-code-cost-crew
cd claude-code-cost-crew
sh install.sh ko         # Windows: .\install.ps1 -Lang ko
```
`~/.claude/agents/`에 복사하고, 이미 있는 파일은 덮어쓰지 않아요. [CLAUDE.snippet.md](CLAUDE.snippet.md)를 `~/.claude/CLAUDE.md`에 붙여 넣은 뒤 Claude Code를 다시 켜고 `/agents`로 확인해요.

## 📊 결과

제 Claude Code 5주 사용 기록(2026-11-06 ~ 12-12, 하위 에이전트 1,437번 실행)을 API 정가로 계산했어요. 저는 구독 요금제라서 실제로 낸 돈이 아니라 API로 환산한 값이에요.

- **$2,369 절약**: Sonnet·Haiku 하위 에이전트 호출 59,507번이 Opus였다면 $4,731, 실제로는 $2,362였어요.
- **새는 곳**: $4,972어치 하위 작업이 여전히 Opus로 돌았고, **그중 97%가 `model:`을 안 정한 `general-purpose` 에이전트**였어요.
- **반론 검증**: "Opus였다면 토큰을 덜 썼을 것"이라는 가정을 1만 번 시뮬레이션해도 95% 경우에서 **$1,865 이상** 아꼈어요.

방법·가정·한계는 **[결과 발표 자료 8장(PDF)](docs/results.ko.pdf)**([PPTX](docs/results.ko.pptx))에 있어요.

## 🔬 내 기록으로 재 보기

```sh
python measure.py
python analysis/analyze.py && python analysis/build_deck.py
```
로컬 대화 기록의 토큰 숫자만 읽고, 아무 데도 보내지 않아요.

## ⭐ 도움이 됐다면

별을 눌러 다른 사람도 찾을 수 있게 해 주시고, `measure.py` 결과를 이슈로 공유해 주세요.

## 📄 라이선스
MIT
