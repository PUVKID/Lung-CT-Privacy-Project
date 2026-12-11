<!-- ky-reader:start -->
<p align="center"><a href="../../README.md"><img src="../../assets/ky/mark.svg" alt="Home" width="24"/></a> &nbsp; <a href="README.md">한국어</a> &nbsp; · &nbsp; <a href="../../en/README.md">English overview</a> &nbsp; · &nbsp; <a href="https://puvkid.github.io/PUVKID/?lang=ko#project=Lung-CT-Privacy-Project&amp;view=doc&amp;file=%EC%9B%90%EB%B3%B8+%EC%8B%A4%ED%97%98%2FLung+Cancer%2FREADME.md"><strong>웹에서 보기 ↗</strong></a></p>
<p align="center"><a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A81.md"><img src="../../assets/ky/l1.svg" alt="Level 1 · Beginner" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A82.md"><img src="../../assets/ky/l2.svg" alt="Level 2 · Explorer" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A83.md"><img src="../../assets/ky/l3.svg" alt="Level 3 · Practitioner" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A84.md"><img src="../../assets/ky/l4.svg" alt="Level 4 · Advanced" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A85.md"><img src="../../assets/ky/l5.svg" alt="Level 5 · Expert" width="16%"/></a></p>
<p align="center"><img src="../../assets/ky/rule.svg" alt="" width="560"/></p>
<!-- ky-reader:end -->

<a id="-원본-실험lung-cancer"></a>

# 원본 실험/Lung Cancer

<!-- reading-levels17:start -->
<details>
<summary><strong>읽기 수준 선택</strong></summary>

| 레벨 | 읽는 목적 |
| :---: | :--- |
| **[LEVEL 1 - Beginner](../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A81.md)** | 목적과 입력·출력을 쉬운 말로 이해하기 |
| **[LEVEL 2 - Explorer](../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A82.md)** | 주요 기능과 전체 처리 흐름 살펴보기 |
| **[LEVEL 3 - Practitioner](../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A83.md)** | 설정·실행 순서와 결과 확인하기 |
| **[LEVEL 4 - Advanced](../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A84.md)** | 구현 선택과 조건·한계 비교하기 |
| **[LEVEL 5 - Expert](../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A85.md)** | 세부 근거와 재현 조건 검토하기 |

</details>
<!-- reading-levels17:end -->

**Streamlit 화면은 업로드 영상을 224×224로 전 처리해 Model.h5의 조직 영상 5 라벨 예측을 표시합니다.** 함께 있는 학습 노트북은 MobileNetV2의 3 클래스 구성이어서 그대로 같은 모델로 간주하면 안 됩니다.

| 주요 구성 | 내용 |
| :---: | :--- |
| <a id="layout18-table-1-row-1"></a> 전처리 | preprocess_image가 영상을 224×224로 맞추고 255로 나누어 배치 차원을 추가합니다. |
| <a id="layout18-table-1-row-2"></a> 5 라벨 화면 | 대장선암·대장 정상·폐선암·폐 정상·폐 편평상피암의 예측 확률을 표시합니다. |
| <a id="layout18-table-1-row-3"></a> 그래프 | 예측 확률을 텍스트와 원형 그래프로 보여 줍니다. |
| <a id="layout18-table-1-row-4"></a> 학습 사본 | Train.ipynb의 MobileNetV2 3 클래스·224·batch16·10epoch와 화면의 5 라벨을 구분합니다. |


<a id="-이용-순서"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 이용 순서

1. main.py의 모델 경로와 라벨 순서를 확인합니다.
2. 모델 출력 차원이 화면의 5 라벨과 같은지 확인합니다.
3. 환경과 일치하는 모델을 준비하고 해당 폴더에서 Streamlit 앱을 엽니다.
4. 업로드 영상의 전처리와 확률 표시를 읽으며 학습 노트북의 모델과 혼합하지 않습니다.

| 차수·단계 | 주요 내용 | 자료 | 직전 비교 |
| :---: | :--- | :---: | :---: |
| **[원본 실험 · 기본](../../docs/revisions/experiment-13.md)** | <a id="layout18-table-2-row-1-field-1"></a>Streamlit 화면은 업로드 영상을 224×224로 전 처리해 Model.h5의 조직 영상 5 라벨 예측을 표시합니다.<br>함께 있는 학습 노트북은 MobileNetV2의 3 클래스 구성이어서 그대로 같은 모델로 간주하면 안 됩니다. | [폴더](.) | [전체 비교](../../docs/revision-diffs/experiment-13.diff) |


[프로젝트](../../README.md) · [전체 차수](../../docs/REVISION_INDEX.md)
