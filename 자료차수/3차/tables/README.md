<!-- ky-reader:start -->
<p align="center"><a href="../../../README.md"><img src="../../../assets/ky/mark.svg" alt="Home" width="24"/></a> &nbsp; <a href="README.md">한국어</a> &nbsp; · &nbsp; <a href="../../../en/README.md">English overview</a> &nbsp; · &nbsp; <a href="https://puvkid.github.io/PUVKID/?lang=ko#project=Lung-CT-Privacy-Project&amp;view=doc&amp;file=%EC%9E%90%EB%A3%8C%EC%B0%A8%EC%88%98%2F3%EC%B0%A8%2Ftables%2FREADME.md"><strong>웹에서 보기 ↗</strong></a></p>
<p align="center"><a href="../../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A81.md"><img src="../../../assets/ky/l1.svg" alt="Level 1 · Beginner" width="16%"/></a> <a href="../../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A82.md"><img src="../../../assets/ky/l2.svg" alt="Level 2 · Explorer" width="16%"/></a> <a href="../../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A83.md"><img src="../../../assets/ky/l3.svg" alt="Level 3 · Practitioner" width="16%"/></a> <a href="../../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A84.md"><img src="../../../assets/ky/l4.svg" alt="Level 4 · Advanced" width="16%"/></a> <a href="../../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A85.md"><img src="../../../assets/ky/l5.svg" alt="Level 5 · Expert" width="16%"/></a></p>
<p align="center"><img src="../../../assets/ky/rule.svg" alt="" width="560"/></p>
<!-- ky-reader:end -->

<a id="-자료차수3차tables"></a>

# 자료 차수/3차/tables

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

SSIM에서 DSSIM 기반 Privacy Score를 계산하는 경로와 3장·8 조건의 저장 결과를 확인하는 자료 차수입니다. 전체 논문의 1,097장 실험과 구분합니다.

| 주요 구성 | 내용 |
| :---: | :--- |
| <a id="layout18-table-1-row-1"></a> 점수 식 | Privacy Score =((1 −SSIM)/2)×100을 사용하며 PSNR은 참고 값으로 따로 저장합니다. |
| <a id="layout18-table-1-row-2"></a> 작은 조건 집합 | 블록 512·32, 블러 σ0·2와 네 조합을 사용합니다. |
| <a id="layout18-table-1-row-3"></a> 집계 | long·방법별 요약·조합 pivot·best_conditions의 4CSV를 제공합니다. |
| <a id="layout18-table-1-row-4"></a> 점검 결과 | 각 조건 n_images =3이며 동일 변환과 항등 조건의 값 대응을 읽습니다. |


<a id="-이용-순서"></a>

<img src="../../../assets/ky/section.svg" width="46" height="5" alt=""/>

## 이용 순서

1. long CSV의 condition·method·n_images·ssim_mean·privacy_score 열을 확인합니다.
2. Block512·σ0 항등 조건과 Block32·조합 B32_S0의 대응을 비교합니다.
3. 방법별 요약과 2×2 pivot이 long 표의 같은 조건에서 나온 값인지 읽습니다.
4. 점수 식을 최종 논문의 MS-SSIM 식과 구별합니다.

| 차수·단계 | 주요 내용 | 자료 | 직전 비교 |
| :---: | :--- | :---: | :---: |
| **[폴더 3차](../../../docs/revisions/folder-3.md)** | <a id="layout18-table-2-row-1-field-1"></a>SSIM에서 DSSIM 기반 Privacy Score를 계산하는 경로와 3장·8 조건의 저장 결과를 확인하는 자료 차수입니다.<br>전체 논문의 1,097장 실험과 구분합니다. | [폴더](.) | [전체 비교](../../../docs/revision-diffs/folder-3-%EC%97%B4%EB%9E%8C.md) |


[프로젝트](../../../README.md) · [전체 차수](../../../docs/REVISION_INDEX.md)
