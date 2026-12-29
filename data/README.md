# 언어 모델 데이터

2026년 12월 28일에 수집한 Artificial Analysis의 [모델 디렉터리](https://artificialanalysis.ai/models/releases)와 공개 모델별 페이지를 기준으로 한다. 출시일은 모델 페이지의 `releaseDate`다. 첫 평가일이나 순위표에 처음 나타난 날은 별개다.

| 파일 | 한 행의 단위 | 전체 | 현재 |
| --- | --- | ---: | ---: |
| [releases.csv](releases.csv) | 모델 출시 1건 | 570 | 218 |
| [catalog.json](catalog.json) | 추론 설정을 포함한 모델 1건 | 828 | 315 |
| [companies.json](companies.json) | 모델 개발사·기관 1곳 | 63 | 59 |
| [providers.json](providers.json) | 추론 서비스 제공사 1곳 | 63 | 60 |

현재는 원본의 `deprecated` 값이 거짓인 모델을 가리킨다. 현재 모델이 하나 이상 있는 조직만 현재 열에 포함했다. 개발사와 추론 서비스 제공사는 역할이 달라 같은 회사가 양쪽에 나타날 수 있다.

## 최근 1년

[year.csv](year.csv)는 2025년 12월 28일부터 2026년 12월 28일까지 50개 개발사·기관이 출시한 모델 255개를 출시일순으로 정리한 표다. 같은 날 나온 모델은 `releaseSlug` 순으로 정렬했다. 같은 이름이라도 출시판이 다르면 따로 기록했다. 전체 목록인 [catalog.json](catalog.json)에는 이 기간의 추론 설정별 기록 447개와 그 이전 모델이 들어 있다.

| year.csv의 순위 | 기록이 있는 모델 | 공란 |
| --- | ---: | ---: |
| `firstObservedRank` 보관 자료에서 처음 확인한 비교 순위 | 180 | 75 |
| `currentIntelligenceRank` 기준일의 Intelligence Index 출시판 순위 | 44 | 211 |
| `progressRankAtRelease` 출시 시점으로 재구성한 Progress Index 순위 | 242 | 13 |

세 열은 서로 다른 질문에 답한다. 첫 관측 기록이 없는 75개 중 8개에는 현행 Intelligence Index 순위가 있다. Progress Index가 없는 13개 중 Ling 3.3 Flash에는 현행 Intelligence Index 점수만 있고, 12개에는 두 지수 모두 없다. 자료가 부족한 열은 다른 순위로 채우지 않았다.

### 첫 관측 기록

`releaseDate`는 출시일이고 `firstObservedDate`는 보관 자료에서 해당 출시판의 점수와 비교군을 처음 함께 확인한 날이다. 50개는 출시 당일, 130개는 이후에 확인했다. 이 날짜가 실제 첫 평가일이라고 단정할 수 없다. `firstObservedScore`는 해당 자료에 기록된 Intelligence Index 점수다. `indexVersion`에는 출처에서 확인된 버전만 기재했다. 지수 버전이 달라지면 같은 모델의 점수도 달라질 수 있다.

`firstObservedRank`는 같은 자료에서 점수가 확인된 출시판 사이의 순위다. `comparisonCount`에는 해당 모델 자신과 기간 전에 출시된 비교 모델도 포함한다. 날짜마다 비교군이 달라지므로 두 날짜의 순위 차이만으로 전체 시장에서의 변동을 판단하기 어렵다.

- `dataset=archive`인 104개는 [기사별 기록](archive.json)의 발행일과 순서를 사용했다. 표시 점수가 같은 경우에도 기사 차트의 순서를 유지했다. 2026년 11월 9일과 12월 18일은 [복수 자료를 합친 비교군](archive.md)이다. `source`는 해당 모델의 출처이고 `otherComparisonSources`는 비교군을 구성하는 데 쓴 다른 출처다.
- `dataset=legacy`인 76개는 [이전 홈페이지 및 리더보드 보관본](legacy.json)의 관측일과 점수를 사용했다. 같은 보관본에서 점수가 더 높은 출시판 수에 1을 더했고, 점수가 같으면 공동 순위다. 점수가 비어 있는 행과 비교 상대가 없는 단독 기록은 제외했다.
- 두 자료에 처음 등장한 날짜가 같으면 기사 차트를 우선했다. MiniMax-M2.5가 2026년 2월 13일에 이 경우에 해당한다. `source`는 그날의 기록, `modelUrl`은 해당 모델 페이지로 연결된다.

`currentIntelligenceRank`는 아래 `releaseRank`와 같은 값이다. `progressPoolAtRelease`는 해당 출시일의 전체 비교 가능 모델 수이므로 그 모델 자체의 Progress Index가 없어도 표시된다.

## 전체 목록의 필드

- `releaseSlug`는 출시 단위로 공통이다. [Claude Opus 5.6](https://artificialanalysis.ai/models/claude-opus-5-6)처럼 `https://artificialanalysis.ai/models/` 뒤에 붙이면 해당 출처를 볼 수 있다. CSV 마지막 열에도 링크가 있다.
- `id`와 `slug`는 설정별 식별자다. `effort`와 `effortLevel`은 추론 설정과 해당 설정의 정렬 기준이다. `defaultEffort`가 가리키는 설정을 실제로 평가하지 않은 모델도 있다.
- `companySlug`와 `hosts`는 각각 개발사와 추론 서비스 제공사의 `slug`로 연결된다. `logo` 경로의 기준은 원본 사이트다.
- `score`는 [Intelligence Index](https://artificialanalysis.ai/methodology/intelligence-benchmarking) v5.1.1 원점수다. `time`은 해당 지수의 과제당 추론 시간으로, 초를 분으로 환산했다. `cost`는 과제당 가중 평균 비용(USD)이다. CSV의 시간과 비용은 최고 지수 점수를 낸 설정 기준이다.
- `price1mInputTokens`와 `price1mOutputTokens`는 입출력 토큰 100만 개당 USD, `outputSpeed`는 초당 출력 토큰 수다.
- 원본에 수치가 없으면 JSON은 `null`, CSV는 빈칸으로 남겼다. 가상 미래 모델은 이 목록에 포함하지 않았다.

## 전체 카탈로그의 순위 해석

아래 순위는 원본 수치의 반올림 전 값으로 직접 계산했다. 같은 값은 공동 순위다. 점수는 높을수록, 시간과 비용은 낮을수록 앞선다.

| 필드 | 비교 대상 |
| --- | --- |
| `rank` | [현재 목록](https://artificialanalysis.ai/leaderboards/models)에 속하며 지수 점수가 있는 설정 100개 |
| `timeRank` | 현재 모델 중 과제당 추론 시간이 공개된 설정 97개 |
| `costRank` | 현재 모델 중 과제당 비용이 공개된 설정 98개 |
| `rankAll` | 지원 종료 모델까지 포함해 지수 점수가 있는 설정 112개 |
| `releaseRank` | 출시별 최고 지수 점수를 기준으로 한 현재 모델 44개의 순위 |
| `progressRankAtRelease` | 출시일 당일까지 공개된 모델 가운데 각 모델의 최고 Progress Index로 재구성한 순위 |
| `progressPoolAtRelease` | 위 재구성에 쓴 모델 수 |

`releaseRank`와 `progressRankAtRelease`는 동일한 모델의 모든 설정에 공통으로 부여한다. 지수가 없는 모델에는 해당 순위를 부여하지 않는다. [홈 화면](https://artificialanalysis.ai/)은 업체별 대표 모델을 선별하므로 전체 순위와 표시 순서가 다를 수 있다.

`progressRankAtRelease`는 **현재 수치로 재구성한 추정 순위**다. [Progress Index v1](https://artificialanalysis.ai/trends)은 시기별로 다른 평가 문제의 난도를 보정해 역량을 추정한다. 출시 당시의 공식 Intelligence Index 순위와는 차이가 있다. 같은 날 출시된 모델은 함께 비교했으며, 현재 지원 종료된 모델도 당시 출시된 적이 있으면 비교에 포함했다. 출시 이후 추가된 추론 설정과 사후 재평가도 반영될 수 있다.

당시 발표된 평가 자료는 별도의 [archive.json](archive.json)에서 확인할 수 있다. 그 파일의 `slug`가 이 목록의 `releaseSlug`와 대응한다.

## 다시 수집하기

현재 저장된 `catalog.json`, `archive.json`, `legacy.json`을 사용해 연간 표만 다시 만들려면 프로젝트 루트에서 `python3 scripts/year.py`를 실행한다. 네트워크 연결 없이 동작한다.

프로젝트 루트에서 Python 3과 curl을 사용한다.

```sh
python3 scripts/collect_catalog.py
```

첫 실행은 모델 디렉터리와 모델별 공개 페이지를 순차로 읽고 필요한 필드만 `output/catalog/`에 캐시한다. 이후 실행은 저장된 캐시를 재사용한다. 중간에 끊기면 같은 명령으로 이어받을 수 있다. `--refresh`는 원본을 다시 받아 네 파일을 새 시점으로 교체한다. 현재 작품의 기준일과 출처를 보존하려면 새 데이터는 별도 사본에서 갱신한다.
