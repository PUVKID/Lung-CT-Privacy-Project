<!-- ky-reader:start -->
<p align="center"><a href="../../../README.md"><img src="../../../assets/ky/mark.svg" alt="Home" width="24"/></a> &nbsp; <a href="README.md">한국어</a> &nbsp; · &nbsp; <a href="../../../en/README.md">English overview</a> &nbsp; · &nbsp; <a href="https://puvkid.github.io/PUVKID/?lang=ko#project=Lung-CT-Privacy-Project&amp;view=doc&amp;file=%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98%2F4%EC%B0%A8%2F%EC%BD%94%EB%93%9C%2FREADME.md"><strong>웹에서 보기 ↗</strong></a></p>
<p align="center"><a href="../../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A81.md"><img src="../../../assets/ky/l1.svg" alt="Level 1 · Beginner" width="16%"/></a> <a href="../../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A82.md"><img src="../../../assets/ky/l2.svg" alt="Level 2 · Explorer" width="16%"/></a> <a href="../../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A83.md"><img src="../../../assets/ky/l3.svg" alt="Level 3 · Practitioner" width="16%"/></a> <a href="../../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A84.md"><img src="../../../assets/ky/l4.svg" alt="Level 4 · Advanced" width="16%"/></a> <a href="../../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A85.md"><img src="../../../assets/ky/l5.svg" alt="Level 5 · Expert" width="16%"/></a></p>
<p align="center"><img src="../../../assets/ky/rule.svg" alt="" width="560"/></p>
<!-- ky-reader:end -->

<a id="-자료차수4차코드"></a>

# 자료 차수/4차/코드

<!-- reading-levels17:start -->
<details>
<summary><strong>읽기 수준 선택</strong></summary>

| 레벨 | 읽는 목적 |
| :---: | :--- |
| **[LEVEL 1 - Beginner](../../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A81.md)** | 목적과 입력·출력을 쉬운 말로 이해하기 |
| **[LEVEL 2 - Explorer](../../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A82.md)** | 주요 기능과 전체 처리 흐름 살펴보기 |
| **[LEVEL 3 - Practitioner](../../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A83.md)** | 설정·실행 순서와 결과 확인하기 |
| **[LEVEL 4 - Advanced](../../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A84.md)** | 구현 선택과 조건·한계 비교하기 |
| **[LEVEL 5 - Expert](../../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A85.md)** | 세부 근거와 재현 조건 검토하기 |

</details>
<!-- reading-levels17:end -->

ResNet50 후속 원고와 입력 변환·유사도·도표 코드를 연결해 읽는 자료 차수입니다. 실제 코드 폴더는 자료 차수/4차/코드에 있습니다.

| 주요 구성 | 내용 |
| :---: | :--- |
| <a id="layout18-table-1-row-1"></a> 학습 코드 | Blur·Block·조합 노트북이 조건별 입력과 ResNet50 평가를 구성합니다. |
| <a id="layout18-table-1-row-2"></a> 지표 계산 | privacy_score_ssim_psnr_updated가 MS-SSIM과 점 수식을 계산합니다. |
| <a id="layout18-table-1-row-3"></a> 그림 코드 | heatmaps_windows·paper_figures_resnet50·plot_privacy_metrics_split 등이 표와 그림을 구성합니다. |
| <a id="layout18-table-1-row-4"></a> 원고 연결 | 연구 2 최종 PDF/HWP와 코드의 조건·그림을 대조합니다. |


<a id="-이용-순서"></a>

<img src="../../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 이용 순서

1.

논문에서 확인할 그림·지표를 정한 뒤 대응 코드 파일을 엽니다.
2. 학습 결과를 입력받는 그림 코드와 원영상을 읽는 지표 코드를 구분합니다.
3. 입력 경로·CSV/JSON 열·조건 순서를 확인합니다.
4. 빈 pareto_scatter.ipynb는 실행 코드로 사용하지 않고 다른 도표 코드의 실제 내용을 확인합니다.

| 차수·단계 | 주요 내용 | 자료 | 직전 비교 |
| :---: | :--- | :---: | :---: |
| **[폴더 4차](../../../docs/revisions/folder-4.md)** | <a id="layout18-table-2-row-1-field-1"></a>ResNet50 후속 원고와 입력 변환·유사도·도 표 코드를 연결해 읽는 자료 차수입니다.<br>실제 코드 폴더는 자료 차수/4차/코드에 있습니다. | [폴더](.) | [전체 비교](../../../docs/revision-diffs/folder-4-%EC%97%B4%EB%9E%8C.md) |


[프로젝트](../../../README.md) · [전체 차수](../../../docs/REVISION_INDEX.md)
