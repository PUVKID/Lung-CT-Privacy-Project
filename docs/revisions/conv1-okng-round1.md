<!-- ky-reader:start -->
<p align="center"><a href="../../README.md"><img src="../../assets/ky/mark.svg" alt="Home" width="24"/></a> &nbsp; <a href="conv1-okng-round1.md">한국어</a> &nbsp; · &nbsp; <a href="../../en/README.md">English overview</a> &nbsp; · &nbsp; <a href="https://puvkid.github.io/PUVKID/?lang=ko#project=Lung-CT-Privacy-Project&amp;view=doc&amp;file=docs%2Frevisions%2Fconv1-okng-round1.md"><strong>웹에서 보기 ↗</strong></a></p>
<p align="center"><a href="#reading-level-1"><img src="../../assets/ky/l1.svg" alt="Level 1 · Beginner" width="16%"/></a> <a href="#reading-level-2"><img src="../../assets/ky/l2.svg" alt="Level 2 · Explorer" width="16%"/></a> <a href="#reading-level-3"><img src="../../assets/ky/l3.svg" alt="Level 3 · Practitioner" width="16%"/></a> <a href="#reading-level-4"><img src="../../assets/ky/l4.svg" alt="Level 4 · Advanced" width="16%"/></a> <a href="#reading-level-5"><img src="../../assets/ky/l5.svg" alt="Level 5 · Expert" width="16%"/></a></p>
<p align="center"><img src="../../assets/ky/rule.svg" alt="" width="560"/></p>
<!-- ky-reader:end -->

<a id="-conv1-블러-okng-실험-1차"></a>

# Conv1 블러 OK/NG 실험 1차

<!-- reading-levels17:start -->
읽기 수준 · [LEVEL 1](#user-content-reading-level-1) · [LEVEL 2](#user-content-reading-level-2) · [LEVEL 3](#user-content-reading-level-3) · [LEVEL 4](#user-content-reading-level-4) · [LEVEL 5](#user-content-reading-level-5)

<details open>
<summary><strong>LEVEL 1 · Beginner — 목적과 동작부터</strong></summary>

<a id="reading-level-1"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 1 - Beginner

<a id="semantic-lung-conv1-level-1"></a>

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| **목적** | 양성·정상을 OK, 악성을 NG로 묶어 고정 첫 합성곱 특징에 블러를 적용한 뒤 Cloud 분류기를 학습합니다.<br>학습 표본은 원본 분할 이후에만 온라인 증강으로 클래스당 매 epoch 5,000개를 구성합니다. |
| **변경** | Conv1 블러 OK/NG의 첫 로컬 예비 실험 공개입니다.<br>이전 입력 블러·블록 원고와 혼합하지 않습니다. |
| **조건** | 양성·정상을 OK, 악성을 NG로 묶어 고정 첫 합성곱 특징에 블러를 적용한 뒤 Cloud 분류기를 학습합니다.<br>학습 표본은 원본 분할 이후에만 온라인 증강으로 클래스당 매 epoch 5,000개를 구성합니다. |
| **동작** | 원본을 먼저 분할하고 학습에만 온라인 증강을 적용하며 첫 합성곱 특징에 블러를 적용합니다.<br>기존 실행 명령과 설정은 아래 전체 상세에서 확인합니다. |
| **결과** | Windows·Python 3.12·RTX 4090 환경에서 단위/통합 검사 33개가 통과했습니다.<br>실제 제품 reader와 writer의 동시 500회 교체에서 읽기 오류와 부분 JSON이 없었습니다.<br>BF16 512 픽셀 사전 학습 모델의 연속 배치와 검증 연결을 확인했습니다.<br>이는 전체 10 조건 학습 완료나 환자 단위 성능 검증이 아닙니다. |

### LEVEL 1 · Conv1 실험의 분할·수치·공개 차수

**사진에서 선과 무늬를 찾아 흐리게 한 뒤 OK·NG 두 범주로 나누는 첫 실험입니다.**

같은 원본을 변형해 여러 번 보는 학습과 서로 다른 원본 수를 구분합니다.

| 조건·자료 | 이 차수의 내용 |
| :---: | :--- |
| <a id="layout18-table-1-row-1"></a> **분류와 표본** | **OK = 양성 + 정상, NG = 악성**입니다.<br>원본 분할 후 학습에만 온라인 증강을 적용하여 클래스당 매 epoch 5,000개를 구성합니다. 서로 다른 원본 사진 5,000장을 뜻하지 않습니다. |
| <a id="layout18-table-1-row-2"></a> **차수 범위** | **Conv1 블러 OK/NG의 첫 차수**입니다.<br>직전 동일 실험 차수는 없으며 상위 프로젝트의 이전 자료와 원고는 별도로 보존합니다. |
| <a id="layout18-table-1-row-3"></a> **구현과 한계** | 고정 첫 합성곱 특징에 블러를 적용하고 Cloud 분류기를 학습합니다.<br>Windows CUDA의 torchvision ResNet50 V1.5 구현이며 첨부 TensorFlow 노트북과 가중치·전처리·stride가 다릅니다. 환자 ID가 없어 영상 중복 그룹 단위 예비실험입니다. |
| <a id="layout18-table-1-row-4"></a> **당시 구현 검사** | **단위/통합 검사 33개**와 실제 reader/writer 동시 500회 교체를 확인했습니다.<br>BF16 512픽셀 사전 학습 모델의 연속 배치·검증 연결 기록이며 전체 10조건 학습 완료나 환자 단위 성능 검증은 아닙니다. |
| <a id="layout18-table-1-row-5"></a> **공개와 연결** | 학습·분할·증강·블러 코드, 검사, 로컬 대시보드와 글꼴·라이선스를 공개합니다.<br>의료 영상·영상별 목록·가중치·로그·개인 지침·접속 정보는 제외합니다. 전체 차수와 공통 안내는 [프로젝트 첫 화면](../../README.md)에서 확인합니다. |


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A81.md)


</details>

<details>
<summary><strong>LEVEL 2 · Explorer — 구성과 연결 원리</strong></summary>

<a id="reading-level-2"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 2 - Explorer

<a id="semantic-lung-conv1-level-2"></a>

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| **목적** | 양성·정상을 OK, 악성을 NG로 묶어 고정 첫 합성곱 특징에 블러를 적용한 뒤 Cloud 분류기를 학습합니다.<br>학습 표본은 원본 분할 이후에만 온라인 증강으로 클래스당 매 epoch 5,000개를 구성합니다. |
| **변경** | Conv1 블러 OK/NG의 첫 로컬 예비 실험 공개입니다.<br>이전 입력 블러·블록 원고와 혼합하지 않습니다. |
| **조건** | 양성·정상을 OK, 악성을 NG로 묶어 고정 첫 합성곱 특징에 블러를 적용한 뒤 Cloud 분류기를 학습합니다.<br>학습 표본은 원본 분할 이후에만 온라인 증강으로 클래스당 매 epoch 5,000개를 구성합니다. |
| **동작** | 원본을 먼저 분할하고 학습에만 온라인 증강을 적용하며 첫 합성곱 특징에 블러를 적용합니다.<br>기존 실행 명령과 설정은 아래 전체 상세에서 확인합니다. |
| **결과** | Windows·Python 3.12·RTX 4090 환경에서 단위/통합 검사 33개가 통과했습니다.<br>실제 제품 reader와 writer의 동시 500회 교체에서 읽기 오류와 부분 JSON이 없었습니다.<br>BF16 512 픽셀 사전 학습 모델의 연속 배치와 검증 연결을 확인했습니다.<br>이는 전체 10 조건 학습 완료나 환자 단위 성능 검증이 아닙니다. |

### LEVEL 2 · Conv1 실험의 분할·수치·공개 차수

**원본 분할 → 학습 전용 증강 → 고정 첫 합성곱 특징 블러 → Cloud 분류 순서입니다.**

이 차수의 실행 연결 검사와 전체 학습 성능은 서로 다른 근거입니다.

| 조건·자료 | 이 차수의 내용 |
| :---: | :--- |
| <a id="layout18-table-2-row-1"></a> **분류와 표본** | **OK = 양성 + 정상, NG = 악성**입니다.<br>원본 분할 후 학습에만 온라인 증강을 적용하여 클래스당 매 epoch 5,000개를 구성합니다. 서로 다른 원본 사진 5,000장을 뜻하지 않습니다. |
| <a id="layout18-table-2-row-2"></a> **차수 범위** | **Conv1 블러 OK/NG의 첫 차수**입니다.<br>직전 동일 실험 차수는 없으며 상위 프로젝트의 이전 자료와 원고는 별도로 보존합니다. |
| <a id="layout18-table-2-row-3"></a> **구현과 한계** | 고정 첫 합성곱 특징에 블러를 적용하고 Cloud 분류기를 학습합니다.<br>Windows CUDA의 torchvision ResNet50 V1.5 구현이며 첨부 TensorFlow 노트북과 가중치·전처리·stride가 다릅니다. 환자 ID가 없어 영상 중복 그룹 단위 예비실험입니다. |
| <a id="layout18-table-2-row-4"></a> **당시 구현 검사** | **단위/통합 검사 33개**와 실제 reader/writer 동시 500회 교체를 확인했습니다.<br>BF16 512픽셀 사전 학습 모델의 연속 배치·검증 연결 기록이며 전체 10조건 학습 완료나 환자 단위 성능 검증은 아닙니다. |
| <a id="layout18-table-2-row-5"></a> **공개와 연결** | 학습·분할·증강·블러 코드, 검사, 로컬 대시보드와 글꼴·라이선스를 공개합니다.<br>의료 영상·영상별 목록·가중치·로그·개인 지침·접속 정보는 제외합니다. 전체 차수와 공통 안내는 [프로젝트 첫 화면](../../README.md)에서 확인합니다. |


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A82.md)


</details>

<details>
<summary><strong>LEVEL 3 · Practitioner — 준비·실행·결과 확인</strong></summary>

<a id="reading-level-3"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 3 - Practitioner

<a id="semantic-lung-conv1-level-3"></a>

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| **목적** | 양성·정상을 OK, 악성을 NG로 묶어 고정 첫 합성곱 특징에 블러를 적용한 뒤 Cloud 분류기를 학습합니다.<br>학습 표본은 원본 분할 이후에만 온라인 증강으로 클래스당 매 epoch 5,000개를 구성합니다. |
| **변경** | Conv1 블러 OK/NG의 첫 로컬 예비 실험 공개입니다.<br>이전 입력 블러·블록 원고와 혼합하지 않습니다. |
| **조건** | 양성·정상을 OK, 악성을 NG로 묶어 고정 첫 합성곱 특징에 블러를 적용한 뒤 Cloud 분류기를 학습합니다.<br>학습 표본은 원본 분할 이후에만 온라인 증강으로 클래스당 매 epoch 5,000개를 구성합니다. |
| **동작** | 원본을 먼저 분할하고 학습에만 온라인 증강을 적용하며 첫 합성곱 특징에 블러를 적용합니다.<br>기존 실행 명령과 설정은 아래 전체 상세에서 확인합니다. |
| **결과** | Windows·Python 3.12·RTX 4090 환경에서 단위/통합 검사 33개가 통과했습니다.<br>실제 제품 reader와 writer의 동시 500회 교체에서 읽기 오류와 부분 JSON이 없었습니다.<br>BF16 512 픽셀 사전 학습 모델의 연속 배치와 검증 연결을 확인했습니다.<br>이는 전체 10 조건 학습 완료나 환자 단위 성능 검증이 아닙니다. |

### LEVEL 3 · Conv1 실험의 분할·수치·공개 차수

자신의 입력 경로를 config.example.json에 준비하고 아래 전체 상세의 실행 방법을 따릅니다. 33개 검사는 당시 구현 검사이며 새 학습 결과가 아닙니다.

| 조건·자료 | 이 차수의 내용 |
| :---: | :--- |
| <a id="layout18-table-3-row-1"></a> **분류와 표본** | **OK = 양성 + 정상, NG = 악성**입니다.<br>원본 분할 후 학습에만 온라인 증강을 적용하여 클래스당 매 epoch 5,000개를 구성합니다. 서로 다른 원본 사진 5,000장을 뜻하지 않습니다. |
| <a id="layout18-table-3-row-2"></a> **차수 범위** | **Conv1 블러 OK/NG의 첫 차수**입니다.<br>직전 동일 실험 차수는 없으며 상위 프로젝트의 이전 자료와 원고는 별도로 보존합니다. |
| <a id="layout18-table-3-row-3"></a> **구현과 한계** | 고정 첫 합성곱 특징에 블러를 적용하고 Cloud 분류기를 학습합니다.<br>Windows CUDA의 torchvision ResNet50 V1.5 구현이며 첨부 TensorFlow 노트북과 가중치·전처리·stride가 다릅니다. 환자 ID가 없어 영상 중복 그룹 단위 예비실험입니다. |
| <a id="layout18-table-3-row-4"></a> **당시 구현 검사** | **단위/통합 검사 33개**와 실제 reader/writer 동시 500회 교체를 확인했습니다.<br>BF16 512픽셀 사전 학습 모델의 연속 배치·검증 연결 기록이며 전체 10조건 학습 완료나 환자 단위 성능 검증은 아닙니다. |
| <a id="layout18-table-3-row-5"></a> **공개와 연결** | 학습·분할·증강·블러 코드, 검사, 로컬 대시보드와 글꼴·라이선스를 공개합니다.<br>의료 영상·영상별 목록·가중치·로그·개인 지침·접속 정보는 제외합니다. 전체 차수와 공통 안내는 [프로젝트 첫 화면](../../README.md)에서 확인합니다. |


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A83.md)


</details>

<details>
<summary><strong>LEVEL 4 · Advanced — 구현·설계·실패 처리</strong></summary>

<a id="reading-level-4"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 4 - Advanced

<a id="semantic-lung-conv1-level-4"></a>

| 항목 | 이 차수의 내용 |
| :---: | :--- |
| **목적** | 양성·정상을 OK, 악성을 NG로 묶어 고정 첫 합성곱 특징에 블러를 적용한 뒤 Cloud 분류기를 학습합니다.<br>학습 표본은 원본 분할 이후에만 온라인 증강으로 클래스당 매 epoch 5,000개를 구성합니다. |
| **변경** | Conv1 블러 OK/NG의 첫 로컬 예비 실험 공개입니다.<br>이전 입력 블러·블록 원고와 혼합하지 않습니다. |
| **조건** | 양성·정상을 OK, 악성을 NG로 묶어 고정 첫 합성곱 특징에 블러를 적용한 뒤 Cloud 분류기를 학습합니다.<br>학습 표본은 원본 분할 이후에만 온라인 증강으로 클래스당 매 epoch 5,000개를 구성합니다. |
| **동작** | 원본을 먼저 분할하고 학습에만 온라인 증강을 적용하며 첫 합성곱 특징에 블러를 적용합니다.<br>기존 실행 명령과 설정은 아래 전체 상세에서 확인합니다. |
| **결과** | Windows·Python 3.12·RTX 4090 환경에서 단위/통합 검사 33개가 통과했습니다.<br>실제 제품 reader와 writer의 동시 500회 교체에서 읽기 오류와 부분 JSON이 없었습니다.<br>BF16 512 픽셀 사전 학습 모델의 연속 배치와 검증 연결을 확인했습니다.<br>이는 전체 10 조건 학습 완료나 환자 단위 성능 검증이 아닙니다. |

### LEVEL 4 · Conv1 실험의 분할·수치·공개 차수

**첨부 TensorFlow 노트북과 Windows CUDA 구현의 가중치·전처리·stride 차이를 확인합니다.**

이 차수에서 환자 7-fold나 복원 공격을 수행했다는 뜻은 아닙니다.

| 조건·자료 | 이 차수의 내용 |
| :---: | :--- |
| <a id="layout18-table-4-row-1"></a> **분류와 표본** | **OK = 양성 + 정상, NG = 악성**입니다.<br>원본 분할 후 학습에만 온라인 증강을 적용하여 클래스당 매 epoch 5,000개를 구성합니다. 서로 다른 원본 사진 5,000장을 뜻하지 않습니다. |
| <a id="layout18-table-4-row-2"></a> **차수 범위** | **Conv1 블러 OK/NG의 첫 차수**입니다.<br>직전 동일 실험 차수는 없으며 상위 프로젝트의 이전 자료와 원고는 별도로 보존합니다. |
| <a id="layout18-table-4-row-3"></a> **구현과 한계** | 고정 첫 합성곱 특징에 블러를 적용하고 Cloud 분류기를 학습합니다.<br>Windows CUDA의 torchvision ResNet50 V1.5 구현이며 첨부 TensorFlow 노트북과 가중치·전처리·stride가 다릅니다. 환자 ID가 없어 영상 중복 그룹 단위 예비실험입니다. |
| <a id="layout18-table-4-row-4"></a> **당시 구현 검사** | **단위/통합 검사 33개**와 실제 reader/writer 동시 500회 교체를 확인했습니다.<br>BF16 512픽셀 사전 학습 모델의 연속 배치·검증 연결 기록이며 전체 10조건 학습 완료나 환자 단위 성능 검증은 아닙니다. |
| <a id="layout18-table-4-row-5"></a> **공개와 연결** | 학습·분할·증강·블러 코드, 검사, 로컬 대시보드와 글꼴·라이선스를 공개합니다.<br>의료 영상·영상별 목록·가중치·로그·개인 지침·접속 정보는 제외합니다. 전체 차수와 공통 안내는 [프로젝트 첫 화면](../../README.md)에서 확인합니다. |


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A84.md)


</details>

<details>
<summary><strong>LEVEL 5 · Expert — 근거·프로토콜·한계 검토</strong></summary>

<a id="reading-level-5"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 5 - Expert

<a id="semantic-lung-conv1-level-5"></a>

| 항목 | 원문 내용 |
| :--- | :--- |
| **Conv1 실험의 분할·수치·공개 차수** | 원본 환자 식별과 촬영 출처가 없다는 제약을 유지합니다.<br>유사 그룹은 환자 독립 분할의 대체물이 아니며 온라인 증강 표본을 독립 분모로 세지 않습니다.<br>CPU 검사·GPU 배치 연결·장시간 10 조건 학습 완료를 각각 구분하고 공개에 제외된 의료 자료를 문서 검증용으로 추가하지 않습니다. |
| **검증** | Windows·Python 3.12·RTX 4090 환경에서 단위/통합 검사 33개가 통과했습니다.<br>실제 제품 reader와 writer의 동시 500회 교체에서 읽기 오류와 부분 JSON이 없었습니다.<br>BF16 512 픽셀 사전 학습 모델의 연속 배치와 검증 연결을 확인했습니다.<br>이는 전체 10 조건 학습 완료나 환자 단위 성능 검증이 아닙니다. |
| **추가 바이너리** | Conv1 블러 OK-NG 실험/1차/web/fonts/NanumGothic-Bold.ttf |

### LEVEL 5 · Conv1 실험의 분할·수치·공개 차수

**환자 식별자 부재와 영상 중복 그룹 분할의 한계를 유지합니다.**

온라인 증강 표본을 독립 분모로 세지 않으며 배치 연결·전체 10조건 학습 완료·환자 독립 검증을 구분합니다.

| 조건·자료 | 이 차수의 내용 |
| :---: | :--- |
| <a id="layout18-table-5-row-1"></a> **분류와 표본** | **OK = 양성 + 정상, NG = 악성**입니다.<br>원본 분할 후 학습에만 온라인 증강을 적용하여 클래스당 매 epoch 5,000개를 구성합니다. 서로 다른 원본 사진 5,000장을 뜻하지 않습니다. |
| <a id="layout18-table-5-row-2"></a> **차수 범위** | **Conv1 블러 OK/NG의 첫 차수**입니다.<br>직전 동일 실험 차수는 없으며 상위 프로젝트의 이전 자료와 원고는 별도로 보존합니다. |
| <a id="layout18-table-5-row-3"></a> **구현과 한계** | 고정 첫 합성곱 특징에 블러를 적용하고 Cloud 분류기를 학습합니다.<br>Windows CUDA의 torchvision ResNet50 V1.5 구현이며 첨부 TensorFlow 노트북과 가중치·전처리·stride가 다릅니다. 환자 ID가 없어 영상 중복 그룹 단위 예비실험입니다. |
| <a id="layout18-table-5-row-4"></a> **당시 구현 검사** | **단위/통합 검사 33개**와 실제 reader/writer 동시 500회 교체를 확인했습니다.<br>BF16 512픽셀 사전 학습 모델의 연속 배치·검증 연결 기록이며 전체 10조건 학습 완료나 환자 단위 성능 검증은 아닙니다. |
| <a id="layout18-table-5-row-5"></a> **공개와 연결** | 학습·분할·증강·블러 코드, 검사, 로컬 대시보드와 글꼴·라이선스를 공개합니다.<br>의료 영상·영상별 목록·가중치·로그·개인 지침·접속 정보는 제외합니다. 전체 차수와 공통 안내는 [프로젝트 첫 화면](../../README.md)에서 확인합니다. |


[동일 수준 프로젝트 안내](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A85.md)

<!-- reading-levels17:end -->

양성·정상을 OK, 악성을 NG로 묶어 고정 첫 합성곱 특징에 블러를 적용한 뒤 Cloud 분류기를 학습합니다. 학습 표본은 원본 분할 이후에만 온라인 증강으로 클래스당 매 epoch 5,000개를 구성합니다.

환자 식별자가 없어 영상 중복 그룹 단위 예비실험이며 환자 독립성이 검증되지 않았습니다.

TensorFlow 첨부 노트북을 참고하여 Windows CUDA 환경의 torchvision ResNet50 V1.5로 구현했습니다.

가중치·전처리·stride가 달라 원본 수치 재현이 아닙니다. 7-fold CV, 고정 모델 평가, 원본 영상 매칭 및 복원 공격은 이번 실행 범위에 포함되지 않습니다.

학습 완료나 성능 수치를 사전에 주장하지 않습니다.

이 실험 묶음의 첫 차수이므로 직전 동일 실험 차수는 없습니다. 상위 프로젝트의 1~4차 및 이전 특징 블러 실험은 보존합니다. 기존 원고는 변경하지 않았고 이번 묶음에 새 논문 원고는 없습니다.

추가 파일은 학습·분할·증강·블러 코드, 단위 검사, 실시간 로컬 대시보드, 글꼴·라이선스 및 재실행 문서입니다. 기존 기능 파일 삭제는 없습니다. 전체 추가 텍스트는 비교 파일에, 바이너리는 크기·SHA-256으로 남깁니다.

비교 파일 자신은 재귀 비교에서 제외합니다.

의료 영상·영상별 manifest·가중치·학습 로그·개인 지침·접속 정보·원본 첨부 노트북은 공개하지 않습니다. 이미지 원본은 별도 준비하고 config.example.json을 복사해 경로를 지정합니다.

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 검증

Windows·Python 3.12·RTX 4090 환경에서 단위/통합 검사 33개가 통과했습니다.

실제 제품 reader와 writer의 동시 500회 교체에서 읽기 오류와 부분 JSON이 없었습니다.

BF16 512 픽셀 사전 학습 모델의 연속 배치와 검증 연결을 확인했습니다.

이는 전체 10 조건 학습 완료나 환자 단위 성능 검증이 아닙니다.

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 추가 바이너리

| 경로 | 바이트 | SHA-256 |
| :--- | ---: | :--- |
| <a id="layout18-table-6-row-1"></a> Conv1 블러 OK-NG 실험/1차/web/fonts/NanumGothic-Bold.ttf | 2073868 | f96298f9fb18e364d2370f4c3ce948ac67a2b61af992d7234bc15c42b033c674 |

</details>

