<!-- ky-reader:start -->
<p align="center"><a href="../../README.md"><img src="../../assets/ky/mark.svg" alt="Home" width="24"/></a> &nbsp; <a href="README.md">한국어</a> &nbsp; · &nbsp; <a href="../../en/README.md">English overview</a> &nbsp; · &nbsp; <a href="https://puvkid.github.io/PUVKID/?lang=ko#project=Lung-CT-Privacy-Project&amp;view=doc&amp;file=Conv1+%EB%B8%94%EB%9F%AC+OK-NG+%EC%8B%A4%ED%97%98%2F2%EC%B0%A8%2FREADME.md"><strong>웹에서 보기 ↗</strong></a></p>
<p align="center"><a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A81.md"><img src="../../assets/ky/l1.svg" alt="Level 1 · Beginner" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A82.md"><img src="../../assets/ky/l2.svg" alt="Level 2 · Explorer" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A83.md"><img src="../../assets/ky/l3.svg" alt="Level 3 · Practitioner" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A84.md"><img src="../../assets/ky/l4.svg" alt="Level 4 · Advanced" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A85.md"><img src="../../assets/ky/l5.svg" alt="Level 5 · Expert" width="16%"/></a></p>
<p align="center"><img src="../../assets/ky/rule.svg" alt="" width="560"/></p>
<!-- ky-reader:end -->

# 폐 CT 특징 블러 실험·2차

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>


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

고정된 첫 합성곱의 특징에 블러를 적용한 뒤 양성·정상을 OK, 악성을 NG로 분류합니다. 원본을 분할한 뒤 학습에만 클래스당 5000개 온라인 표본을 구성합니다.  
원본 환자 ID가 없어 영상 단위 예비 실험입니다.

1차의 초기 검증 포화와 손실 계산을 감사한 뒤 평가 수치, 유사 영상 분할, 학습 예산·종료 기준을 보완했습니다.  
1차의 결과·가중치는 보존하며 2차는 ImageNet 초기값으로 새로 시작합니다.  
원본 노트북과 프레임 워크·가중치·전 처리가 달라 수치상 재현은 아닙니다.

| 항목 | 1차 | 2차 |
| :---: | :--- | :--- |
| **최대 에폭** | 35 | 100 |
| **조기 종료** | 검증 손실 7회 정체 | 의미 있는 개선 15회 정체 |
| **개선 기준** | 엄격한 감소 | 종료 판단은 절대 0.0001, 체크포인트는 실제 최소 손실 |
| **최적화** | Adam, 0.00008 | AdamW, 0.00003, 가중치 감쇠 0.0001 |
| **학습률 조절** | 없음 | 검증 미개선 4회를 허용한 뒤 다음 미개 선에서 0.5 배, 최저 0.000001 |
| **배치** | 2 | 8 |
| **학습 표본** | 클래스당 5000/epoch | 동일 |
| **분할** | 바이트·픽셀 완전 중복 그룹 | 완전 중복 + 고정 64px RMSE≤5 유사 그룹 |
| **평가** | 혼합 정밀도·확률 점수 | FP32 추론·FP64 안정 손실·로짓 순위 점수 |

최대 100회는 학습 상한이며 100회를 강제로 반복하지 않습니다. 에폭당 가중치 갱신 수가 배치 크기에 따라 달라지므로 두 차수의 에폭만 비교하지 않습니다.

유사 그룹은 환자 그룹이 아닙니다. 소스별 촬영·압축 차이와 같은 환자의 다른 영상은 여전히 성능을 부풀릴 수 있습니다.

[실행 방법](docs/실행방법.md) · [검토 근거](docs/검토근거.md) · [원본 및 1차와의 차이](docs/원본대비변경.md) · [변경 기록](변경기록.md)

원본 의료영상·영상별 목록·가중치·운영 로그·접속정보는 공개하지 않습니다.  
전체 조건의 학습 완료나 환자 독립 성능을 미리 주장하지 않습니다.  
7-fold 환자 교차검증·동일 영상 매칭·복원 공격은 이번 분류 실험에 포함되지 않습니다.
