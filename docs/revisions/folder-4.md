<!-- ky-reader:start -->
<p align="center"><a href="../../README.md"><img src="../../assets/ky/mark.svg" alt="Home" width="24"/></a> &nbsp; <a href="folder-4.md">한국어</a> &nbsp; · &nbsp; <a href="../../en/README.md">English overview</a> &nbsp; · &nbsp; <a href="https://puvkid.github.io/PUVKID/?lang=ko#project=Lung-CT-Privacy-Project&amp;view=doc&amp;file=docs%2Frevisions%2Ffolder-4.md"><strong>웹에서 보기 ↗</strong></a></p>
<p align="center"><a href="#reading-level-1"><img src="../../assets/ky/l1.svg" alt="Level 1 · Beginner" width="16%"/></a> <a href="#reading-level-2"><img src="../../assets/ky/l2.svg" alt="Level 2 · Explorer" width="16%"/></a> <a href="#reading-level-3"><img src="../../assets/ky/l3.svg" alt="Level 3 · Practitioner" width="16%"/></a> <a href="#reading-level-4"><img src="../../assets/ky/l4.svg" alt="Level 4 · Advanced" width="16%"/></a> <a href="#reading-level-5"><img src="../../assets/ky/l5.svg" alt="Level 5 · Expert" width="16%"/></a></p>
<p align="center"><img src="../../assets/ky/rule.svg" alt="" width="560"/></p>
<!-- ky-reader:end -->

<a id="-자료-4차--후속-원고와-지표도표-코드"></a>

# 자료 4차·후속 원고와 지표·도표 코드

<!-- reading-levels17:start -->
읽기 수준 · [LEVEL 1](#user-content-reading-level-1) · [LEVEL 2](#user-content-reading-level-2) · [LEVEL 3](#user-content-reading-level-3) · [LEVEL 4](#user-content-reading-level-4) · [LEVEL 5](#user-content-reading-level-5)

<details open>
<summary><strong>LEVEL 1 · Beginner — 목적과 동작부터</strong></summary>

<a id="reading-level-1"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 1 - Beginner

<a id="semantic-lung-study2-level-1"></a>

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| **목적** | ResNet50 후속 원고와 입력 변환·유사도·도 표 코드를 연결해 읽는 자료 차수입니다.<br>실제 코드 폴더는 자료 차수/4차/코드에 있습니다. |
| **변경** | 자료 3차의 소규모 점검에서 후속 원고·전체 지표·도표 코드를 연결한 자료 4차입니다. |
| **조건** | **코드 위치**: 자료 차수/4차/코드<br>**원고**: 연구 2 최종 19쪽<br>**입력**: 의료 원영상·가중치는 별도 준비<br>**빈 파일**: pareto_scatter.ipynb는 0바이트 |
| **동작** | 1.<br>논문에서 확인할 그림·지표를 정한 뒤 대응 코드 파일을 엽니다. |
| **결과** | 원고의 보고값과 코드의 설정·저장 결과를 대조하는 자료입니다.<br>도표 파일명만으로 새로운 실험 결과를 추정하지 않습니다. |

### LEVEL 1 · 후속 원고의 분모·조건·점수

**자료 4차·후속 원고와 지표·도표 코드**의 범위에서 설명합니다. 먼저 이 자료가 무엇을 바꾸고 무엇을 보여 주는지 살펴봅니다. 아래 조건은 이 문서에 연결된 파일의 내용이며 다른 차수의 결과를 함께 센 값이 아닙니다.

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| <a id="layout18-table-1-row-1"></a> **목적** | 연구 2의 최종 전체 원고는 로컬에 보존하며 공개 안내에서는 작성·게재 상태로 연결합니다. 학습·지표 계산·그림 작성의 코드 역할을 구분해 살펴봅니다. |
| <a id="layout18-table-1-row-2"></a> **구현** | **학습 코드**: Blur·Block·조합 노트북이 조건별 입력과 ResNet50 평가를 구성합니다.<br>**지표 계산**: privacy_score_ssim_psnr_updated가 MS-SSIM과 점 수식을 계산합니다.<br>**그림 코드**: heatmaps_windows·paper_figures_resnet50·plot_privacy_metrics_split 등이 표와 그림을 구성합니다.<br>**원고 연결**: 연구 2 최종 PDF/HWP와 코드의 조건·그림을 대조합니다. |
| <a id="layout18-table-1-row-3"></a> **조건** | **코드 위치**: 자료 차수/4차/코드<br>**원고**: 연구 2 최종 19쪽<br>**입력**: 의료 원영상·가중치는 별도 준비<br>**빈 파일**: pareto_scatter.ipynb는 0바이트 |
| <a id="layout18-table-1-row-4"></a> **관측과 해석** | 원고의 보고값과 코드의 설정·저장 결과를 대조하는 자료입니다. 도표 파일명만으로 새로운 실험 결과를 추정하지 않습니다.<br>0바이트 pareto_scatter.ipynb는 내용 없는 원본 파일입니다. 실제 산점도·지표 계산 기능은 내용이 있는 대응 노트북을 확인해야 합니다. |
| <a id="layout18-table-1-row-5"></a> **한계** | **빈 노트북**: 0바이트 파일에는 실행 가능한 분석 내용이 없습니다.<br>**자료 범위**: 개인 실행기록과 의료 원영상은 포함하지 않습니다.<br>**번호 구분**: 자료 4차는 코드·자료 보관 구분이며 네 번째 연구 논문을 뜻하지 않습니다. |
| <a id="layout18-table-1-row-6"></a> **자료 연결** | [이 차수 전체 상세](#purpose) · [실행 순서](#usage) · [결과와 해석](#results) · [프로젝트 공통 안내](../../README.md)<br>다른 자료 차수의 구현·관측은 [자료 1차](folder-1.md#user-content-reading-level-1) · [자료 2차](folder-2.md#user-content-reading-level-1) · [자료 3차](folder-3.md#user-content-reading-level-1)에서 별도로 확인합니다. |


<a id="semantic-lung-tools-level-1"></a>

### LEVEL 1 · 자료 차수의 수정 도구와 소규모 계산

<a id="layout18-table-2-row-1"></a><a id="layout18-table-2-row-2"></a><a id="layout18-table-2-row-3"></a><a id="layout18-table-2-row-4"></a>

이 차수의 목적·구현·조건·관측과 한계는 [위의 같은 차수 표](#layout18-table-1-row-1)에서 함께 비교합니다. 다른 변환 방식과 자료 차수의 설명은 [프로젝트 공통 안내](../../README.md)에서 해당 문서로 이동합니다.


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A81.md)


</details>

<details>
<summary><strong>LEVEL 2 · Explorer — 구성과 연결 원리</strong></summary>

<a id="reading-level-2"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 2 - Explorer

<a id="semantic-lung-study2-level-2"></a>

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| **목적** | ResNet50 후속 원고와 입력 변환·유사도·도 표 코드를 연결해 읽는 자료 차수입니다.<br>실제 코드 폴더는 자료 차수/4차/코드에 있습니다. |
| **변경** | 자료 3차의 소규모 점검에서 후속 원고·전체 지표·도표 코드를 연결한 자료 4차입니다. |
| **조건** | **코드 위치**: 자료 차수/4차/코드<br>**원고**: 연구 2 최종 19쪽<br>**입력**: 의료 원영상·가중치는 별도 준비<br>**빈 파일**: pareto_scatter.ipynb는 0바이트 |
| **동작** | 1.<br>논문에서 확인할 그림·지표를 정한 뒤 대응 코드 파일을 엽니다. |
| **결과** | 원고의 보고값과 코드의 설정·저장 결과를 대조하는 자료입니다.<br>도표 파일명만으로 새로운 실험 결과를 추정하지 않습니다. |

### LEVEL 2 · 후속 원고의 분모·조건·점수

**자료 4차·후속 원고와 지표·도표 코드**의 범위에서 설명합니다. 입력 → 처리 → 출력의 순서로 읽습니다. 설정을 준비한 것과 실제 실행에서 얻은 결과를 구분하고, 관측값은 같은 입력·설정의 기록과 연결합니다.

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| <a id="layout18-table-7-row-1"></a> **목적** | 연구 2의 최종 전체 원고는 로컬에 보존하며 공개 안내에서는 작성·게재 상태로 연결합니다. 학습·지표 계산·그림 작성의 코드 역할을 구분해 살펴봅니다. |
| <a id="layout18-table-7-row-2"></a> **구현** | **학습 코드**: Blur·Block·조합 노트북이 조건별 입력과 ResNet50 평가를 구성합니다.<br>**지표 계산**: privacy_score_ssim_psnr_updated가 MS-SSIM과 점 수식을 계산합니다.<br>**그림 코드**: heatmaps_windows·paper_figures_resnet50·plot_privacy_metrics_split 등이 표와 그림을 구성합니다.<br>**원고 연결**: 연구 2 최종 PDF/HWP와 코드의 조건·그림을 대조합니다. |
| <a id="layout18-table-7-row-3"></a> **조건** | **코드 위치**: 자료 차수/4차/코드<br>**원고**: 연구 2 최종 19쪽<br>**입력**: 의료 원영상·가중치는 별도 준비<br>**빈 파일**: pareto_scatter.ipynb는 0바이트 |
| <a id="layout18-table-7-row-4"></a> **관측과 해석** | 원고의 보고값과 코드의 설정·저장 결과를 대조하는 자료입니다. 도표 파일명만으로 새로운 실험 결과를 추정하지 않습니다.<br>0바이트 pareto_scatter.ipynb는 내용 없는 원본 파일입니다. 실제 산점도·지표 계산 기능은 내용이 있는 대응 노트북을 확인해야 합니다. |
| <a id="layout18-table-7-row-5"></a> **한계** | **빈 노트북**: 0바이트 파일에는 실행 가능한 분석 내용이 없습니다.<br>**자료 범위**: 개인 실행기록과 의료 원영상은 포함하지 않습니다.<br>**번호 구분**: 자료 4차는 코드·자료 보관 구분이며 네 번째 연구 논문을 뜻하지 않습니다. |
| <a id="layout18-table-7-row-6"></a> **자료 연결** | [이 차수 전체 상세](#purpose) · [실행 순서](#usage) · [결과와 해석](#results) · [프로젝트 공통 안내](../../README.md)<br>다른 자료 차수의 구현·관측은 [자료 1차](folder-1.md#user-content-reading-level-2) · [자료 2차](folder-2.md#user-content-reading-level-2) · [자료 3차](folder-3.md#user-content-reading-level-2)에서 별도로 확인합니다. |


<a id="semantic-lung-tools-level-2"></a>

### LEVEL 2 · 자료 차수의 수정 도구와 소규모 계산

<a id="layout18-table-8-row-1"></a><a id="layout18-table-8-row-2"></a><a id="layout18-table-8-row-3"></a><a id="layout18-table-8-row-4"></a>

이 차수의 목적·구현·조건·관측과 한계는 [위의 같은 차수 표](#layout18-table-7-row-1)에서 함께 비교합니다. 다른 변환 방식과 자료 차수의 설명은 [프로젝트 공통 안내](../../README.md)에서 해당 문서로 이동합니다.


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A82.md)


</details>

<details>
<summary><strong>LEVEL 3 · Practitioner — 준비·실행·결과 확인</strong></summary>

<a id="reading-level-3"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 3 - Practitioner

<a id="semantic-lung-study2-level-3"></a>

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| **목적** | ResNet50 후속 원고와 입력 변환·유사도·도 표 코드를 연결해 읽는 자료 차수입니다.<br>실제 코드 폴더는 자료 차수/4차/코드에 있습니다. |
| **변경** | 자료 3차의 소규모 점검에서 후속 원고·전체 지표·도표 코드를 연결한 자료 4차입니다. |
| **조건** | **코드 위치**: 자료 차수/4차/코드<br>**원고**: 연구 2 최종 19쪽<br>**입력**: 의료 원영상·가중치는 별도 준비<br>**빈 파일**: pareto_scatter.ipynb는 0바이트 |
| **동작** | 1.<br>논문에서 확인할 그림·지표를 정한 뒤 대응 코드 파일을 엽니다. |
| **결과** | 원고의 보고값과 코드의 설정·저장 결과를 대조하는 자료입니다.<br>도표 파일명만으로 새로운 실험 결과를 추정하지 않습니다. |

### LEVEL 3 · 후속 원고의 분모·조건·점수

**자료 4차·후속 원고와 지표·도표 코드**의 범위에서 설명합니다. 실행할 파일을 먼저 고르고 아래 전체 상세의 경로·설정·호출 순서를 확인합니다. 표의 구성과 조건을 해당 파일에 맞춰 읽으며 문서 정리 자체가 새 실행을 뜻하지는 않습니다.

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| <a id="layout18-table-13-row-1"></a> **목적** | 연구 2의 최종 전체 원고는 로컬에 보존하며 공개 안내에서는 작성·게재 상태로 연결합니다. 학습·지표 계산·그림 작성의 코드 역할을 구분해 살펴봅니다. |
| <a id="layout18-table-13-row-2"></a> **구현** | **학습 코드**: Blur·Block·조합 노트북이 조건별 입력과 ResNet50 평가를 구성합니다.<br>**지표 계산**: privacy_score_ssim_psnr_updated가 MS-SSIM과 점 수식을 계산합니다.<br>**그림 코드**: heatmaps_windows·paper_figures_resnet50·plot_privacy_metrics_split 등이 표와 그림을 구성합니다.<br>**원고 연결**: 연구 2 최종 PDF/HWP와 코드의 조건·그림을 대조합니다. |
| <a id="layout18-table-13-row-3"></a> **조건** | **코드 위치**: 자료 차수/4차/코드<br>**원고**: 연구 2 최종 19쪽<br>**입력**: 의료 원영상·가중치는 별도 준비<br>**빈 파일**: pareto_scatter.ipynb는 0바이트 |
| <a id="layout18-table-13-row-4"></a> **관측과 해석** | 원고의 보고값과 코드의 설정·저장 결과를 대조하는 자료입니다. 도표 파일명만으로 새로운 실험 결과를 추정하지 않습니다.<br>0바이트 pareto_scatter.ipynb는 내용 없는 원본 파일입니다. 실제 산점도·지표 계산 기능은 내용이 있는 대응 노트북을 확인해야 합니다. |
| <a id="layout18-table-13-row-5"></a> **한계** | **빈 노트북**: 0바이트 파일에는 실행 가능한 분석 내용이 없습니다.<br>**자료 범위**: 개인 실행기록과 의료 원영상은 포함하지 않습니다.<br>**번호 구분**: 자료 4차는 코드·자료 보관 구분이며 네 번째 연구 논문을 뜻하지 않습니다. |
| <a id="layout18-table-13-row-6"></a> **자료 연결** | [이 차수 전체 상세](#purpose) · [실행 순서](#usage) · [결과와 해석](#results) · [프로젝트 공통 안내](../../README.md)<br>다른 자료 차수의 구현·관측은 [자료 1차](folder-1.md#user-content-reading-level-3) · [자료 2차](folder-2.md#user-content-reading-level-3) · [자료 3차](folder-3.md#user-content-reading-level-3)에서 별도로 확인합니다. |


<a id="semantic-lung-tools-level-3"></a>

### LEVEL 3 · 자료 차수의 수정 도구와 소규모 계산

<a id="layout18-table-14-row-1"></a><a id="layout18-table-14-row-2"></a><a id="layout18-table-14-row-3"></a><a id="layout18-table-14-row-4"></a>

이 차수의 목적·구현·조건·관측과 한계는 [위의 같은 차수 표](#layout18-table-13-row-1)에서 함께 비교합니다. 다른 변환 방식과 자료 차수의 설명은 [프로젝트 공통 안내](../../README.md)에서 해당 문서로 이동합니다.


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A83.md)


</details>

<details>
<summary><strong>LEVEL 4 · Advanced — 구현·설계·실패 처리</strong></summary>

<a id="reading-level-4"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 4 - Advanced

<a id="semantic-lung-study2-level-4"></a>

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| **목적** | ResNet50 후속 원고와 입력 변환·유사도·도 표 코드를 연결해 읽는 자료 차수입니다.<br>실제 코드 폴더는 자료 차수/4차/코드에 있습니다. |
| **변경** | 자료 3차의 소규모 점검에서 후속 원고·전체 지표·도표 코드를 연결한 자료 4차입니다. |
| **조건** | **코드 위치**: 자료 차수/4차/코드<br>**원고**: 연구 2 최종 19쪽<br>**입력**: 의료 원영상·가중치는 별도 준비<br>**빈 파일**: pareto_scatter.ipynb는 0바이트 |
| **동작** | 1.<br>논문에서 확인할 그림·지표를 정한 뒤 대응 코드 파일을 엽니다. |
| **결과** | 원고의 보고값과 코드의 설정·저장 결과를 대조하는 자료입니다.<br>도표 파일명만으로 새로운 실험 결과를 추정하지 않습니다. |

### LEVEL 4 · 후속 원고의 분모·조건·점수

**자료 4차·후속 원고와 지표·도표 코드**의 범위에서 설명합니다. 입력 준비·변환 또는 셀 수정·계산·저장의 경계를 나누어 읽습니다. 각 설정과 출력의 대응은 이 차수 자료를 기준으로 확인하고 다른 차수의 구현은 관련 링크에서 별도로 살펴봅니다.

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| <a id="layout18-table-19-row-1"></a> **목적** | 연구 2의 최종 전체 원고는 로컬에 보존하며 공개 안내에서는 작성·게재 상태로 연결합니다. 학습·지표 계산·그림 작성의 코드 역할을 구분해 살펴봅니다. |
| <a id="layout18-table-19-row-2"></a> **구현** | **학습 코드**: Blur·Block·조합 노트북이 조건별 입력과 ResNet50 평가를 구성합니다.<br>**지표 계산**: privacy_score_ssim_psnr_updated가 MS-SSIM과 점 수식을 계산합니다.<br>**그림 코드**: heatmaps_windows·paper_figures_resnet50·plot_privacy_metrics_split 등이 표와 그림을 구성합니다.<br>**원고 연결**: 연구 2 최종 PDF/HWP와 코드의 조건·그림을 대조합니다. |
| <a id="layout18-table-19-row-3"></a> **조건** | **코드 위치**: 자료 차수/4차/코드<br>**원고**: 연구 2 최종 19쪽<br>**입력**: 의료 원영상·가중치는 별도 준비<br>**빈 파일**: pareto_scatter.ipynb는 0바이트 |
| <a id="layout18-table-19-row-4"></a> **관측과 해석** | 원고의 보고값과 코드의 설정·저장 결과를 대조하는 자료입니다. 도표 파일명만으로 새로운 실험 결과를 추정하지 않습니다.<br>0바이트 pareto_scatter.ipynb는 내용 없는 원본 파일입니다. 실제 산점도·지표 계산 기능은 내용이 있는 대응 노트북을 확인해야 합니다. |
| <a id="layout18-table-19-row-5"></a> **한계** | **빈 노트북**: 0바이트 파일에는 실행 가능한 분석 내용이 없습니다.<br>**자료 범위**: 개인 실행기록과 의료 원영상은 포함하지 않습니다.<br>**번호 구분**: 자료 4차는 코드·자료 보관 구분이며 네 번째 연구 논문을 뜻하지 않습니다. |
| <a id="layout18-table-19-row-6"></a> **자료 연결** | [이 차수 전체 상세](#purpose) · [실행 순서](#usage) · [결과와 해석](#results) · [프로젝트 공통 안내](../../README.md)<br>다른 자료 차수의 구현·관측은 [자료 1차](folder-1.md#user-content-reading-level-4) · [자료 2차](folder-2.md#user-content-reading-level-4) · [자료 3차](folder-3.md#user-content-reading-level-4)에서 별도로 확인합니다. |


<a id="semantic-lung-tools-level-4"></a>

### LEVEL 4 · 자료 차수의 수정 도구와 소규모 계산

<a id="layout18-table-20-row-1"></a><a id="layout18-table-20-row-2"></a><a id="layout18-table-20-row-3"></a><a id="layout18-table-20-row-4"></a>

이 차수의 목적·구현·조건·관측과 한계는 [위의 같은 차수 표](#layout18-table-19-row-1)에서 함께 비교합니다. 다른 변환 방식과 자료 차수의 설명은 [프로젝트 공통 안내](../../README.md)에서 해당 문서로 이동합니다.


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A84.md)


</details>

<details>
<summary><strong>LEVEL 5 · Expert — 근거·프로토콜·한계 검토</strong></summary>

<a id="reading-level-5"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 5 - Expert

<a id="semantic-lung-study2-level-5"></a>

### LEVEL 5 · 후속 원고의 분모·조건·점수

**자료 4차·후속 원고와 지표·도표 코드**의 범위에서 설명합니다. 코드에 정의된 동작·설정, 저장된 관측값, 재현에 필요한 입력을 구분합니다. 분모·변환 위치·모델 대응과 알려진 한계를 유지하며 다른 차수나 원고의 결과를 이 자료의 실측으로 합치지 않습니다.

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| <a id="layout18-table-25-row-1"></a> **목적** | 연구 2의 최종 전체 원고는 로컬에 보존하며 공개 안내에서는 작성·게재 상태로 연결합니다. 학습·지표 계산·그림 작성의 코드 역할을 구분해 살펴봅니다. |
| <a id="layout18-table-25-row-2"></a> **구현** | **학습 코드**: Blur·Block·조합 노트북이 조건별 입력과 ResNet50 평가를 구성합니다.<br>**지표 계산**: privacy_score_ssim_psnr_updated가 MS-SSIM과 점 수식을 계산합니다.<br>**그림 코드**: heatmaps_windows·paper_figures_resnet50·plot_privacy_metrics_split 등이 표와 그림을 구성합니다.<br>**원고 연결**: 연구 2 최종 PDF/HWP와 코드의 조건·그림을 대조합니다. |
| <a id="layout18-table-25-row-3"></a> **조건** | **코드 위치**: 자료 차수/4차/코드<br>**원고**: 연구 2 최종 19쪽<br>**입력**: 의료 원영상·가중치는 별도 준비<br>**빈 파일**: pareto_scatter.ipynb는 0바이트 |
| <a id="layout18-table-25-row-4"></a> **관측과 해석** | 원고의 보고값과 코드의 설정·저장 결과를 대조하는 자료입니다. 도표 파일명만으로 새로운 실험 결과를 추정하지 않습니다.<br>0바이트 pareto_scatter.ipynb는 내용 없는 원본 파일입니다. 실제 산점도·지표 계산 기능은 내용이 있는 대응 노트북을 확인해야 합니다. |
| <a id="layout18-table-25-row-5"></a> **한계** | **빈 노트북**: 0바이트 파일에는 실행 가능한 분석 내용이 없습니다.<br>**자료 범위**: 개인 실행기록과 의료 원영상은 포함하지 않습니다.<br>**번호 구분**: 자료 4차는 코드·자료 보관 구분이며 네 번째 연구 논문을 뜻하지 않습니다. |
| <a id="layout18-table-25-row-6"></a> **자료 연결** | [이 차수 전체 상세](#purpose) · [실행 순서](#usage) · [결과와 해석](#results) · [프로젝트 공통 안내](../../README.md)<br>다른 자료 차수의 구현·관측은 [자료 1차](folder-1.md) · [자료 2차](folder-2.md) · [자료 3차](folder-3.md)에서 별도로 확인합니다. |


<a id="semantic-lung-tools-level-5"></a>

### LEVEL 5 · 자료 차수의 수정 도구와 소규모 계산

<a id="layout18-table-26-row-1"></a><a id="layout18-table-26-row-2"></a><a id="layout18-table-26-row-3"></a><a id="layout18-table-26-row-4"></a>

이 차수의 목적·구현·조건·관측과 한계는 [위의 같은 차수 표](#layout18-table-25-row-1)에서 함께 비교합니다. 다른 변환 방식과 자료 차수의 설명은 [프로젝트 공통 안내](../../README.md)에서 해당 문서로 이동합니다.


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A85.md)

<!-- reading-levels17:end -->

ResNet50 후속 원고와 입력 변환·유사도·도표 코드를 연결해 읽는 자료 차수입니다. 실제 코드 폴더는 자료 차수/4차/코드에 있습니다.

분야: 연구 자료 구성 › ResNet50·MS-SSIM › 학습·지표·논문 도표

[목적](#purpose) · [기능](#features) · [입출력](#flow) · [구성](#files) · [준비](#setup) · [사용법](#usage) · [결과](#results) · [제약](#limits) · [변경](#changes)

<a name="purpose"></a>

<a id="-이-단계에서-하는-일"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 연구 목적

**연구 2의 최종 전체 원고는 로컬에 보존하며 공개 안내에서는 작성·게재 상태로 연결합니다.**

학습·지표 계산·그림 작성의 코드 역할을 구분해 살펴봅니다.

<a name="features"></a>

<a id="-주요-기능과-처리-방식"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 방법과 구현

| 구성 | 실제 역할 |
| :---: | :--- |
| <a id="layout18-table-27-row-1"></a> 학습 코드 | Blur·Block·조합 노트북이 조건별 입력과 ResNet50 평가를 구성합니다. |
| <a id="layout18-table-27-row-2"></a> 지표 계산 | privacy_score_ssim_psnr_updated가 MS-SSIM과 점 수식을 계산합니다. |
| <a id="layout18-table-27-row-3"></a> 그림 코드 | heatmaps_windows·paper_figures_resnet50·plot_privacy_metrics_split 등이 표와 그림을 구성합니다. |
| <a id="layout18-table-27-row-4"></a> 원고 연결 | 연구 2 최종 PDF/HWP와 코드의 조건·그림을 대조합니다. |


<a name="flow"></a>

<a id="-입력--처리--출력"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 입력·처리·출력

| 입력 | 처리 | 출력 |
| :---: | :--- | :--- |
| **분류 결과·변환 조건** | 지표 계산 | 정확도·유사도·점수 표 |
| **결과표** | 히트맵·막대·분리 지표 그림 | 원고 도표 |
| **최종 원고** | 방법·보고값과코드대조 | 연구 2 읽기 |

<a name="files"></a>

<a id="-파일과-핵심-처리"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 파일별 역할

| 파일 | 이용 방법 |
| :--- | :--- |
| <a id="layout18-table-29-row-1"></a> [자료차수/4차/코드/privacy_score_ssim_psnr_updated.ipynb](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/4%EC%B0%A8/%EC%BD%94%EB%93%9C/privacy_score_ssim_psnr_updated.ipynb) | 설정·함수·실행 셀 |
| <a id="layout18-table-29-row-2"></a> [자료차수/4차/코드/paper_figures_resnet50.ipynb](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/4%EC%B0%A8/%EC%BD%94%EB%93%9C/paper_figures_resnet50.ipynb) | 설정·함수·실행 셀 |
| <a id="layout18-table-29-row-3"></a> [자료차수/4차/코드/heatmaps_windows.ipynb](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/4%EC%B0%A8/%EC%BD%94%EB%93%9C/heatmaps_windows.ipynb) | 설정·함수·실행 셀 |
| <a id="layout18-table-29-row-4"></a> [작성·게재 상태](../%EB%85%BC%EB%AC%B8%EC%83%81%ED%83%9C.md) | **원고 비공개** · 작성·게재 상태 확인 |


<a id="-함수셀로-찾아가기"></a>

### 관련 함수와 셀

**관련 함수와 셀을 파일별로 정리했습니다.**

실행 전 설정과 호출 순서, 출력 경로를 확인하세요.

| 파일 | 핵심 정의 |
| :--- | :--- |
| <a id="layout18-table-30-row-1"></a> [자료차수/4차/코드/privacy_score_ssim_psnr_updated.ipynb](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/4%EC%B0%A8/%EC%BD%94%EB%93%9C/privacy_score_ssim_psnr_updated.ipynb) | 셀 9: `save_condition_sample`<br>셀 11: `block_scramble` · `apply_gaussian_blur`<br>셀 13: `_is_image_file` · `_is_ignored_path` · `collect_image_files` · `load_original_images`<br>셀 15: `_to_gray` · `_downsample_avg2x2` · `_ssim_l_cs` · `compute_ms_ssim` · `compute_ssim_psnr_msssim` · `privacy_score_from_ms_ssim` · `evaluate_condition`<br>셀 21: `combo_fn`<br>셀 25: `_save` · `_annotate_bars`<br>셀 38: `_combo_transform` |
| <a id="layout18-table-30-row-2"></a> [자료차수/4차/코드/paper_figures_resnet50.ipynb](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/4%EC%B0%A8/%EC%BD%94%EB%93%9C/paper_figures_resnet50.ipynb) | 셀 4: `_bar_colors` · `plot_clean_bar`<br>셀 6: `_try_load_json`<br>셀 12: `_try_load_privacy_csv`<br>셀 20: `encryption_strength` |
| <a id="layout18-table-30-row-3"></a> [자료차수/4차/코드/heatmaps_windows.ipynb](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/4%EC%B0%A8/%EC%BD%94%EB%93%9C/heatmaps_windows.ipynb) | 셀 4: `draw_heatmap` |


<a name="setup"></a>

<a id="️-환경과-설정"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 실행 환경과 설정

| 항목 | 조건·기본값 |
| :---: | :--- |
| **코드 위치** | 자료 차수/4차/코드 |
| **원고** | 연구 2 최종 19쪽 |
| **입력** | 의료 원영상·가중치는 별도 준비 |
| **빈 파일** | pareto_scatter.ipynb는 0바이트 |

<a name="usage"></a>

<a id="-준비와-사용-순서"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 실행 순서

1.

논문에서 확인할 그림·지표를 정한 뒤 대응 코드 파일을 엽니다.
2. 학습 결과를 입력받는 그림 코드와 원영상을 읽는 지표 코드를 구분합니다.
3. 입력 경로·CSV/JSON 열·조건 순서를 확인합니다.
4. 빈 pareto_scatter.ipynb는 실행 코드로 사용하지 않고 다른 도표 코드의 실제 내용을 확인합니다.

<a name="results"></a>

<a id="-결과를-읽는-방법"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 결과와 해석

**원고의 보고값과 코드의 설정·저장 결과를 대조하는 자료입니다.**

도표 파일명만으로 새로운 실험 결과를 추정하지 않습니다.

0바이트 pareto_scatter.ipynb는 내용 없는 원본 파일입니다. 실제 산점도·지표 계산 기능은 내용이 있는 대응 노트북을 확인해야 합니다.

<a name="limits"></a>

<a id="️-알려진-제약과-확인-지점"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 제약과 확인 사항

| 상황 | 확인할 내용 |
| :---: | :--- |
| **빈 노트북** | 0바이트 파일에는 실행 가능한 분석 내용이 없습니다. |
| **자료 범위** | 개인 실행기록과 의료 원영상은 포함하지 않습니다. |
| **번호 구분** | 자료 4차는 코드·자료 보관 구분이며 네 번째 연구 논문을 뜻하지 않습니다. |

<a name="changes"></a>

<a id="-이전-단계와의-변화"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 직전 단계와 비교

자료 3차의 소규모 점검에서 후속 원고·전체 지표·도표 코드를 연결한 자료 4차입니다.

[직전 단계 전체 비교·구성](../revision-diffs/folder-4-%EC%97%B4%EB%9E%8C.md) · [전체 파일 크기·해시](../revision-manifests/folder-4.json)

<details>
<summary><strong>이 단계의 파일 기록과 전체 해시</strong></summary>

아래 내용는 해당 단계가 기록될 당시의 파일 정보입니다. 현재 첨부는 [프로젝트 자료 안내](../PAPERS.md)에서 확인할 수 있습니다.

| 파일 | 종류 | 바이트 | SHA-256 |
| :--- | :--- | ---: | :--- |
| <a id="layout18-table-33-row-1"></a> `논문/2차_ResNet50_최종.pdf` | .pdf | 2827829 | `b64645277f78ac2b2c87a1dcc15216ec9ad6c41a5a20f795465748ac0d2f76c7` |
| <a id="layout18-table-33-row-2"></a> [자료차수/4차/코드/block_blur_resnet50_v4_KO.ipynb](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/4%EC%B0%A8/%EC%BD%94%EB%93%9C/block_blur_resnet50_v4_KO.ipynb) | .ipynb | 219524 | `da4b889ce6dc4f4c908cc98986724abd25cd0dbd6aa1425b5e014b1f7a7fee03` |
| <a id="layout18-table-33-row-3"></a> [자료차수/4차/코드/block_encryption_resnet50_rebuilt_KO.ipynb](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/4%EC%B0%A8/%EC%BD%94%EB%93%9C/block_encryption_resnet50_rebuilt_KO.ipynb) | .ipynb | 135877 | `cc8eb1485adac09ffdcb2a5c0e502e016f5a5bb1c60898746be7ef9ce87a1986` |
| <a id="layout18-table-33-row-4"></a> [자료차수/4차/코드/blur_resnet50_rebuilt2_KO.ipynb](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/4%EC%B0%A8/%EC%BD%94%EB%93%9C/blur_resnet50_rebuilt2_KO.ipynb) | .ipynb | 130270 | `2a3da41eff6a705b2e30668e63d4fe42d4029dc307de2cb197ff8a6434f31faa` |
| <a id="layout18-table-33-row-5"></a> [자료차수/4차/코드/heatmaps_windows.ipynb](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/4%EC%B0%A8/%EC%BD%94%EB%93%9C/heatmaps_windows.ipynb) | .ipynb | 8646 | `75c45970b92c8957ea61de8c236e045c3a0d77ed0de942815d3b16ae6e24ef4a` |
| <a id="layout18-table-33-row-6"></a> [자료차수/4차/코드/paper_figures_resnet50.ipynb](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/4%EC%B0%A8/%EC%BD%94%EB%93%9C/paper_figures_resnet50.ipynb) | .ipynb | 37162 | `f317a502c0658e3dbcb90cb7af67db526d6594f733b0a0bccb6ec536a3df53c0` |
| <a id="layout18-table-33-row-7"></a> [자료차수/4차/코드/pareto_scatter.ipynb](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/4%EC%B0%A8/%EC%BD%94%EB%93%9C/pareto_scatter.ipynb) | .ipynb | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| <a id="layout18-table-33-row-8"></a> [자료차수/4차/코드/picture2x2.ipynb](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/4%EC%B0%A8/%EC%BD%94%EB%93%9C/picture2x2.ipynb) | .ipynb | 7054 | `d56ae7885ab9219f62bb695fe1e5de081c7e667ebbf8c5916b87909bff4b2046` |
| <a id="layout18-table-33-row-9"></a> [자료차수/4차/코드/plot_privacy_metrics_split.ipynb](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/4%EC%B0%A8/%EC%BD%94%EB%93%9C/plot_privacy_metrics_split.ipynb) | .ipynb | 18984 | `77cc7650ee472043999937da35fd6ac817330ce45a796c584330571ccf1e05be` |
| <a id="layout18-table-33-row-10"></a> [자료차수/4차/코드/privacy_score_ssim_psnr_updated.ipynb](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/4%EC%B0%A8/%EC%BD%94%EB%93%9C/privacy_score_ssim_psnr_updated.ipynb) | .ipynb | 94241 | `1b25934ba5fbee1a8fa025596bfa852c6cfe2667f9edb56a5fe57852d35ea6b5` |
| <a id="layout18-table-33-row-11"></a> [작성·게재 상태](../%EB%85%BC%EB%AC%B8%EC%83%81%ED%83%9C.md) | .hwp | 414720 | `7f3d880b8df41d7549973470476f6011ce80ca835f36f7ac62e22acdb978f196` |


</details>

---

[프로젝트](../../README.md) · [전체 차수](../REVISION_INDEX.md) · [자료 폴더](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/4%EC%B0%A8/%EC%BD%94%EB%93%9C) · [폴더 3차](folder-3.md)


<a id="layout18-table-15-row-1"></a><a id="layout18-table-15-row-2"></a><a id="layout18-table-15-row-3"></a><a id="layout18-table-15-row-4"></a><a id="layout18-table-21-row-1"></a><a id="layout18-table-21-row-2"></a><a id="layout18-table-21-row-3"></a><a id="layout18-table-21-row-4"></a><a id="layout18-table-3-row-1"></a><a id="layout18-table-3-row-2"></a><a id="layout18-table-3-row-3"></a><a id="layout18-table-3-row-4"></a><a id="layout18-table-9-row-1"></a><a id="layout18-table-9-row-2"></a><a id="layout18-table-9-row-3"></a><a id="layout18-table-9-row-4"></a>

</details>

