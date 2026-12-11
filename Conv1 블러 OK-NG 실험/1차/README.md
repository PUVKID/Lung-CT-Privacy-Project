<!-- ky-reader:start -->
<p align="center"><a href="../../README.md"><img src="../../assets/ky/mark.svg" alt="Home" width="24"/></a> &nbsp; <a href="README.md">한국어</a> &nbsp; · &nbsp; <a href="../../en/README.md">English overview</a> &nbsp; · &nbsp; <a href="https://puvkid.github.io/PUVKID/?lang=ko#project=Lung-CT-Privacy-Project&amp;view=doc&amp;file=Conv1+%EB%B8%94%EB%9F%AC+OK-NG+%EC%8B%A4%ED%97%98%2F1%EC%B0%A8%2FREADME.md"><strong>웹에서 보기 ↗</strong></a></p>
<p align="center"><a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A81.md"><img src="../../assets/ky/l1.svg" alt="Level 1 · Beginner" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A82.md"><img src="../../assets/ky/l2.svg" alt="Level 2 · Explorer" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A83.md"><img src="../../assets/ky/l3.svg" alt="Level 3 · Practitioner" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A84.md"><img src="../../assets/ky/l4.svg" alt="Level 4 · Advanced" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A85.md"><img src="../../assets/ky/l5.svg" alt="Level 5 · Expert" width="16%"/></a></p>
<p align="center"><img src="../../assets/ky/rule.svg" alt="" width="560"/></p>
<!-- ky-reader:end -->

<a id="-폐-ct-특징-블러-실험-1차"></a>

# 폐 CT 특징 블러 실험 1차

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

폐 CT 영상에서 양성·정상을 OK(0), 악성을 NG(1)로 분류하고 첫 합성곱 특 징에 10 단계 블러를 적용하는 로컬 예비 실험입니다. 원본 1,097장 중 양성 120장·정상 416장·악성 561장입니다.

매 학습 회차(epoch)에 클래스당 5,000개를 원본 학습 영상의 반복 표본과 온라인 증강으로 구성합니다. 이는 독립 영상이나 환자 5,000명을 의미하지 않습니다.

환자 식별자가 없어 영상 단위 분할입니다.  
바이트와 회색조 픽셀이 완전히 같은 영상은 같은 분할에 묶지만 동일 환자의 다른 영상이나 유사 영상의 분리 여부는 확인할 수 없습니다.  
따라서 환자 독립성 또는 임상 성능을 주장할 수 없습니다.

- [실행 방법](docs/실행방법.md)
- [원본 대비 변경](docs/원본대비변경.md)
- [변경 기록](변경기록.md)
- 로컬 모니터링 노트북은 비공개 실행 출력 때문에 공개 묶음에서 제외했습니다.

초기 연속 배치에서 FP16 기울기 오버플로가 관측되어 실제 512 픽셀 입력으로 재현했습니다.  
BF16을 명시하도록 수정한 뒤 실제 학습이 진행 중입니다.  
오류 검사는 유지하며 아직 전체 학습 성능을 확정하지 않습니다.

원본 의료영상, 경로가 포함된 manifest, 모델 체크포인트, 접근 토큰, 개인 지침과 원본 노트북은 공개하지 않습니다.  
실험 결과는 실제 저장된 결과로만 확인하며 아직 관측하지 않은 성능을 기재하지 않습니다.
