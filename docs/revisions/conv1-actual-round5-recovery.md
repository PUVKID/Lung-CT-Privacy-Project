<!-- ky-reader:start -->
<p align="center"><a href="../../README.md"><img src="../../assets/ky/mark.svg" alt="Home" width="24"/></a> &nbsp; <a href="conv1-actual-round5-recovery.md">한국어</a> &nbsp; · &nbsp; <a href="../../en/README.md">English overview</a> &nbsp; · &nbsp; <a href="https://puvkid.github.io/PUVKID/?lang=ko#project=Lung-CT-Privacy-Project&amp;view=doc&amp;file=docs%2Frevisions%2Fconv1-actual-round5-recovery.md"><strong>웹에서 보기 ↗</strong></a></p>
<p align="center"><a href="#reading-level-1"><img src="../../assets/ky/l1.svg" alt="Level 1 · Beginner" width="16%"/></a> <a href="#reading-level-2"><img src="../../assets/ky/l2.svg" alt="Level 2 · Explorer" width="16%"/></a> <a href="#reading-level-3"><img src="../../assets/ky/l3.svg" alt="Level 3 · Practitioner" width="16%"/></a> <a href="#reading-level-4"><img src="../../assets/ky/l4.svg" alt="Level 4 · Advanced" width="16%"/></a> <a href="#reading-level-5"><img src="../../assets/ky/l5.svg" alt="Level 5 · Expert" width="16%"/></a></p>
<p align="center"><img src="../../assets/ky/rule.svg" alt="" width="560"/></p>
<!-- ky-reader:end -->

# 실제 5차·기존 학습 상태의 보존과 복구

[LEVEL 1 - Beginner](#user-content-reading-level-1) · [LEVEL 2 - Explorer](#user-content-reading-level-2) · [LEVEL 3 - Practitioner](#user-content-reading-level-3) · [LEVEL 4 - Advanced](#user-content-reading-level-4) · [LEVEL 5 - Expert](#user-content-reading-level-5)

실제 실험 차수와 기존 공개 코드 번호를 구분합니다. [프로젝트 첫 화면](../../README.md) · [실제 자료](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/%EC%8B%A4%EC%A0%9C5%EC%B0%A8_%ED%95%99%EC%8A%B5%EB%B3%B5%EA%B5%AC) · [직전 전체 비교](../revision-diffs/conv1-actual-round5-recovery.md)

<details open>
<summary><strong>LEVEL 1 · Beginner — 목적과 동작부터</strong></summary>

<a id="reading-level-1"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 1 - Beginner

실제 5차는 끊긴 학습을 이어 가는 복구 차수입니다. 기존 공개 폴더 `5차`는 실제 4차의 코드였으므로, 이 복구 자료는 `실제5차_학습복구`에 따로 둡니다.

| 단계 | 무엇을 확인하나요? | 결과 |
| :---: | :--- | :--- |
| **보존** | 원본·분할·설정·체크포인트와 결과를 먼저 고정 | 기존 결과를 새 성능으로 만들지 않음 |
| **변환** | 자료 위치와 실행 ID, 연결 SHA만 명시적으로 변환 | 학습 tensor·optimizer·scheduler·RNG 유지 |
| **재개** | 마지막 완료 회차 다음 회차의 처음부터 | 미완료 배치의 중간 진행을 정확히 복원한다고 주장하지 않음 |
| **관찰용 종료** | 종료 전에는 prefix 파일이 없는 상태도 허용 | 종료·SHA·파일 존재가 모순되면 거부 |

모델 파일에는 배운 숫자뿐 아니라 다음 학습을 이어 갈 상태가 들어 있습니다.

옮긴 파일이 같은지 해시로 확인한 뒤 완료한 강도는 건너뛰고 남은 회차를 이어 갑니다.

가짜 결과나 없는 prefix를 만들어 채우지 않습니다.

당시 재개 지점과 현재 전체 완료 여부는 다릅니다.

이 공개 사본에는 실제 복구 파일이나 경로 목록이 없습니다.

환자 ID가 없어 **영상 단위 예비실험**입니다. 같은 환자의 다른 영상이 분할 양쪽에 남았는지 확인할 수 없고 임상 일반화·환자 독립성·프라이버시 달성을 주장하지 않습니다.

클래스당 5,000개는 매 회차 반복·온라인 증강 표본이며 독립 원본 5,000장이 아닙니다.


### LEVEL 1 · 보존한 전체 강도의 결과

| σ | 시험 정답 수 | 정확도 |
| ---: | ---: | ---: |
| 0 | 164/164장 | 100.0% |
| 1 | 164/164장 | 100.0% |
| 2 | 164/164장 | 100.0% |
| 4 | 164/164장 | 100.0% |
| 8 | 162/164장 | 98.8% |
| 16 | 160/164장 | 97.6% |
| 32 | 159/164장 | 97.0% |
| 64 | 131/164장 | 79.9% |
| 128 | 102/164장 | 62.2% |
| 256 | 88/164장 | 53.7% |

모든 강도를 100회 학습한 뒤 **각 강도의 최저 검증 원시 손실 모델**을 골랐습니다.

선정 회차는 각각 78·30·40·59·39·30·11·4·7·1회로,100번째 가중치만 평가했다는 뜻이 아닙니다.

이 표는 기존 5차의 완료 결과이며 복구 시점의 부분 진행과 새 7차 성능을 구분합니다. [원비율·AUC·혼동행렬·선정 회차](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/%EC%8B%A4%EC%A0%9C5%EC%B0%A8_%ED%95%99%EC%8A%B5%EB%B3%B5%EA%B5%AC/%EA%B2%B0%EA%B3%BC/%EA%B0%95%EB%8F%84%EB%B3%84_%EC%A0%84%EC%B2%B410%EC%A1%B0%EA%B1%B4_%EC%A7%91%EA%B3%84.json)를 함께 확인합니다.

[같은 수준 프로젝트](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A81.md) · [직전 차수](conv1-okng-round5.md#user-content-reading-level-1) · [자료 폴더](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/%EC%8B%A4%EC%A0%9C5%EC%B0%A8_%ED%95%99%EC%8A%B5%EB%B3%B5%EA%B5%AC) · [전체 비교](../revision-diffs/conv1-actual-round5-recovery.md)


</details>

<details>
<summary><strong>LEVEL 2 · Explorer — 구성과 연결 원리</strong></summary>

<a id="reading-level-2"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 2 - Explorer

**복구는 새 실험 설계가 아니라 저장 위치·실행 계보를 함께 옮기는 과정입니다.**

강도별로 따로 학습하는 기존 프로토콜을 유지합니다.

| 조건 | 실제 설정 | 해석 |
| :---: | :--- | :--- |
| **자료** | 원본 1,097장, train769/validation164/test164 | 원본을 분할한 뒤 학습에만 온라인 증강 |
| **분류** | OK =양성 + 정상, NG =악성 | 원본 폴더 라벨이며 환자·기관 ID가 아님 |
| **모델** | torchvision ResNet50 V1.5, conv1·모든 BN 고정 | layer4 비BN와 head 학습 |
| **표본·정밀도** | 클래스당 5,000, batch8, 512×512, BF16 학습·FP32 평가 | 평가 손실은 FP64 안정 계산 |
| **선택** | 검증 손실 기준 | 시험 수치로 모델·σ·임계값 선택 없음 |

자료 내용·라벨·분할과 과학 조건은 유지하고 위치가 바뀐 경로 및 파생 식별자를 새 실행으로 연결합니다.

최초 가져 오기 검사는 당시 파일 SHA를 고정하고, 재개 후 달라지는 last/history는 진행 검증으로 구분합니다.

관찰용 종료 전에는 stop/best0·SHA 없음·prefix 없음이 함께 정상이어야하고, 종료 뒤에는 실제 prefix와 연결 SHA를 확인합니다.

환자 ID가 없어 **영상 단위 예비실험**입니다. 같은 환자의 다른 영상이 분할 양쪽에 남았는지 확인할 수 없고 임상 일반화·환자 독립성·프라이버시 달성을 주장하지 않습니다.

클래스당 5,000개는 매 회차 반복·온라인 증강 표본이며 독립 원본 5,000장이 아닙니다.


### LEVEL 2 · 보존한 전체 강도의 결과

| σ | 시험 정답 수 | 정확도 |
| ---: | ---: | ---: |
| 0 | 164/164장 | 100.0% |
| 1 | 164/164장 | 100.0% |
| 2 | 164/164장 | 100.0% |
| 4 | 164/164장 | 100.0% |
| 8 | 162/164장 | 98.8% |
| 16 | 160/164장 | 97.6% |
| 32 | 159/164장 | 97.0% |
| 64 | 131/164장 | 79.9% |
| 128 | 102/164장 | 62.2% |
| 256 | 88/164장 | 53.7% |

모든 강도를 100회 학습한 뒤 **각 강도의 최저 검증 원시 손실 모델**을 골랐습니다.

선정 회차는 각각 78·30·40·59·39·30·11·4·7·1회로,100번째 가중치만 평가했다는 뜻이 아닙니다.

이 표는 기존 5차의 완료 결과이며 복구 시점의 부분 진행과 새 7차 성능을 구분합니다. [원비율·AUC·혼동행렬·선정 회차](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/%EC%8B%A4%EC%A0%9C5%EC%B0%A8_%ED%95%99%EC%8A%B5%EB%B3%B5%EA%B5%AC/%EA%B2%B0%EA%B3%BC/%EA%B0%95%EB%8F%84%EB%B3%84_%EC%A0%84%EC%B2%B410%EC%A1%B0%EA%B1%B4_%EC%A7%91%EA%B3%84.json)를 함께 확인합니다.

[같은 수준 프로젝트](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A82.md) · [직전 차수](conv1-okng-round5.md#user-content-reading-level-2) · [자료 폴더](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/%EC%8B%A4%EC%A0%9C5%EC%B0%A8_%ED%95%99%EC%8A%B5%EB%B3%B5%EA%B5%AC) · [전체 비교](../revision-diffs/conv1-actual-round5-recovery.md)


</details>

<details>
<summary><strong>LEVEL 3 · Practitioner — 준비·실행·결과 확인</strong></summary>

<a id="reading-level-3"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 3 - Practitioner

**자신의 원본과 고정 기준을 준비한 뒤 configure→import→verify→감독 실행 순서로 사용합니다.**

공개 예제를 기존 비공개 학습에 그대로 실행하지 않습니다.

| 단계 | 무엇을 확인하나요? | 결과 |
| :---: | :--- | :--- |
| **보존** | 원본·분할·설정·체크포인트와 결과를 먼저 고정 | 기존 결과를 새 성능으로 만들지 않음 |
| **변환** | 자료 위치와 실행 ID, 연결 SHA만 명시적으로 변환 | 학습 tensor·optimizer·scheduler·RNG 유지 |
| **재개** | 마지막 완료 회차 다음 회차의 처음부터 | 미완료 배치의 중간 진행을 정확히 복원한다고 주장하지 않음 |
| **관찰용 종료** | 종료 전에는 prefix 파일이 없는 상태도 허용 | 종료·SHA·파일 존재가 모순되면 거부 |

`config.example.json`을 자신의 `config.json`으로 만들고 자료 경로와 기준 manifest 파일·records SHA를 채웁니다.

복구 도구는 외부에서 고정·검토한 baseline SHA를 요구합니다.

현재 파일 해시로 baseline을 바꾸면 과거 보존 검증이 아니므로 그렇게 하지 않습니다. `복구_학습.py --device cuda --baseline-sha256 <자신의 고정값>`은 자료·환경·복구 기준을 직접 준비한 경우에만 실행합니다.

공개 코드 검사와 실제 가져오기·GPU 재개 성공은 구분합니다.

환자 ID가 없어 **영상 단위 예비실험**입니다. 같은 환자의 다른 영상이 분할 양쪽에 남았는지 확인할 수 없고 임상 일반화·환자 독립성·프라이버시 달성을 주장하지 않습니다.

클래스당 5,000개는 매 회차 반복·온라인 증강 표본이며 독립 원본 5,000장이 아닙니다.


### LEVEL 3 · 보존한 전체 강도의 결과

| σ | 시험 정답 수 | 정확도 |
| ---: | ---: | ---: |
| 0 | 164/164장 | 100.0% |
| 1 | 164/164장 | 100.0% |
| 2 | 164/164장 | 100.0% |
| 4 | 164/164장 | 100.0% |
| 8 | 162/164장 | 98.8% |
| 16 | 160/164장 | 97.6% |
| 32 | 159/164장 | 97.0% |
| 64 | 131/164장 | 79.9% |
| 128 | 102/164장 | 62.2% |
| 256 | 88/164장 | 53.7% |

모든 강도를 100회 학습한 뒤 **각 강도의 최저 검증 원시 손실 모델**을 골랐습니다.

선정 회차는 각각 78·30·40·59·39·30·11·4·7·1회로,100번째 가중치만 평가했다는 뜻이 아닙니다.

이 표는 기존 5차의 완료 결과이며 복구 시점의 부분 진행과 새 7차 성능을 구분합니다. [원비율·AUC·혼동행렬·선정 회차](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/%EC%8B%A4%EC%A0%9C5%EC%B0%A8_%ED%95%99%EC%8A%B5%EB%B3%B5%EA%B5%AC/%EA%B2%B0%EA%B3%BC/%EA%B0%95%EB%8F%84%EB%B3%84_%EC%A0%84%EC%B2%B410%EC%A1%B0%EA%B1%B4_%EC%A7%91%EA%B3%84.json)를 함께 확인합니다.

[같은 수준 프로젝트](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A83.md) · [직전 차수](conv1-okng-round5.md#user-content-reading-level-3) · [자료 폴더](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/%EC%8B%A4%EC%A0%9C5%EC%B0%A8_%ED%95%99%EC%8A%B5%EB%B3%B5%EA%B5%AC) · [전체 비교](../revision-diffs/conv1-actual-round5-recovery.md)


</details>

<details>
<summary><strong>LEVEL 4 · Advanced — 구현·설계·실패 처리</strong></summary>

<a id="reading-level-4"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 4 - Advanced

과학 소스와 복구 경계를 분리합니다. `tools/recovery.py`가 원본·이동 내용과 상태를 대조하고 `tools/safe_training.py`가 공간·중복 프로세스·독립 오류 로그를 확인합니다.

| 조건 | 실제 설정 | 해석 |
| :---: | :--- | :--- |
| **자료** | 원본 1,097장, train769/validation164/test164 | 원본을 분할한 뒤 학습에만 온라인 증강 |
| **분류** | OK =양성 + 정상, NG =악성 | 원본 폴더 라벨이며 환자·기관 ID가 아님 |
| **모델** | torchvision ResNet50 V1.5, conv1·모든 BN 고정 | layer4 비BN와 head 학습 |
| **표본·정밀도** | 클래스당 5,000, batch8, 512×512, BF16 학습·FP32 평가 | 평가 손실은 FP64 안정 계산 |
| **선택** | 검증 손실 기준 | 시험 수치로 모델·σ·임계값 선택 없음 |

복구 시 state tensor·dtype·shape·optimizer·scheduler·난수 상태를 저장 후 다시 읽어 대조합니다.

기존 prefix는 최초 변환 SHA를 계속 고정하고, 가져 올 당시 없던 prefix는 후속 실제 학습에서 생성될 때 현재 last와 대조합니다.

Windows venv launcher는 직접 부모 또는 실행 파일·PID가 확인되는 한 단계만 허용합니다.

알 수 없는 상대 실행이나 프로세스 조회 실패를 정상 빈 목록으로 바꾸지 않습니다.

환자 ID가 없어 **영상 단위 예비실험**입니다. 같은 환자의 다른 영상이 분할 양쪽에 남았는지 확인할 수 없고 임상 일반화·환자 독립성·프라이버시 달성을 주장하지 않습니다.

클래스당 5,000개는 매 회차 반복·온라인 증강 표본이며 독립 원본 5,000장이 아닙니다.


### LEVEL 4 · 보존한 전체 강도의 결과

| σ | 시험 정답 수 | 정확도 |
| ---: | ---: | ---: |
| 0 | 164/164장 | 100.0% |
| 1 | 164/164장 | 100.0% |
| 2 | 164/164장 | 100.0% |
| 4 | 164/164장 | 100.0% |
| 8 | 162/164장 | 98.8% |
| 16 | 160/164장 | 97.6% |
| 32 | 159/164장 | 97.0% |
| 64 | 131/164장 | 79.9% |
| 128 | 102/164장 | 62.2% |
| 256 | 88/164장 | 53.7% |

모든 강도를 100회 학습한 뒤 **각 강도의 최저 검증 원시 손실 모델**을 골랐습니다.

선정 회차는 각각 78·30·40·59·39·30·11·4·7·1회로,100번째 가중치만 평가했다는 뜻이 아닙니다.

이 표는 기존 5차의 완료 결과이며 복구 시점의 부분 진행과 새 7차 성능을 구분합니다. [원비율·AUC·혼동행렬·선정 회차](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/%EC%8B%A4%EC%A0%9C5%EC%B0%A8_%ED%95%99%EC%8A%B5%EB%B3%B5%EA%B5%AC/%EA%B2%B0%EA%B3%BC/%EA%B0%95%EB%8F%84%EB%B3%84_%EC%A0%84%EC%B2%B410%EC%A1%B0%EA%B1%B4_%EC%A7%91%EA%B3%84.json)를 함께 확인합니다.

[같은 수준 프로젝트](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A84.md) · [직전 차수](conv1-okng-round5.md#user-content-reading-level-4) · [자료 폴더](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/%EC%8B%A4%EC%A0%9C5%EC%B0%A8_%ED%95%99%EC%8A%B5%EB%B3%B5%EA%B5%AC) · [전체 비교](../revision-diffs/conv1-actual-round5-recovery.md)


</details>

<details>
<summary><strong>LEVEL 5 · Expert — 근거·프로토콜·한계 검토</strong></summary>

<a id="reading-level-5"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 5 - Expert

**실제 4 →5 비교와 공개 5 →실제 5 복구의 저장 경로 차이를 함께 검토해야 합니다.**

이 페이지가 원영상·복구 baseline·운영 영수증을 공개하거나 복구 성공을 새로 보증하는 것은 아닙니다.

| 단계 | 무엇을 확인하나요? | 결과 |
| :---: | :--- | :--- |
| **보존** | 원본·분할·설정·체크포인트와 결과를 먼저 고정 | 기존 결과를 새 성능으로 만들지 않음 |
| **변환** | 자료 위치와 실행 ID, 연결 SHA만 명시적으로 변환 | 학습 tensor·optimizer·scheduler·RNG 유지 |
| **재개** | 마지막 완료 회차 다음 회차의 처음부터 | 미완료 배치의 중간 진행을 정확히 복원한다고 주장하지 않음 |
| **관찰용 종료** | 종료 전에는 prefix 파일이 없는 상태도 허용 | 종료·SHA·파일 존재가 모순되면 거부 |

최초 복구 당시 완료 σ0 과 σ1 epoch65를 이어받았고, 이후 D 복귀 시 완료 σ0·σ1 각 100회와 σ2 마지막 완료 20회·25,000 업데이트에서 21회 처음부터 재개하도록 보존했습니다.

이 값은 당시 복구 경계의 역사 정보이며 현재 7차의 진행이나 성능이 아닙니다.

공개 5차에 있던 실제 4차와의 전체 파일 비교는 별도 상세에 공백·주석까지 남깁니다.

환자 ID가 없어 **영상 단위 예비실험**입니다. 같은 환자의 다른 영상이 분할 양쪽에 남았는지 확인할 수 없고 임상 일반화·환자 독립성·프라이버시 달성을 주장하지 않습니다.

클래스당 5,000개는 매 회차 반복·온라인 증강 표본이며 독립 원본 5,000장이 아닙니다.


### LEVEL 5 · 보존한 전체 강도의 결과

| σ | 시험 정답 수 | 정확도 |
| ---: | ---: | ---: |
| 0 | 164/164장 | 100.0% |
| 1 | 164/164장 | 100.0% |
| 2 | 164/164장 | 100.0% |
| 4 | 164/164장 | 100.0% |
| 8 | 162/164장 | 98.8% |
| 16 | 160/164장 | 97.6% |
| 32 | 159/164장 | 97.0% |
| 64 | 131/164장 | 79.9% |
| 128 | 102/164장 | 62.2% |
| 256 | 88/164장 | 53.7% |

모든 강도를 100회 학습한 뒤 **각 강도의 최저 검증 원시 손실 모델**을 골랐습니다.

선정 회차는 각각 78·30·40·59·39·30·11·4·7·1회로,100번째 가중치만 평가했다는 뜻이 아닙니다.

이 표는 기존 5차의 완료 결과이며 복구 시점의 부분 진행과 새 7차 성능을 구분합니다. [원비율·AUC·혼동행렬·선정 회차](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/%EC%8B%A4%EC%A0%9C5%EC%B0%A8_%ED%95%99%EC%8A%B5%EB%B3%B5%EA%B5%AC/%EA%B2%B0%EA%B3%BC/%EA%B0%95%EB%8F%84%EB%B3%84_%EC%A0%84%EC%B2%B410%EC%A1%B0%EA%B1%B4_%EC%A7%91%EA%B3%84.json)를 함께 확인합니다.

[같은 수준 프로젝트](../%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A85.md) · [직전 차수](conv1-okng-round5.md#user-content-reading-level-5) · [자료 폴더](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/%EC%8B%A4%EC%A0%9C5%EC%B0%A8_%ED%95%99%EC%8A%B5%EB%B3%B5%EA%B5%AC) · [전체 비교](../revision-diffs/conv1-actual-round5-recovery.md)

</details>

