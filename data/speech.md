# Speech

[Artificial Analysis의 Speech 탭](https://artificialanalysis.ai/?category=speech)에서 2026년 12월 28일에 확인한 그래프 세 개를 기준으로 삼았다. 첫 화면은 원본의 모델 선택과 순서를 따른다. 음성 인식은 10개, 음성 합성은 10개, 음성 대화는 9개다. 각 분야의 전체 순위표에는 더 많은 모델이 있다.

## 과거 재구성

- [Speech to Text](https://artificialanalysis.ai/speech-to-text/non-streaming)는 AA-WER v2.2의 단어 오류율이 낮은 순서다. JSON의 `1.5909`는 1.5909%다. 모델별 점수는 12월 측정값을 출시일에 맞춰 배치했다. 구버전 Scribe v2는 v3가 등장하면 화면에서 뺀다.
- [Text to Speech](https://artificialanalysis.ai/text-to-speech/models/controlled-voice)는 음색을 통제한 사용자 선호 Elo다. 12월 측정값을 출시일 기준으로 재배열했다. `ci`는 95% 신뢰구간 폭의 절반이다. 가장 이른 화면에는 기준일 이전에 출시되고 점수가 있는 모델 8개를 표시한다.
- [Speech to Speech](https://artificialanalysis.ai/speech-to-speech)는 평가 방식이 바뀌어 시기에 따라 그래프 설명도 달라진다. 초반에는 [3월 25일](https://web.archive.org/web/20260325002137id_/https://artificialanalysis.ai/speech-to-speech)과 [4월 18일](https://web.archive.org/web/20260418090728id_/https://artificialanalysis.ai/speech-to-speech) 자료의 Big Bench Audio 정답률을 사용했다. [7월 3일](https://web.archive.org/web/20260703090253id_/https://artificialanalysis.ai/speech-to-speech)부터 세 항목 종합 지수로 바뀌고, [8월 31일](https://web.archive.org/web/20260831030846id_/https://artificialanalysis.ai/speech-to-speech)부터 네 항목을 쓴다. [10월 31일](https://web.archive.org/web/20261031014021id_/https://artificialanalysis.ai/speech-to-speech)에는 같은 지수를 점수로 표시한다. 연말 신모델은 12월에 측정한 값을 등장 시점에 배치했다. 지수 개편 전후의 숫자를 직접 비교하면 안 된다.

세 분야의 과거 화면은 당시 전체 순위표를 날짜별로 보관한 기록과 차이가 있다. `date`는 공개된 출시일을 우선 사용한다. 출시일이 없는 항목은 첫 관측일이나 화면에 편입한 날을 썼다. 예를 들어 Fun-Realtime-ASR-preview는 [6월 3일 자료](https://web.archive.org/web/20260603050745id_/https://artificialanalysis.ai/speech-to-text/non-streaming), Zoom은 공개 속도 측정 이력의 첫 날짜를 사용했다. 대화 모델의 초기 10개는 작품의 시작일인 2025년 12월 28일로 표시했다.

추가 날짜 근거는 [Salesforce](https://huggingface.co/blog/salesforce-sovereign-intelligence/sov-transcribe-1), [Grok Voice](https://grok.com/news/grok-voice-3), [Phonic](https://phonic.ai/blog/phonic-1-1), [Fish Audio](https://x.com/FishAudio/status/2132520998893129946), [Google과 Meta의 12월 출시 기록](https://aienews.org/ai-model-releases/), [OpenAI](https://openai.com/index/introducing-gpt-live-1-2/)다.

## 가상 미래

2026년 12월 28일 이후의 48개 화면은 작품을 위한 허구다. 그래프마다 한 번에 한 모델이 진입한다. 오류율은 0에, 대화 지수는 100에 접근하며 소수점 아래의 차이가 커 보이도록 표시 자릿수가 늘어난다. 가상 모델에 실제 투표나 신뢰구간을 부여하지 않았다.

[원자료](../scripts/speech-source.json)를 수정한 후 프로젝트 루트에서 `python3 scripts/speech.py`와 `python3 scripts/media.py`를 순서대로 실행하면 재생용 데이터가 갱신된다. 별도 로고는 `assets/speech/`에 있으며 [Artificial Analysis](https://artificialanalysis.ai/)의 `/img/logos/` 경로에서 같은 파일명으로 받았다.
