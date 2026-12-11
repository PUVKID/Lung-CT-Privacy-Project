<!-- ky-reader:start -->
<p align="center"><a href="../../README.md"><img src="../../assets/ky/mark.svg" alt="Home" width="24"/></a> &nbsp; <a href="README.md">한국어</a> &nbsp; · &nbsp; <a href="../../en/README.md">English overview</a> &nbsp; · &nbsp; <a href="https://puvkid.github.io/PUVKID/?lang=ko#project=Lung-CT-Privacy-Project&amp;view=doc&amp;file=Conv1+%EB%B8%94%EB%9F%AC+OK-NG+%EC%8B%A4%ED%97%98%2F5%EC%B0%A8%2FREADME.md"><strong>웹에서 보기 ↗</strong></a></p>
<p align="center"><a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A81.md"><img src="../../assets/ky/l1.svg" alt="Level 1 · Beginner" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A82.md"><img src="../../assets/ky/l2.svg" alt="Level 2 · Explorer" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A83.md"><img src="../../assets/ky/l3.svg" alt="Level 3 · Practitioner" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A84.md"><img src="../../assets/ky/l4.svg" alt="Level 4 · Advanced" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A85.md"><img src="../../assets/ky/l5.svg" alt="Level 5 · Expert" width="16%"/></a></p>
<p align="center"><img src="../../assets/ky/rule.svg" alt="" width="560"/></p>
<!-- ky-reader:end -->

# 폐 CT 특징 블러 실험·4차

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

조기 종료의 영향을 확인하기 위해 동일 자료·분할·초기값으로 강도마다 100회를 학습하고, 기존 정책의 관찰용 모델과 비교합니다.

현재 연구는 환자 ID 없는 영상 단위 예비실험이며 높은 정확도를 임상 성능이나 프라이버시 효과로 해석하지 않습니다.

- [실험 계획](docs/실행계획.md)
- [높은 정확도 검토 근거](docs/검토근거.md)
- [실행 방법](docs/실행방법.md)
- [원본·2차와의 차이](docs/원본대비변경.md)

기존 결과는 보존합니다.  
새 실험의 최종 성능은 실제 학습 완료 뒤 저장된 결과로만 보고합니다.  
코드와 문서의 준비·검증, 학습 시작, 전체 학습 완료는 서로 구분합니다.  
의료영상·영상별 목록·모델 가중치·개인정보·접속정보는 공개하지 않습니다.

공개 저장소의 이 폴더는 공개 코드 5차이며 실제 실험 4차에 해당합니다.  
공개 설정의 개인 경로와 기준 해시는 제거했으므로 [자체 기준 분할 준비](docs/기준분할_준비.md)가 필요합니다.  
[이번 변경 기록](변경기록.md)도 확인하세요.
