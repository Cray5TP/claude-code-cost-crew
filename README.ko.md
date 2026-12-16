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

## 🌱 처음이라면

Claude Code는 터미널에서 코드를 다뤄 주는 AI 도우미예요. 작은 일(파일 찾기, 페이지 읽기, 단순 수정)은 "서브에이전트"라는 조수에게 넘길 수 있는데, 어떤 AI 모델을 쓸지 정해 주지 않으면 가장 크고 비싼 모델을 슬쩍 써요. 상자 나르는 일에 수석 건축가를 부르는 셈이죠. 이 프로젝트는 일에 충분한 더 싼 모델로 정해 둔 조수 4개와, 얼마나 아꼈는지 재는 도구를 줘요. Claude Code를 많이 쓰고 비용을 줄이고 싶은 사람에게 맞아요. 대표 숫자 **5주에 $2,369 절약**은 같은 일을 Opus 가격으로 했을 때 드는 돈에서 실제 싼 모델 비용을 뺀 값이에요(공개 API 가격 기준이고, 글쓴이는 구독제라서 현금이 아니라 가치로 읽어 주세요).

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

**좋은 값과 나쁜 값:** 절약액은 클수록, "새는 비용"은 작을수록 좋아요. 새는 비용은 실수로 비싼 모델에서 돈 일이에요. 내 `measure.py` 결과에서 하위 에이전트 비용 대부분이 Opus라면 그것부터 고치세요. 시뮬레이션에서는 낮은 쪽 끝이 중요해요. 운이 나쁜 5%에서도 절약액이 크면, 운 좋은 추측에 기대지 않은 결과라는 뜻이에요.

방법·가정·한계는 **[결과 발표 자료 8장(PDF)](docs/results.ko.pdf)**([PPTX](docs/results.ko.pptx))에 있어요.

## 🔬 내 기록으로 재 보기

```sh
python measure.py
python analysis/analyze.py && python analysis/build_deck.py
```
로컬 대화 기록의 토큰 숫자만 읽고, 아무 데도 보내지 않아요.

## 📖 용어 풀이

- **Claude Code**: 터미널에서 코드 작업을 해 주는 Anthropic의 AI 도우미예요.
- **서브에이전트**: 메인 도우미가 작은 일을 넘기는 조수 AI예요. 덕분에 메인은 계획에 집중해요.
- **모델(Opus, Sonnet, Haiku, Fable)**: AI의 "크기"가 다른 종류예요. 큰 모델은 더 잘 생각하지만 비싸고, 작은 모델은 싸고 빨라요.
- **토큰**: AI가 읽고 쓰는 글자 조각(대략 짧은 단어 하나)이에요. 개수만큼 요금이 붙어요.
- **출력 $/100만 토큰**: AI가 답으로 쓴 글 100만 토큰당 가격이에요.
- **API 정가**: Anthropic이 공개한 토큰당 가격이에요. 구독자라도 사용량에 달러 값을 매기려고 썼어요.
- **effort(노력 수준)**: 답하기 전에 얼마나 오래 생각할지 정하는 설정이에요. 많이 생각하면 더 들어요.
- **grep**: 여러 파일 속 글자를 찾는 오래된 검색 도구예요.
- **새는 비용(leak)**: 더 싼 모델을 고르지 않아서 비싼 모델에 흘러간 지출이에요.
- **`general-purpose` 에이전트**: 기본으로 쓰는 만능 조수예요. 모델을 안 정하면 메인(비싼) 모델을 그대로 따라 해요.
- **frontmatter**: 에이전트 파일 맨 위의 작은 설정 칸이에요(어떤 모델, 어떤 도구를 쓸지).
- **기록(transcript)**: Claude Code가 세션마다 남기는 로그 파일이에요. 토큰 수도 들어 있어요.
- **몬테카를로 시뮬레이션**: 조금씩 다른 가정으로 계산을 1만 번 해 보고 답이 얼마나 흔들리는지 보는 방법이에요.
- **5~95번째 백분위**: 가장 운 좋은 쪽과 나쁜 쪽 5%씩을 빼고, 가운데 90%를 덮는 범위예요.
- **중앙값 / 로그 눈금**: 중앙값은 순서대로 세웠을 때 가운데 값이에요. 로그 눈금은 한 칸마다 값이 곱해지는 축이라 아주 작은 수와 큰 수를 한 그림에 담아요.
- **반사실(counterfactual)**: "그렇지 않았다면 어땠을까"예요. 여기서는 전부 Opus가 했다면 든 비용이에요.
- **PDF / PPTX**: 결과 발표 자료를 문서로, 그리고 고칠 수 있는 슬라이드 파일로 낸 거예요.

## ⭐ 도움이 됐다면

별을 눌러 다른 사람도 찾을 수 있게 해 주시고, `measure.py` 결과를 이슈로 공유해 주세요.

## 📄 라이선스
MIT
