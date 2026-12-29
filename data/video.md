# Video 탭

[video.json](video.json)에 과거 44개 시점, 2026년 12월 28일 기준 화면 1개, 가상 미래 54개 시점이 들어 있다. 날짜는 2025년 12월 28일부터 2027년 12월 28일까지다.

## 기준일 화면

[Artificial Analysis 홈페이지](https://artificialanalysis.ai/)의 Video 탭에서 [Text to Video](https://artificialanalysis.ai/video/leaderboard/text-to-video), [Image to Video](https://artificialanalysis.ai/video/leaderboard/image-to-video), [Video Editing](https://artificialanalysis.ai/video/leaderboard/video-editing)의 모델명과 정수 Elo를 각각 10개씩 대조했다. 세 차트 모두 블라인드 선호 투표를 반영한 점수다. 모델별 출시일과 오차 막대의 반폭인 `ci`는 각 공개 순위표에서 가져왔다. 출처의 소수점 아래 값으로 정렬한 순서를 유지하므로 정수 점수가 같아도 표시 순서가 다를 수 있다.

## 지난 1년의 재구성

[video_sources.json](../scripts/video_sources.json)의 `archive` 배열은 위 세 순위표 순서로 구성된다. 각 비교군 안의 날짜별 `source`가 원문이고 `models`에 모델 ID, 출시일, Elo, 확인 가능한 가격과 신뢰구간을 수록했다. 세 차트에서 각각 15개, 12개, 5개의 비교 자료를 사용했다. 여기에는 기준일의 순위표도 포함된다.

- 시작일의 영상 생성 두 차트에는 [2025년 12월 27일 홈페이지 보관본](https://web.archive.org/web/20251227181749id_/https://artificialanalysis.ai/)을 사용했다. 당시 홈페이지에 출시일이 없는 경우 다른 보관본에서 같은 모델 ID의 출시일을 대조했다.
- 이후 자료는 Internet Archive의 공개 순위표와 [2026년 4월 공개 데이터 보관본](https://github.com/oolong-tea-2026/artificial-analysis-leaderboards/tree/main/data)을 사용했다. 보관 자료에 포함된 현재 모델 중 출시일을 확인할 수 있는 항목을 사용했다.
- 중간 날짜에는 차트별로 해당 날짜 또는 그 다음에 확보한 순위표에서 **해당 날짜까지 출시된 모델만 남기고** 상위 10개를 뽑았다. 서로 다른 순위표의 Elo를 한 비교군에 섞지 않았다. 자료별 참가 모델, 평가 방식, 음성 포함 여부가 달라지고 출시 후 투표도 반영될 수 있다. 따라서 이 구간의 순위는 당시 매일 실시간으로 관측한 값과 다를 수 있다. 확인한 시점과 작품 날짜가 일치할 때만 확인 가능한 오차 막대를 넣었다.
- 세 번째 차트는 [2026년 7월 4일 편집 순위표](https://web.archive.org/web/20260704034129id_/https://artificialanalysis.ai/video/leaderboard/video-editing) 이전까지 영상 생성 가격을 표시한다. Text to Video의 Elo 상위권에서 가격이 공개된 모델 10개를 분당 API 비용이 낮은 순서로 나열했다. 시작일 가격은 [2025년 12월 3일 보관본](https://web.archive.org/web/20251203003030id_/https://artificialanalysis.ai/video/leaderboard/text-to-video)을 사용했다. 편집 모델이 10개 미만인 구간은 확인된 수만큼 표시한다.
- 두 입력 보드에서 같은 모델을 식별할 수 있도록 원본 ID에 `video-`를 붙였다. 같은 회사의 과거 명칭이나 부서 표기는 공통 로고로 통일했다. 새로 필요한 로고 17개는 [assets/video](../assets/video)에 보존했다.

## 가상 미래와 재생성

기준일 이후 모델명, 출시일, 순위, 점수는 모두 작품을 위해 만든 허구다. [video.py](../scripts/video.py)의 `FAMILIES`에 가상 모델명과 세대 순서를 두었다. 54개 모델을 순차 삽입하고 차트마다 서로 다른 순위를 부여했다. 난수 시드를 고정해 같은 스크롤 위치는 같은 순서로 돌아온다. 프로젝트 루트에서 `python3 scripts/video.py`를 실행하면 저장된 비교 자료로 `data/video.json`을 다시 만든다.
