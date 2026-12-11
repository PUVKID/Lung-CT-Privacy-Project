<!-- ky-reader:start -->
<p align="center"><a href="../../README.md"><img src="../../assets/ky/mark.svg" alt="Home" width="24"/></a> &nbsp; <a href="README.md">한국어</a> &nbsp; · &nbsp; <a href="../../en/README.md">English overview</a> &nbsp; · &nbsp; <a href="https://puvkid.github.io/PUVKID/?lang=ko#project=Lung-CT-Privacy-Project&amp;view=doc&amp;file=Conv1+%EB%B8%94%EB%9F%AC+OK-NG+%EC%8B%A4%ED%97%98%2F7%EC%B0%A8%2FREADME.md"><strong>웹에서 보기 ↗</strong></a></p>
<p align="center"><a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A81.md"><img src="../../assets/ky/l1.svg" alt="Level 1 · Beginner" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A82.md"><img src="../../assets/ky/l2.svg" alt="Level 2 · Explorer" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A83.md"><img src="../../assets/ky/l3.svg" alt="Level 3 · Practitioner" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A84.md"><img src="../../assets/ky/l4.svg" alt="Level 4 · Advanced" width="16%"/></a> <a href="../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A85.md"><img src="../../assets/ky/l5.svg" alt="Level 5 · Expert" width="16%"/></a></p>
<p align="center"><img src="../../assets/ky/rule.svg" alt="" width="560"/></p>
<!-- ky-reader:end -->

# 실제 7차 고정 모델 블러 실험

[LEVEL 1 - Beginner](../../docs/revisions/conv1-okng-round7.md#reading-level-1) · [LEVEL 2 - Explorer](../../docs/revisions/conv1-okng-round7.md#reading-level-2) · [LEVEL 3 - Practitioner](../../docs/revisions/conv1-okng-round7.md#reading-level-3) · [LEVEL 4 - Advanced](../../docs/revisions/conv1-okng-round7.md#reading-level-4) · [LEVEL 5 - Expert](../../docs/revisions/conv1-okng-round7.md#reading-level-5)

**새 ImageNet 초기값에서 σ0 만 100회 학습하고 최저 검증 손실 모델 하나를 고정해 열 블러 강도를 추가 학습 없이 평가합니다.**

공개 기록 시점 학습 진행 중이며 최종 시험 결과는 미측정입니다.

| 자료 | 역할 | 사용 조건 |
| :---: | :--- | :--- |
| **코드** | 실제 공개 소스 | 자신의 자료·환경과 기준 필요 |
| **설정 예제** | 사적 경로·manifest SHA 제외 | config.json과 고정 입력을 직접 준비 |
| **상세 설명** | 절차·조건·검증·한계 | 위에서 같은 수준 선택 |

`config.example.json`을 자신의 `config.json`으로 복사한 뒤 원본 경로와 고정 기준을 채워야 합니다. 예제만으로 실제학습·복구를 실행할 수 없습니다. 원영상·manifest·모델·상태·접속정보는 공개하지 않습니다.

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 공개 코드의 합성 검사

**합성 검사는 실제 CT·가중치 없이 수행하지만 설정 형식을 읽으므로 먼저 공개 예제를 config.json으로 준비합니다.**

자신의 실제 학습 설정과 혼동하지 않도록 별도의 공개 사본에서 수행합니다.

```powershell
Copy-Item -LiteralPath config.example.json -Destination config.json
$env:CUDA_VISIBLE_DEVICES = "-1"
python -B -X utf8 -m unittest discover -s tests -p "test_*.py" -v
```

검사 후 자신이 준비한 임시 config.json만 정리하고, 실제 학습에는 자신의 고정 자료와 검토한 설정을 다시 준비합니다. 심볼릭 링크 생성 권한이 없는 Windows에서는 해당 권한 의존 검사 한 개가 건너뛰어질 수 있으므로 나머지 검사 성공과 구분합니다.
