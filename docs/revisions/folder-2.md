<!-- ky-reader:start -->
<p align="center"><a href="../../README.md"><img src="../../assets/ky/mark.svg" alt="Home" width="24"/></a> &nbsp; <a href="folder-2.md">한국어</a> &nbsp; · &nbsp; <a href="../../en/README.md">English overview</a> &nbsp; · &nbsp; <a href="https://puvkid.github.io/PUVKID/?lang=ko#project=Lung-CT-Privacy-Project&amp;view=doc&amp;file=docs%2Frevisions%2Ffolder-2.md"><strong>웹에서 보기 ↗</strong></a></p>
<p align="center"><a href="#reading-level-1"><img src="../../assets/ky/l1.svg" alt="Level 1 · Beginner" width="16%"/></a> <a href="#reading-level-2"><img src="../../assets/ky/l2.svg" alt="Level 2 · Explorer" width="16%"/></a> <a href="#reading-level-3"><img src="../../assets/ky/l3.svg" alt="Level 3 · Practitioner" width="16%"/></a> <a href="#reading-level-4"><img src="../../assets/ky/l4.svg" alt="Level 4 · Advanced" width="16%"/></a> <a href="#reading-level-5"><img src="../../assets/ky/l5.svg" alt="Level 5 · Expert" width="16%"/></a></p>
<p align="center"><img src="../../assets/ky/rule.svg" alt="" width="560"/></p>
<!-- ky-reader:end -->

<a id="️-자료-2차--실험-방식-정렬과-조합-노트북-생성"></a>

# 자료 2차·실험 방식 정렬과 조합 노트북 생성

<!-- reading-levels17:start -->
읽기 수준 · [LEVEL 1](#user-content-reading-level-1) · [LEVEL 2](#user-content-reading-level-2) · [LEVEL 3](#user-content-reading-level-3) · [LEVEL 4](#user-content-reading-level-4) · [LEVEL 5](#user-content-reading-level-5)

<details open>
<summary><strong>LEVEL 1 · Beginner — 목적과 동작부터</strong></summary>

<a id="reading-level-1"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 1 - Beginner

<a id="semantic-lung-tools-level-1"></a>

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| **목적** | 기존 Blur·Block 노트북의 학습·모니터 출력을 맞추고 Block→Blur 조합 노트북을 만드는 JavaScript 보조 도구 단계입니다. |
| **변경** | 자료 1차의 노트북 정리에서 방식 정렬·조합 생성·복원 도구로 이어지는 자료 2차입니다. |
| **조건** | **실행기**: Node.js<br>**입력**: 스크립트에 지정된 원본·보관 노트북<br>**출력**: 수정·생성된 ipynb<br>**주의**: 입력 경로·셀 번호·치환 문자열을 먼저 확인 |
| **동작** | 1. paths·sourcePath·outputPath의 실제 파일을 확인합니다. |
| **결과** | 도구의 실행 결과는 노트북 코드의 변경입니다.<br>학습이나 새 성능 평가의 완료를 의미하지 않습니다. |

### LEVEL 1 · 자료 차수의 수정 도구와 소규모 계산

**자료 2차·실험 방식 정렬과 조합 노트북 생성**의 범위에서 설명합니다. 먼저 이 자료가 무엇을 바꾸고 무엇을 보여 주는지 살펴봅니다. 아래 조건은 이 문서에 연결된 파일의 내용이며 다른 차수의 결과를 함께 센 값이 아닙니다.

| 항목 | 이 차수의 내용 |
| :--- | :--- |
| <a id="layout18-table-1-row-1"></a> **목적** | 노트북을 직접 학습하는 코드와 노트북의 셀 내용을 수정하는 도구를 구분합니다. 이 스크립트들은 파일을 읽고 지정 문자열을 치환한 뒤 다시 저장합니다. |
| <a id="layout18-table-1-row-2"></a> **구현** | **방식 정렬**: align_experiment_methods.mjs가 Blur 설계를 유지하며 GPU 모니터 필드·그래프의 호환 처리를 맞춥니다.<br>**조합 생성**: build_block_blur_notebook.mjs가 Blur 노트북을 바탕으로 Block →Blur100 조합의 설정·함수를 구성합니다.<br>**입력 확인**: replaceOrThrow가 대상 문자열이 없으면 중단하도록 구성돼 있습니다.<br>**복원**: rollback_original_notebooks.mjs가 보관본과 지정 셀을 이용해 이전 구성을 복원합니다. |
| <a id="layout18-table-1-row-3"></a> **조건** | **실행기**: Node.js<br>**입력**: 스크립트에 지정된 원본·보관 노트북<br>**출력**: 수정·생성된 ipynb<br>**주의**: 입력 경로·셀 번호·치환 문자열을 먼저 확인 |
| <a id="layout18-table-1-row-4"></a> **관측과 해석·한계·자료 연결** | 도구의 실행 결과는 노트북 코드의 변경입니다. 학습이나 새 성능 평가의 완료를 의미하지 않습니다.<br>공통 모니터 필드와 그래프의 호환성, 변환 순서와 원본 복원 범위를 구별해 읽습니다.<br>**경로**: 도구에 지정된 경로와 실행 위치를 확인합니다.<br>**원문 변경**: 노트북을 직접 다시 쓰므로 원본과 작업 사본을 구분합니다.<br>**정확한 치환**: 예상 셀이 다른 버전이면 치환 전 조건부터 확인합니다.<br>[이 차수 전체 상세](#purpose) · [실행 순서](#usage) · [결과와 해석](#results) · [프로젝트 공통 안내](../../README.md)<br>다른 자료 차수의 구현·관측은 [자료 1차](folder-1.md#user-content-reading-level-1) · [자료 3차](folder-3.md#user-content-reading-level-1) · [자료 4차](folder-4.md#user-content-reading-level-1)에서 별도로 확인합니다. |


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A81.md)


</details>

<details>
<summary><strong>LEVEL 2 · Explorer — 구성과 연결 원리</strong></summary>

<a id="reading-level-2"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 2 - Explorer

<a id="semantic-lung-tools-level-2"></a>

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| **목적** | 기존 Blur·Block 노트북의 학습·모니터 출력을 맞추고 Block→Blur 조합 노트북을 만드는 JavaScript 보조 도구 단계입니다. |
| **변경** | 자료 1차의 노트북 정리에서 방식 정렬·조합 생성·복원 도구로 이어지는 자료 2차입니다. |
| **조건** | **실행기**: Node.js<br>**입력**: 스크립트에 지정된 원본·보관 노트북<br>**출력**: 수정·생성된 ipynb<br>**주의**: 입력 경로·셀 번호·치환 문자열을 먼저 확인 |
| **동작** | 1. paths·sourcePath·outputPath의 실제 파일을 확인합니다. |
| **결과** | 도구의 실행 결과는 노트북 코드의 변경입니다.<br>학습이나 새 성능 평가의 완료를 의미하지 않습니다. |

### LEVEL 2 · 자료 차수의 수정 도구와 소규모 계산

**자료 2차·실험 방식 정렬과 조합 노트북 생성**의 범위에서 설명합니다. 입력 → 처리 → 출력의 순서로 읽습니다. 설정을 준비한 것과 실제 실행에서 얻은 결과를 구분하고, 관측값은 같은 입력·설정의 기록과 연결합니다.

| 항목 | 이 차수의 내용 |
| :--- | :--- |
| <a id="layout18-table-6-row-1"></a> **목적** | 노트북을 직접 학습하는 코드와 노트북의 셀 내용을 수정하는 도구를 구분합니다. 이 스크립트들은 파일을 읽고 지정 문자열을 치환한 뒤 다시 저장합니다. |
| <a id="layout18-table-6-row-2"></a> **구현** | **방식 정렬**: align_experiment_methods.mjs가 Blur 설계를 유지하며 GPU 모니터 필드·그래프의 호환 처리를 맞춥니다.<br>**조합 생성**: build_block_blur_notebook.mjs가 Blur 노트북을 바탕으로 Block →Blur100 조합의 설정·함수를 구성합니다.<br>**입력 확인**: replaceOrThrow가 대상 문자열이 없으면 중단하도록 구성돼 있습니다.<br>**복원**: rollback_original_notebooks.mjs가 보관본과 지정 셀을 이용해 이전 구성을 복원합니다. |
| <a id="layout18-table-6-row-3"></a> **조건** | **실행기**: Node.js<br>**입력**: 스크립트에 지정된 원본·보관 노트북<br>**출력**: 수정·생성된 ipynb<br>**주의**: 입력 경로·셀 번호·치환 문자열을 먼저 확인 |
| <a id="layout18-table-6-row-4"></a> **관측과 해석·한계·자료 연결** | 도구의 실행 결과는 노트북 코드의 변경입니다. 학습이나 새 성능 평가의 완료를 의미하지 않습니다.<br>공통 모니터 필드와 그래프의 호환성, 변환 순서와 원본 복원 범위를 구별해 읽습니다.<br>**경로**: 도구에 지정된 경로와 실행 위치를 확인합니다.<br>**원문 변경**: 노트북을 직접 다시 쓰므로 원본과 작업 사본을 구분합니다.<br>**정확한 치환**: 예상 셀이 다른 버전이면 치환 전 조건부터 확인합니다.<br>[이 차수 전체 상세](#purpose) · [실행 순서](#usage) · [결과와 해석](#results) · [프로젝트 공통 안내](../../README.md)<br>다른 자료 차수의 구현·관측은 [자료 1차](folder-1.md#user-content-reading-level-2) · [자료 3차](folder-3.md#user-content-reading-level-2) · [자료 4차](folder-4.md#user-content-reading-level-2)에서 별도로 확인합니다. |


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A82.md)


</details>

<details>
<summary><strong>LEVEL 3 · Practitioner — 준비·실행·결과 확인</strong></summary>

<a id="reading-level-3"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 3 - Practitioner

<a id="semantic-lung-tools-level-3"></a>

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| **목적** | 기존 Blur·Block 노트북의 학습·모니터 출력을 맞추고 Block→Blur 조합 노트북을 만드는 JavaScript 보조 도구 단계입니다. |
| **변경** | 자료 1차의 노트북 정리에서 방식 정렬·조합 생성·복원 도구로 이어지는 자료 2차입니다. |
| **조건** | **실행기**: Node.js<br>**입력**: 스크립트에 지정된 원본·보관 노트북<br>**출력**: 수정·생성된 ipynb<br>**주의**: 입력 경로·셀 번호·치환 문자열을 먼저 확인 |
| **동작** | 1. paths·sourcePath·outputPath의 실제 파일을 확인합니다. |
| **결과** | 도구의 실행 결과는 노트북 코드의 변경입니다.<br>학습이나 새 성능 평가의 완료를 의미하지 않습니다. |

### LEVEL 3 · 자료 차수의 수정 도구와 소규모 계산

**자료 2차·실험 방식 정렬과 조합 노트북 생성**의 범위에서 설명합니다. 실행할 파일을 먼저 고르고 아래 전체 상세의 경로·설정·호출 순서를 확인합니다. 표의 구성과 조건을 해당 파일에 맞춰 읽으며 문서 정리 자체가 새 실행을 뜻하지는 않습니다.

| 항목 | 이 차수의 내용 |
| :--- | :--- |
| <a id="layout18-table-11-row-1"></a> **목적** | 노트북을 직접 학습하는 코드와 노트북의 셀 내용을 수정하는 도구를 구분합니다. 이 스크립트들은 파일을 읽고 지정 문자열을 치환한 뒤 다시 저장합니다. |
| <a id="layout18-table-11-row-2"></a> **구현** | **방식 정렬**: align_experiment_methods.mjs가 Blur 설계를 유지하며 GPU 모니터 필드·그래프의 호환 처리를 맞춥니다.<br>**조합 생성**: build_block_blur_notebook.mjs가 Blur 노트북을 바탕으로 Block →Blur100 조합의 설정·함수를 구성합니다.<br>**입력 확인**: replaceOrThrow가 대상 문자열이 없으면 중단하도록 구성돼 있습니다.<br>**복원**: rollback_original_notebooks.mjs가 보관본과 지정 셀을 이용해 이전 구성을 복원합니다. |
| <a id="layout18-table-11-row-3"></a> **조건** | **실행기**: Node.js<br>**입력**: 스크립트에 지정된 원본·보관 노트북<br>**출력**: 수정·생성된 ipynb<br>**주의**: 입력 경로·셀 번호·치환 문자열을 먼저 확인 |
| <a id="layout18-table-11-row-4"></a> **관측과 해석·한계·자료 연결** | 도구의 실행 결과는 노트북 코드의 변경입니다. 학습이나 새 성능 평가의 완료를 의미하지 않습니다.<br>공통 모니터 필드와 그래프의 호환성, 변환 순서와 원본 복원 범위를 구별해 읽습니다.<br>**경로**: 도구에 지정된 경로와 실행 위치를 확인합니다.<br>**원문 변경**: 노트북을 직접 다시 쓰므로 원본과 작업 사본을 구분합니다.<br>**정확한 치환**: 예상 셀이 다른 버전이면 치환 전 조건부터 확인합니다.<br>[이 차수 전체 상세](#purpose) · [실행 순서](#usage) · [결과와 해석](#results) · [프로젝트 공통 안내](../../README.md)<br>다른 자료 차수의 구현·관측은 [자료 1차](folder-1.md#user-content-reading-level-3) · [자료 3차](folder-3.md#user-content-reading-level-3) · [자료 4차](folder-4.md#user-content-reading-level-3)에서 별도로 확인합니다. |


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A83.md)


</details>

<details>
<summary><strong>LEVEL 4 · Advanced — 구현·설계·실패 처리</strong></summary>

<a id="reading-level-4"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 4 - Advanced

<a id="semantic-lung-tools-level-4"></a>

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| **목적** | 기존 Blur·Block 노트북의 학습·모니터 출력을 맞추고 Block→Blur 조합 노트북을 만드는 JavaScript 보조 도구 단계입니다. |
| **변경** | 자료 1차의 노트북 정리에서 방식 정렬·조합 생성·복원 도구로 이어지는 자료 2차입니다. |
| **조건** | **실행기**: Node.js<br>**입력**: 스크립트에 지정된 원본·보관 노트북<br>**출력**: 수정·생성된 ipynb<br>**주의**: 입력 경로·셀 번호·치환 문자열을 먼저 확인 |
| **동작** | 1. paths·sourcePath·outputPath의 실제 파일을 확인합니다. |
| **결과** | 도구의 실행 결과는 노트북 코드의 변경입니다.<br>학습이나 새 성능 평가의 완료를 의미하지 않습니다. |

### LEVEL 4 · 자료 차수의 수정 도구와 소규모 계산

**자료 2차·실험 방식 정렬과 조합 노트북 생성**의 범위에서 설명합니다. 입력 준비·변환 또는 셀 수정·계산·저장의 경계를 나누어 읽습니다. 각 설정과 출력의 대응은 이 차수 자료를 기준으로 확인하고 다른 차수의 구현은 관련 링크에서 별도로 살펴봅니다.

| 항목 | 이 차수의 내용 |
| :--- | :--- |
| <a id="layout18-table-16-row-1"></a> **목적** | 노트북을 직접 학습하는 코드와 노트북의 셀 내용을 수정하는 도구를 구분합니다. 이 스크립트들은 파일을 읽고 지정 문자열을 치환한 뒤 다시 저장합니다. |
| <a id="layout18-table-16-row-2"></a> **구현** | **방식 정렬**: align_experiment_methods.mjs가 Blur 설계를 유지하며 GPU 모니터 필드·그래프의 호환 처리를 맞춥니다.<br>**조합 생성**: build_block_blur_notebook.mjs가 Blur 노트북을 바탕으로 Block →Blur100 조합의 설정·함수를 구성합니다.<br>**입력 확인**: replaceOrThrow가 대상 문자열이 없으면 중단하도록 구성돼 있습니다.<br>**복원**: rollback_original_notebooks.mjs가 보관본과 지정 셀을 이용해 이전 구성을 복원합니다. |
| <a id="layout18-table-16-row-3"></a> **조건** | **실행기**: Node.js<br>**입력**: 스크립트에 지정된 원본·보관 노트북<br>**출력**: 수정·생성된 ipynb<br>**주의**: 입력 경로·셀 번호·치환 문자열을 먼저 확인 |
| <a id="layout18-table-16-row-4"></a> **관측과 해석·한계·자료 연결** | 도구의 실행 결과는 노트북 코드의 변경입니다. 학습이나 새 성능 평가의 완료를 의미하지 않습니다.<br>공통 모니터 필드와 그래프의 호환성, 변환 순서와 원본 복원 범위를 구별해 읽습니다.<br>**경로**: 도구에 지정된 경로와 실행 위치를 확인합니다.<br>**원문 변경**: 노트북을 직접 다시 쓰므로 원본과 작업 사본을 구분합니다.<br>**정확한 치환**: 예상 셀이 다른 버전이면 치환 전 조건부터 확인합니다.<br>[이 차수 전체 상세](#purpose) · [실행 순서](#usage) · [결과와 해석](#results) · [프로젝트 공통 안내](../../README.md)<br>다른 자료 차수의 구현·관측은 [자료 1차](folder-1.md#user-content-reading-level-4) · [자료 3차](folder-3.md#user-content-reading-level-4) · [자료 4차](folder-4.md#user-content-reading-level-4)에서 별도로 확인합니다. |


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A84.md)


</details>

<details>
<summary><strong>LEVEL 5 · Expert — 근거·프로토콜·한계 검토</strong></summary>

<a id="reading-level-5"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 5 - Expert

<a id="semantic-lung-tools-level-5"></a>

### LEVEL 5 · 자료 차수의 수정 도구와 소규모 계산

**자료 2차·실험 방식 정렬과 조합 노트북 생성**의 범위에서 설명합니다. 코드에 정의된 동작·설정, 저장된 관측값, 재현에 필요한 입력을 구분합니다. 분모·변환 위치·모델 대응과 알려진 한계를 유지하며 다른 차수나 원고의 결과를 이 자료의 실측으로 합치지 않습니다.

| 항목 | 이 차수의 내용 |
| :--- | :--- |
| <a id="layout18-table-21-row-1"></a> **목적** | 노트북을 직접 학습하는 코드와 노트북의 셀 내용을 수정하는 도구를 구분합니다. 이 스크립트들은 파일을 읽고 지정 문자열을 치환한 뒤 다시 저장합니다. |
| <a id="layout18-table-21-row-2"></a> **구현** | **방식 정렬**: align_experiment_methods.mjs가 Blur 설계를 유지하며 GPU 모니터 필드·그래프의 호환 처리를 맞춥니다.<br>**조합 생성**: build_block_blur_notebook.mjs가 Blur 노트북을 바탕으로 Block →Blur100 조합의 설정·함수를 구성합니다.<br>**입력 확인**: replaceOrThrow가 대상 문자열이 없으면 중단하도록 구성돼 있습니다.<br>**복원**: rollback_original_notebooks.mjs가 보관본과 지정 셀을 이용해 이전 구성을 복원합니다. |
| <a id="layout18-table-21-row-3"></a> **조건** | **실행기**: Node.js<br>**입력**: 스크립트에 지정된 원본·보관 노트북<br>**출력**: 수정·생성된 ipynb<br>**주의**: 입력 경로·셀 번호·치환 문자열을 먼저 확인 |
| <a id="layout18-table-21-row-4"></a> **관측과 해석·한계·자료 연결** | 도구의 실행 결과는 노트북 코드의 변경입니다. 학습이나 새 성능 평가의 완료를 의미하지 않습니다.<br>공통 모니터 필드와 그래프의 호환성, 변환 순서와 원본 복원 범위를 구별해 읽습니다.<br>**경로**: 도구에 지정된 경로와 실행 위치를 확인합니다.<br>**원문 변경**: 노트북을 직접 다시 쓰므로 원본과 작업 사본을 구분합니다.<br>**정확한 치환**: 예상 셀이 다른 버전이면 치환 전 조건부터 확인합니다.<br>[이 차수 전체 상세](#purpose) · [실행 순서](#usage) · [결과와 해석](#results) · [프로젝트 공통 안내](../../README.md)<br>다른 자료 차수의 구현·관측은 [자료 1차](folder-1.md) · [자료 3차](folder-3.md) · [자료 4차](folder-4.md)에서 별도로 확인합니다. |


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A85.md)

<!-- reading-levels17:end -->

기존 Blur·Block 노트북의 학습·모니터 출력을 맞추고 Block→Blur 조합 노트북을 만드는 JavaScript 보조 도구 단계입니다.

분야: 개발 보조 도구 › Node.js › 노트북 셀 생성·치환·복원

[목적](#purpose) · [기능](#features) · [입출력](#flow) · [구성](#files) · [준비](#setup) · [사용법](#usage) · [결과](#results) · [제약](#limits) · [변경](#changes)

<a name="purpose"></a>

<a id="-이-단계에서-하는-일"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 연구 목적

**노트북을 직접 학습하는 코드와 노트북의 셀 내용을 수정하는 도구를 구분합니다.**

이 스크립트들은 파일을 읽고 지정 문자열을 치환한 뒤 다시 저장합니다.

<a name="features"></a>

<a id="-주요-기능과-처리-방식"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 방법과 구현

| 구성 | 실제 역할 |
| :---: | :--- |
| <a id="layout18-table-22-row-1"></a> 방식 정렬 | align_experiment_methods.mjs가 Blur 설계를 유지하며 GPU 모니터 필드·그래프의 호환 처리를 맞춥니다. |
| <a id="layout18-table-22-row-2"></a> 조합 생성 | build_block_blur_notebook.mjs가 Blur 노트북을 바탕으로 Block →Blur100 조합의 설정·함수를 구성합니다. |
| <a id="layout18-table-22-row-3"></a> 입력 확인 | replaceOrThrow가 대상 문자열이 없으면 중단하도록 구성돼 있습니다. |
| <a id="layout18-table-22-row-4"></a> 복원 | rollback_original_notebooks.mjs가 보관본과 지정 셀을 이용해 이전 구성을 복원합니다. |


<a name="flow"></a>

<a id="-입력--처리--출력"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 입력·처리·출력

| 입력 | 처리 | 출력 |
| :---: | :--- | :--- |
| **기존 ipynb** | JSON 읽기·셀 소스 추출 | 수정 대상 코드 |
| **지정 문자열·새 함수** | 존재 확인과 치환 | 설정이 맞춰진 ipynb |
| **보관본** | 복사·선택 셀 복원 | 이전 구성 |

<a name="files"></a>

<a id="-파일과-핵심-처리"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 파일별 역할

| 파일 | 이용 방법 |
| :--- | :--- |
| **[자료차수/2차/align_experiment_methods.mjs](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/2%EC%B0%A8/align_experiment_methods.mjs)** | 노트북 구성·변경 도구 |
| **[자료차수/2차/build_block_blur_notebook.mjs](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/2%EC%B0%A8/build_block_blur_notebook.mjs)** | 노트북 구성·변경 도구 |
| **[자료차수/2차/rollback_original_notebooks.mjs](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/2%EC%B0%A8/rollback_original_notebooks.mjs)** | 노트북 구성·변경 도구 |

<a id="-함수셀로-찾아가기"></a>

### 관련 함수와 셀

**관련 함수와 셀을 파일별로 정리했습니다.**

실행 전 설정과 호출 순서, 출력 경로를 확인하세요.

| 파일 | 핵심 정의 |
| :--- | :--- |
| <a id="layout18-table-25-row-1"></a> [자료차수/2차/align_experiment_methods.mjs](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/2%EC%B0%A8/align_experiment_methods.mjs) | 소스: `getSource` · `setSource` · `replaceOrThrow` · `addGpuLogCompatibility` · `addComboGpuLogCompatibility` · `makeGpuGraphRobust` · `makeGpuSummaryRobust` · `run_experiment` |
| <a id="layout18-table-25-row-2"></a> [자료차수/2차/build_block_blur_notebook.mjs](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/2%EC%B0%A8/build_block_blur_notebook.mjs) | 소스: `getSource` · `setSource` · `replaceOrThrow` · `condition_key` · `condition_label` · `condition_short_label` · `condition_label_from_key` · `set_reproducible` |
| <a id="layout18-table-25-row-3"></a> [자료차수/2차/rollback_original_notebooks.mjs](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/2%EC%B0%A8/rollback_original_notebooks.mjs) | 소스: `getSource` · `setSource` · `replaceOrThrow` |


<a name="setup"></a>

<a id="️-환경과-설정"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 실행 환경과 설정

| 항목 | 조건·기본값 |
| :---: | :--- |
| **실행기** | Node.js |
| **입력** | 스크립트에 지정된 원본·보관 노트북 |
| **출력** | 수정·생성된 ipynb |
| **주의** | 입력 경로·셀 번호·치환 문자열을 먼저 확인 |

<a name="usage"></a>

<a id="-준비와-사용-순서"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 실행 순서

1. paths·sourcePath·outputPath의 실제 파일을 확인합니다.
2. 수정할 셀과 replaceOrThrow의 전후 문자열을 읽습니다.
3. 원본을 별도 보관하고 출력 대상이 실행 중인 노트북이 아닌지 확인합니다.
4. 생성·수정 뒤 JSON·셀 소스와 전체 차이를 비교하고 이후 학습은 별도로 준비합니다.

<a name="results"></a>

<a id="-결과를-읽는-방법"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 결과와 해석

**도구의 실행 결과는 노트북 코드의 변경입니다.**

학습이나 새 성능 평가의 완료를 의미하지 않습니다.

공통 모니터 필드와 그래프의 호환성, 변환 순서와 원본 복원 범위를 구별해 읽습니다.

<a name="limits"></a>

<a id="️-알려진-제약과-확인-지점"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 제약과 확인 사항

| 상황 | 확인할 내용 |
| :---: | :--- |
| **경로** | 도구에 지정된 경로와 실행 위치를 확인합니다. |
| **원문 변경** | 노트북을 직접 다시 쓰므로 원본과 작업 사본을 구분합니다. |
| **정확한 치환** | 예상 셀이 다른 버전이면 치환 전 조건부터 확인합니다. |

<a name="changes"></a>

<a id="-이전-단계와의-변화"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 직전 단계와 비교

자료 1차의 노트북 정리에서 방식 정렬·조합 생성·복원 도구로 이어지는 자료 2차입니다.

[직전 단계 전체 비교·구성](../revision-diffs/folder-2-%EC%97%B4%EB%9E%8C.md) · [전체 파일 크기·해시](../revision-manifests/folder-2.json)

<details>
<summary><strong>이 단계의 파일 기록과 전체 해시</strong></summary>

아래 내용는 해당 단계가 기록될 당시의 파일 정보입니다. 현재 첨부는 [프로젝트 자료 안내](../PAPERS.md)에서 확인할 수 있습니다.

| 파일 | 종류 | 바이트 | SHA-256 |
| :--- | :--- | ---: | :--- |
| <a id="layout18-table-28-row-1"></a> [자료차수/2차/align_experiment_methods.mjs](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/2%EC%B0%A8/align_experiment_methods.mjs) | .mjs | 11300 | `137dbb097d5821e11f17326afa3b37a3cb2f570ca010e0c2b3f81f5c517b5b22` |
| <a id="layout18-table-28-row-2"></a> [자료차수/2차/build_block_blur_notebook.mjs](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/2%EC%B0%A8/build_block_blur_notebook.mjs) | .mjs | 29388 | `bd77b870fe40d0a6318b49f210ae38b533401eb0b874c253277c6f673b86d70a` |
| <a id="layout18-table-28-row-3"></a> [자료차수/2차/rollback_original_notebooks.mjs](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/2%EC%B0%A8/rollback_original_notebooks.mjs) | .mjs | 3358 | `c311e74df31a801231b391e4a692cc870e31f3ec950b9eb1fedd7169bbeb5c29` |


</details>

---

[프로젝트](../../README.md) · [전체 차수](../REVISION_INDEX.md) · [자료 폴더](../../%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98/2%EC%B0%A8) · [1차](folder-1.md) · [폴더 3차](folder-3.md)


<a id="layout18-table-12-row-1"></a><a id="layout18-table-12-row-2"></a><a id="layout18-table-12-row-3"></a><a id="layout18-table-12-row-4"></a><a id="layout18-table-17-row-1"></a><a id="layout18-table-17-row-2"></a><a id="layout18-table-17-row-3"></a><a id="layout18-table-17-row-4"></a><a id="layout18-table-2-row-1"></a><a id="layout18-table-2-row-2"></a><a id="layout18-table-2-row-3"></a><a id="layout18-table-2-row-4"></a><a id="layout18-table-7-row-1"></a><a id="layout18-table-7-row-2"></a><a id="layout18-table-7-row-3"></a><a id="layout18-table-7-row-4"></a>

</details>

