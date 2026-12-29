# 과거 Intelligence Index 기록

[archive.json](archive.json)은 2025년 12월 28일에서 2026년 12월 28일 사이의 작품 재생 구간에 대응하는 57개 시점, 136개 모델 출시판, 1,188개 점수 기록을 담는다. [Artificial Analysis의 분석 기사](https://artificialanalysis.ai/articles)에 실린 당시 차트에서 점수와 순서를 옮겼다. 9월 7일과 12월 18일의 지수 개정 발표에서는 공개 차트에 포함된 원점수도 추출했다. 각 행의 `source`가 원문으로 연결된다.

## 읽는 법

| 필드 | 의미 |
| --- | --- |
| `date`, `published` | 작품에 적용하는 날짜와 출처의 발행일 |
| `slug`, `releaseDate` | [모델 디렉터리](https://artificialanalysis.ai/models/releases)의 출시판 식별자와 출시일. [catalog.json](catalog.json)의 `releaseSlug`, `date`와 대응한다. |
| `name`, `companySlug` | 디렉터리 표기로 통일한 출시판 이름과 모델 개발사 |
| `version`, `score` | 차트에 표시된 지수 버전과 점수. 반올림된 발표 자료는 해당 정밀도를 유지한다. |
| `rank` | 해당 시점에 수록한 비교군 내 순서. 같은 출시판이 여러 설정으로 등장하면 가장 높은 점수만 남겼다. 표시 점수가 같으면 발표 차트의 순서를 따른다. |
| `cost`, `time` | 출처에서 확인한 과제당 비용(USD) 376건과 추론 시간(분) 82건. 해당 자료에서 확인할 수 없는 항목은 생략했다. |

기사마다 선정된 비교군이 다르고 실제 출시와 기사 발행 사이에는 시차가 있다. 따라서 이 순서는 해당 날짜에 전체 리더보드를 조회해 얻은 전수 순위와 다를 수 있다. 출시판이 다음 차트에서 빠졌더라도 서비스가 종료된 것으로 해석할 수 없다.

[지수 개정 내역](https://artificialanalysis.ai/methodology/intelligence-benchmarking)에 따라 평가 항목과 가중치가 달라진다. 가령 Claude Fable 5.1은 [9월 1일 v4.1.1](https://artificialanalysis.ai/articles/claude-fable-5-1)에서 66점, [9월 4일 v4.2](https://artificialanalysis.ai/articles/artificial-analysis-intelligence-index-v4-2)에서 57점, [9월 7일 v4.3](https://artificialanalysis.ai/articles/artificial-analysis-intelligence-index-v4-3)에서 약 53점으로 세 차트 모두 맨 앞에 있다. 과제당 시간과 비용은 [6월 15일 v4.1](https://artificialanalysis.ai/articles/artificial-analysis-intelligence-index-v4-1)부터 등장한다. 이전 차트의 전체 평가 비용과 토큰 처리 속도는 단위가 다르다.

## 여러 출처를 결합한 시점

- 2025년 12월 28일 시작 행은 [12월 17일 발표 차트](https://artificialanalysis.ai/articles/gemini-3-flash-everything-you-need-to-know)를 이월해 `carry-in`으로 표시했다. 별도의 [legacy.json](legacy.json)에는 12월 27일자 홈페이지 보관본이 포함되어 있다.
- 2026년 11월 9일 [Muse Ember 기사](https://artificialanalysis.ai/articles/meta-s-muse-ember-is-the-cheapest-model-scoring-36-on-the-intelligence-index)의 비교군에 [당일 별도 보도](https://llmlearner.com/models/claude-fable-5-2)로 확인한 Claude Fable 5.2를 추가했다. [11월 17일 발표 차트](https://artificialanalysis.ai/articles/openai-has-the-2-model-in-the-intelligence-index-with-the-release-of-gpt-6-2-astra-and-gpt-6-2-sol)에서도 같은 65점으로 1위다.
- 11월 18일은 [Gemini 4 Neon 기사](https://artificialanalysis.ai/articles/gemini-4-neon-intelligence-gain)의 산점도와 과제당 시간·비용 차트를 사용했다. Neon과 Carbon 외 모델의 정수 점수는 같은 지수 버전의 전날 차트에서 가져와 `scoreSource`에 명시했다.
- 12월 18일 [v5.1 발표 차트](https://artificialanalysis.ai/articles/artificial-analysis-intelligence-index-v5-1)에 [같은 날 Gemini Helium 발표 차트](https://artificialanalysis.ai/articles/gemini-helium)를 대조해 Helium을 추가했다.

프로젝트 루트에서 `python3 scripts/archive_check.py`를 실행하면 중복, 순서, 날짜, 점수 범위, 현재 카탈로그와의 일치 여부를 확인할 수 있다.
