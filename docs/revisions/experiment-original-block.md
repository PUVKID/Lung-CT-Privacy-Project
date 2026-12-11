<!-- ky-reader:start -->
<p align="center"><a href="../../README.md"><img src="../../assets/ky/mark.svg" alt="Home" width="24"/></a> &nbsp; <a href="experiment-original-block.md">한국어</a> &nbsp; · &nbsp; <a href="../../en/README.md">English overview</a> &nbsp; · &nbsp; <a href="https://puvkid.github.io/PUVKID/?lang=ko#project=Lung-CT-Privacy-Project&amp;view=doc&amp;file=docs%2Frevisions%2Fexperiment-original-block.md"><strong>웹에서 보기 ↗</strong></a></p>
<p align="center"><a href="#reading-level-1"><img src="../../assets/ky/l1.svg" alt="Level 1 · Beginner" width="16%"/></a> <a href="#reading-level-2"><img src="../../assets/ky/l2.svg" alt="Level 2 · Explorer" width="16%"/></a> <a href="#reading-level-3"><img src="../../assets/ky/l3.svg" alt="Level 3 · Practitioner" width="16%"/></a> <a href="#reading-level-4"><img src="../../assets/ky/l4.svg" alt="Level 4 · Advanced" width="16%"/></a> <a href="#reading-level-5"><img src="../../assets/ky/l5.svg" alt="Level 5 · Expert" width="16%"/></a></p>
<p align="center"><img src="../../assets/ky/rule.svg" alt="" width="560"/></p>
<!-- ky-reader:end -->

<a id="-블록-1차--저장된-10조건-분류-결과"></a>

# 블록 1차·저장된 10 조 건 분류 결과

<!-- reading-levels17:start -->
읽기 수준 · [LEVEL 1](#user-content-reading-level-1) · [LEVEL 2](#user-content-reading-level-2) · [LEVEL 3](#user-content-reading-level-3) · [LEVEL 4](#user-content-reading-level-4) · [LEVEL 5](#user-content-reading-level-5)

<details open>
<summary><strong>LEVEL 1 · Beginner — 목적과 동작부터</strong></summary>

<a id="reading-level-1"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 1 - Beginner

<a id="semantic-lung-study1-level-1"></a>

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| **목적** | 입력 변환 조건별 정확도·ROC-AUC·클래스별 Recall·혼동 행렬을 보관한 결과 JSON입니다.<br>저장 결과와 그래프 입력을 대조할 수 있습니다. |
| **변경** | 입력 변환의 기존 결과를 보관한 자료입니다.<br>각 조건의 전체 값·혼동행렬과 그래프를 연결합니다. |
| **조건** | **읽기**: JSON 뷰어 또는 Python<br>**조건 수**: 10<br>**클래스 순서**: Bengin cases·Malignant cases·Normal cases<br>**기준 정확도**: 0.9291666666666667 |
| **동작** | 1.<br>JSON에서 조건 키와 sigma 또는 block_size를 확인합니다. |
| **결과** | per_class_acc는 혼동 행렬의 해당 행 정답 비율과 대응하므로 클래스별 Recall로 읽습니다. |

### LEVEL 1 · 하계 연구의 입력 변환과 보고값

**블록 1차·저장된 10 조건 분류 결과**의 범위에서 설명합니다. 먼저 이 자료가 무엇을 바꾸고 무엇을 보여 주는지 살펴봅니다. 아래 조건은 이 문서에 연결된 파일의 내용이며 다른 차수의 결과를 함께 센 값이 아닙니다.

| 항목 | 이 차수의 내용 |
| :--- | :--- |
| <a id="layout18-table-1-row-1"></a> **목적** | 이 자료의 기준 정확도는 0.9291666666666667입니다. 블러와 블록의 기준 실행 값은 서로 구분합니다. |
| <a id="layout18-table-1-row-2"></a> **구현** | **조건**: 실제로 저장된 블록 512·256·128·64·32·16·8·4·2·1의 10 조건을 읽습니다.<br>**분류 지표**: acc·roc_auc·per_class_acc를 조건별로 담습니다.<br>**혼동 행렬**: cm과 class_names의 순서를 함께 보며 클래스별 Recall을 확인합니다.<br>**그래프 입력**: 연구 1의 그래프 노트북에서 같은 조건 명·실행의 값을 사용하는지 확인합니다. |
| <a id="layout18-table-1-row-3"></a> **조건·관측과 해석·한계·자료 연결** | **읽기**: JSON 뷰어 또는 Python<br>**조건 수**: 10<br>**클래스 순서**: Bengin cases·Malignant cases·Normal cases<br>**기준 정확도**: 0.9291666666666667<br>per_class_acc는 혼동 행렬의 해당 행 정답 비율과 대응하므로 클래스별 Recall로 읽습니다.<br>저장 JSON은 조건별 결과 기록입니다. 전체 학습을 재현하려면 원영상·가중치·분할 기록이 따로 필요하며 후속 ResNet50 원고의 결과와 구분합니다.<br>**실행 범위**: 결과 기록이며 새 학습을 진행하는 코드가 아닙니다.<br>**재현 입력**: 원영상·모델·분할·학습 기록은 별도로 필요합니다.<br>**연구 구분**: EfficientNetV2-S 하계 결과와 후속 ResNet50 결과를 혼합하지 않습니다.<br>[이 차수 전체 상세](#purpose) · [실행 순서](#usage) · [결과와 해석](#results) · [프로젝트 공통 안내](../../README.md)<br>하계 연구의 방법·논문 보고값은 [연구 1 설명](study-1.md#user-content-reading-level-1)에서 확인합니다. |


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A81.md)


</details>

<details>
<summary><strong>LEVEL 2 · Explorer — 구성과 연결 원리</strong></summary>

<a id="reading-level-2"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 2 - Explorer

<a id="semantic-lung-study1-level-2"></a>

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| **목적** | 입력 변환 조건별 정확도·ROC-AUC·클래스별 Recall·혼동 행렬을 보관한 결과 JSON입니다.<br>저장 결과와 그래프 입력을 대조할 수 있습니다. |
| **변경** | 입력 변환의 기존 결과를 보관한 자료입니다.<br>각 조건의 전체 값·혼동행렬과 그래프를 연결합니다. |
| **조건** | **읽기**: JSON 뷰어 또는 Python<br>**조건 수**: 10<br>**클래스 순서**: Bengin cases·Malignant cases·Normal cases<br>**기준 정확도**: 0.9291666666666667 |
| **동작** | 1.<br>JSON에서 조건 키와 sigma 또는 block_size를 확인합니다. |
| **결과** | per_class_acc는 혼동 행렬의 해당 행 정답 비율과 대응하므로 클래스별 Recall로 읽습니다. |

### LEVEL 2 · 하계 연구의 입력 변환과 보고값

**블록 1차·저장된 10 조건 분류 결과**의 범위에서 설명합니다. 입력 → 처리 → 출력의 순서로 읽습니다. 설정을 준비한 것과 실제 실행에서 얻은 결과를 구분하고, 관측값은 같은 입력·설정의 기록과 연결합니다.

| 항목 | 이 차수의 내용 |
| :--- | :--- |
| <a id="layout18-table-6-row-1"></a> **목적** | 이 자료의 기준 정확도는 0.9291666666666667입니다. 블러와 블록의 기준 실행 값은 서로 구분합니다. |
| <a id="layout18-table-6-row-2"></a> **구현** | **조건**: 실제로 저장된 블록 512·256·128·64·32·16·8·4·2·1의 10 조건을 읽습니다.<br>**분류 지표**: acc·roc_auc·per_class_acc를 조건별로 담습니다.<br>**혼동 행렬**: cm과 class_names의 순서를 함께 보며 클래스별 Recall을 확인합니다.<br>**그래프 입력**: 연구 1의 그래프 노트북에서 같은 조건 명·실행의 값을 사용하는지 확인합니다. |
| <a id="layout18-table-6-row-3"></a> **조건·관측과 해석·한계·자료 연결** | **읽기**: JSON 뷰어 또는 Python<br>**조건 수**: 10<br>**클래스 순서**: Bengin cases·Malignant cases·Normal cases<br>**기준 정확도**: 0.9291666666666667<br>per_class_acc는 혼동 행렬의 해당 행 정답 비율과 대응하므로 클래스별 Recall로 읽습니다.<br>저장 JSON은 조건별 결과 기록입니다. 전체 학습을 재현하려면 원영상·가중치·분할 기록이 따로 필요하며 후속 ResNet50 원고의 결과와 구분합니다.<br>**실행 범위**: 결과 기록이며 새 학습을 진행하는 코드가 아닙니다.<br>**재현 입력**: 원영상·모델·분할·학습 기록은 별도로 필요합니다.<br>**연구 구분**: EfficientNetV2-S 하계 결과와 후속 ResNet50 결과를 혼합하지 않습니다.<br>[이 차수 전체 상세](#purpose) · [실행 순서](#usage) · [결과와 해석](#results) · [프로젝트 공통 안내](../../README.md)<br>하계 연구의 방법·논문 보고값은 [연구 1 설명](study-1.md#user-content-reading-level-2)에서 확인합니다. |


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A82.md)


</details>

<details>
<summary><strong>LEVEL 3 · Practitioner — 준비·실행·결과 확인</strong></summary>

<a id="reading-level-3"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 3 - Practitioner

<a id="semantic-lung-study1-level-3"></a>

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| **목적** | 입력 변환 조건별 정확도·ROC-AUC·클래스별 Recall·혼동 행렬을 보관한 결과 JSON입니다.<br>저장 결과와 그래프 입력을 대조할 수 있습니다. |
| **변경** | 입력 변환의 기존 결과를 보관한 자료입니다.<br>각 조건의 전체 값·혼동행렬과 그래프를 연결합니다. |
| **조건** | **읽기**: JSON 뷰어 또는 Python<br>**조건 수**: 10<br>**클래스 순서**: Bengin cases·Malignant cases·Normal cases<br>**기준 정확도**: 0.9291666666666667 |
| **동작** | 1.<br>JSON에서 조건 키와 sigma 또는 block_size를 확인합니다. |
| **결과** | per_class_acc는 혼동 행렬의 해당 행 정답 비율과 대응하므로 클래스별 Recall로 읽습니다. |

### LEVEL 3 · 하계 연구의 입력 변환과 보고값

**블록 1차·저장된 10 조건 분류 결과**의 범위에서 설명합니다. 실행할 파일을 먼저 고르고 아래 전체 상세의 경로·설정·호출 순서를 확인합니다. 표의 구성과 조건을 해당 파일에 맞춰 읽으며 문서 정리 자체가 새 실행을 뜻하지는 않습니다.

| 항목 | 이 차수의 내용 |
| :--- | :--- |
| <a id="layout18-table-11-row-1"></a> **목적** | 이 자료의 기준 정확도는 0.9291666666666667입니다. 블러와 블록의 기준 실행 값은 서로 구분합니다. |
| <a id="layout18-table-11-row-2"></a> **구현** | **조건**: 실제로 저장된 블록 512·256·128·64·32·16·8·4·2·1의 10 조건을 읽습니다.<br>**분류 지표**: acc·roc_auc·per_class_acc를 조건별로 담습니다.<br>**혼동 행렬**: cm과 class_names의 순서를 함께 보며 클래스별 Recall을 확인합니다.<br>**그래프 입력**: 연구 1의 그래프 노트북에서 같은 조건 명·실행의 값을 사용하는지 확인합니다. |
| <a id="layout18-table-11-row-3"></a> **조건·관측과 해석·한계·자료 연결** | **읽기**: JSON 뷰어 또는 Python<br>**조건 수**: 10<br>**클래스 순서**: Bengin cases·Malignant cases·Normal cases<br>**기준 정확도**: 0.9291666666666667<br>per_class_acc는 혼동 행렬의 해당 행 정답 비율과 대응하므로 클래스별 Recall로 읽습니다.<br>저장 JSON은 조건별 결과 기록입니다. 전체 학습을 재현하려면 원영상·가중치·분할 기록이 따로 필요하며 후속 ResNet50 원고의 결과와 구분합니다.<br>**실행 범위**: 결과 기록이며 새 학습을 진행하는 코드가 아닙니다.<br>**재현 입력**: 원영상·모델·분할·학습 기록은 별도로 필요합니다.<br>**연구 구분**: EfficientNetV2-S 하계 결과와 후속 ResNet50 결과를 혼합하지 않습니다.<br>[이 차수 전체 상세](#purpose) · [실행 순서](#usage) · [결과와 해석](#results) · [프로젝트 공통 안내](../../README.md)<br>하계 연구의 방법·논문 보고값은 [연구 1 설명](study-1.md#user-content-reading-level-3)에서 확인합니다. |


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A83.md)


</details>

<details>
<summary><strong>LEVEL 4 · Advanced — 구현·설계·실패 처리</strong></summary>

<a id="reading-level-4"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 4 - Advanced

<a id="semantic-lung-study1-level-4"></a>

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| **목적** | 입력 변환 조건별 정확도·ROC-AUC·클래스별 Recall·혼동 행렬을 보관한 결과 JSON입니다.<br>저장 결과와 그래프 입력을 대조할 수 있습니다. |
| **변경** | 입력 변환의 기존 결과를 보관한 자료입니다.<br>각 조건의 전체 값·혼동행렬과 그래프를 연결합니다. |
| **조건** | **읽기**: JSON 뷰어 또는 Python<br>**조건 수**: 10<br>**클래스 순서**: Bengin cases·Malignant cases·Normal cases<br>**기준 정확도**: 0.9291666666666667 |
| **동작** | 1.<br>JSON에서 조건 키와 sigma 또는 block_size를 확인합니다. |
| **결과** | per_class_acc는 혼동 행렬의 해당 행 정답 비율과 대응하므로 클래스별 Recall로 읽습니다. |

### LEVEL 4 · 하계 연구의 입력 변환과 보고값

**블록 1차·저장된 10 조건 분류 결과**의 범위에서 설명합니다. 입력 준비·변환 또는 셀 수정·계산·저장의 경계를 나누어 읽습니다. 각 설정과 출력의 대응은 이 차수 자료를 기준으로 확인하고 다른 차수의 구현은 관련 링크에서 별도로 살펴봅니다.

| 항목 | 이 차수의 내용 |
| :--- | :--- |
| <a id="layout18-table-16-row-1"></a> **목적** | 이 자료의 기준 정확도는 0.9291666666666667입니다. 블러와 블록의 기준 실행 값은 서로 구분합니다. |
| <a id="layout18-table-16-row-2"></a> **구현** | **조건**: 실제로 저장된 블록 512·256·128·64·32·16·8·4·2·1의 10 조건을 읽습니다.<br>**분류 지표**: acc·roc_auc·per_class_acc를 조건별로 담습니다.<br>**혼동 행렬**: cm과 class_names의 순서를 함께 보며 클래스별 Recall을 확인합니다.<br>**그래프 입력**: 연구 1의 그래프 노트북에서 같은 조건 명·실행의 값을 사용하는지 확인합니다. |
| <a id="layout18-table-16-row-3"></a> **조건·관측과 해석·한계·자료 연결** | **읽기**: JSON 뷰어 또는 Python<br>**조건 수**: 10<br>**클래스 순서**: Bengin cases·Malignant cases·Normal cases<br>**기준 정확도**: 0.9291666666666667<br>per_class_acc는 혼동 행렬의 해당 행 정답 비율과 대응하므로 클래스별 Recall로 읽습니다.<br>저장 JSON은 조건별 결과 기록입니다. 전체 학습을 재현하려면 원영상·가중치·분할 기록이 따로 필요하며 후속 ResNet50 원고의 결과와 구분합니다.<br>**실행 범위**: 결과 기록이며 새 학습을 진행하는 코드가 아닙니다.<br>**재현 입력**: 원영상·모델·분할·학습 기록은 별도로 필요합니다.<br>**연구 구분**: EfficientNetV2-S 하계 결과와 후속 ResNet50 결과를 혼합하지 않습니다.<br>[이 차수 전체 상세](#purpose) · [실행 순서](#usage) · [결과와 해석](#results) · [프로젝트 공통 안내](../../README.md)<br>하계 연구의 방법·논문 보고값은 [연구 1 설명](study-1.md#user-content-reading-level-4)에서 확인합니다. |


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A84.md)


</details>

<details>
<summary><strong>LEVEL 5 · Expert — 근거·프로토콜·한계 검토</strong></summary>

<a id="reading-level-5"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 5 - Expert

<a id="semantic-lung-study1-level-5"></a>

### LEVEL 5 · 하계 연구의 입력 변환과 보고값

**블록 1차·저장된 10 조건 분류 결과**의 범위에서 설명합니다. 코드에 정의된 동작·설정, 저장된 관측값, 재현에 필요한 입력을 구분합니다. 분모·변환 위치·모델 대응과 알려진 한계를 유지하며 다른 차수나 원고의 결과를 이 자료의 실측으로 합치지 않습니다.

| 항목 | 이 차수의 내용 |
| :--- | :--- |
| <a id="layout18-table-21-row-1"></a> **목적** | 이 자료의 기준 정확도는 0.9291666666666667입니다. 블러와 블록의 기준 실행 값은 서로 구분합니다. |
| <a id="layout18-table-21-row-2"></a> **구현** | **조건**: 실제로 저장된 블록 512·256·128·64·32·16·8·4·2·1의 10 조건을 읽습니다.<br>**분류 지표**: acc·roc_auc·per_class_acc를 조건별로 담습니다.<br>**혼동 행렬**: cm과 class_names의 순서를 함께 보며 클래스별 Recall을 확인합니다.<br>**그래프 입력**: 연구 1의 그래프 노트북에서 같은 조건 명·실행의 값을 사용하는지 확인합니다. |
| <a id="layout18-table-21-row-3"></a> **조건·관측과 해석·한계·자료 연결** | **읽기**: JSON 뷰어 또는 Python<br>**조건 수**: 10<br>**클래스 순서**: Bengin cases·Malignant cases·Normal cases<br>**기준 정확도**: 0.9291666666666667<br>per_class_acc는 혼동 행렬의 해당 행 정답 비율과 대응하므로 클래스별 Recall로 읽습니다.<br>저장 JSON은 조건별 결과 기록입니다. 전체 학습을 재현하려면 원영상·가중치·분할 기록이 따로 필요하며 후속 ResNet50 원고의 결과와 구분합니다.<br>**실행 범위**: 결과 기록이며 새 학습을 진행하는 코드가 아닙니다.<br>**재현 입력**: 원영상·모델·분할·학습 기록은 별도로 필요합니다.<br>**연구 구분**: EfficientNetV2-S 하계 결과와 후속 ResNet50 결과를 혼합하지 않습니다.<br>[이 차수 전체 상세](#purpose) · [실행 순서](#usage) · [결과와 해석](#results) · [프로젝트 공통 안내](../../README.md)<br>하계 연구의 방법·논문 보고값은 [연구 1 설명](study-1.md)에서 확인합니다. |


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A85.md)

<!-- reading-levels17:end -->

입력 변환 조건별 정확도·ROC-AUC·클래스별 Recall·혼동 행렬을 보관한 결과 JSON입니다. 저장 결과와 그래프 입력을 대조할 수 있습니다.

분야: 저장된 실험 결과 › 조건별 JSON › 분류 지표와 혼동행렬

[목적](#purpose) · [기능](#features) · [입출력](#flow) · [구성](#files) · [준비](#setup) · [사용법](#usage) · [결과](#results) · [제약](#limits) · [변경](#changes)

<a name="purpose"></a>

<a id="-이-단계에서-하는-일"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 연구 목적

**이 자료의 기준 정확도는 0.9291666666666667입니다.**

블러와 블록의 기준 실행 값은 서로 구분합니다.

<a name="features"></a>

<a id="-주요-기능과-처리-방식"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 방법과 구현

| 구성 | 실제 역할 |
| :---: | :--- |
| **조건** | 실제로 저장된 블록 512·256·128·64·32·16·8·4·2·1의 10 조건을 읽습니다. |
| **분류 지표** | acc·roc_auc·per_class_acc를 조건별로 담습니다. |
| **혼동 행렬** | cm과 class_names의 순서를 함께 보며 클래스별 Recall을 확인합니다. |
| **그래프 입력** | 연구 1의 그래프 노트북에서 같은 조건 명·실행의 값을 사용하는지 확인합니다. |

<a name="flow"></a>

<a id="-입력--처리--출력"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 입력·처리·출력

| 입력 | 처리 | 출력 |
| :---: | :--- | :--- |
| **조건별 JSON** | 필드와 클래스 순서 확인 | 분류 지표 |
| **혼동행렬** | 행별 정답 수와 대각선 비율 확인 | 클래스별 Recall |
| **지표와 조건** | 표·그래프 대응 | 강도별 비교 |

<a name="files"></a>

<a id="-파일과-핵심-처리"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 파일별 역할

| 파일 | 이용 방법 |
| :--- | :--- |
| <a id="layout18-table-24-row-1"></a> [원본자료/블록/1차 실험/블록 1/불록 결과/all_block_results.json](../../%EC%9B%90%EB%B3%B8%EC%9E%90%EB%A3%8C/%EB%B8%94%EB%A1%9D/1%EC%B0%A8%20%EC%8B%A4%ED%97%98/%EB%B8%94%EB%A1%9D%201/%EB%B6%88%EB%A1%9D%20%EA%B2%B0%EA%B3%BC/all_block_results.json) | 조건별 구조화 기록 |
| <a id="layout18-table-24-row-2"></a> [연구 1_하계_EfficientNetV2-S/그래프/Blur_Block_1차_그래프_white.ipynb](../../%EC%97%B0%EA%B5%AC1_%ED%95%98%EA%B3%84_EfficientNetV2-S/%EA%B7%B8%EB%9E%98%ED%94%84/Blur_Block_1%EC%B0%A8_%EA%B7%B8%EB%9E%98%ED%94%84_white.ipynb) | 설정·함수·실행 셀 |


<a id="-함수셀로-찾아가기"></a>

### 관련 함수와 셀

**관련 함수와 셀을 파일별로 정리했습니다.**

실행 전 설정과 호출 순서, 출력 경로를 확인하세요.

| 파일 | 핵심 정의 |
| :--- | :--- |
| <a id="layout18-table-25-row-1"></a> [연구 1_하계_EfficientNetV2-S/그래프/Blur_Block_1차_그래프_white.ipynb](../../%EC%97%B0%EA%B5%AC1_%ED%95%98%EA%B3%84_EfficientNetV2-S/%EA%B7%B8%EB%9E%98%ED%94%84/Blur_Block_1%EC%B0%A8_%EA%B7%B8%EB%9E%98%ED%94%84_white.ipynb) | 셀 0: `acc_color` · `draw_cm`<br>셀 1: `block_label` · `acc_color` |


<a name="setup"></a>

<a id="️-환경과-설정"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 실행 환경과 설정

| 항목 | 조건·기본값 |
| :---: | :--- |
| **읽기** | JSON 뷰어 또는 Python |
| **조건 수** | 10 |
| **클래스 순서** | Bengin cases·Malignant cases·Normal cases |
| **기준 정확도** | 0.9291666666666667 |

<a name="usage"></a>

<a id="-읽고-활용하는-순서"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 원고 읽기

1.

JSON에서 조건 키와 sigma 또는 block_size를 확인합니다.
2. acc·roc_auc와 클래스별 값의 단위를 구분합니다.
3. cm의 행·열 순서를 class_names에 맞춰 읽습니다.
4. 그래프·논문과 비교할 때 저장 실행·조건·반올림을 함께 확인합니다.

<a name="results"></a>

<a id="-결과를-읽는-방법"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 결과와 해석

per_class_acc는 혼동 행렬의 해당 행 정답 비율과 대응하므로 클래스별 Recall로 읽습니다.

저장 JSON은 조건별 결과 기록입니다. 전체 학습을 재현하려면 원영상·가중치·분할 기록이 따로 필요하며 후속 ResNet50 원고의 결과와 구분합니다.

<a name="limits"></a>

<a id="️-알려진-제약과-확인-지점"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 제약과 확인 사항

| 상황 | 확인할 내용 |
| :---: | :--- |
| **실행 범위** | 결과 기록이며 새 학습을 진행하는 코드가 아닙니다. |
| **재현 입력** | 원영상·모델·분할·학습 기록은 별도로 필요합니다. |
| **연구 구분** | EfficientNetV2-S 하계 결과와 후속 ResNet50 결과를 혼합하지 않습니다. |

<a name="changes"></a>

<a id="-이전-단계와의-변화"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 직전 단계와 비교

**입력 변환의 기존 결과를 보관한 자료입니다.**

각 조건의 전체 값·혼동행렬과 그래프를 연결합니다.

[직전 단계 전체 비교·구성](../revision-diffs/experiment-original-block.diff) · [전체 파일 크기·해시](../revision-manifests/experiment-original-block.json)

<details>
<summary><strong>이 단계의 파일 기록과 전체 해시</strong></summary>

아래 내용는 해당 단계가 기록될 당시의 파일 정보입니다. 현재 첨부는 [프로젝트 자료 안내](../PAPERS.md)에서 확인할 수 있습니다.

| 파일 | 종류 | 바이트 | SHA-256 |
| :--- | :--- | ---: | :--- |
| <a id="layout18-table-28-row-1"></a> [원본자료/블록/1차 실험/블록 1/불록 결과/all_block_results.json](../../%EC%9B%90%EB%B3%B8%EC%9E%90%EB%A3%8C/%EB%B8%94%EB%A1%9D/1%EC%B0%A8%20%EC%8B%A4%ED%97%98/%EB%B8%94%EB%A1%9D%201/%EB%B6%88%EB%A1%9D%20%EA%B2%B0%EA%B3%BC/all_block_results.json) | .json | 5040 | `a85dd325d928a5e3ae116c6d8d5ca0d06b90e632313b28ca694d81fa80cb9801` |


</details>

---

[프로젝트](../../README.md) · [전체 차수](../REVISION_INDEX.md) · [자료 폴더](../../%EC%9B%90%EB%B3%B8%EC%9E%90%EB%A3%8C/%EB%B8%94%EB%A1%9D/1%EC%B0%A8%20%EC%8B%A4%ED%97%98/%EB%B8%94%EB%A1%9D%201/%EB%B6%88%EB%A1%9D%20%EA%B2%B0%EA%B3%BC)

</details>

