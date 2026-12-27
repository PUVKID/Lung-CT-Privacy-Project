<!-- ky-reader:start -->
<p><a href="../README.md">Overview</a> &nbsp;·&nbsp; <a href="../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/16%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md">한국어</a> &nbsp;·&nbsp; <a href="lung16.md">English</a> &nbsp;·&nbsp; <a href="https://puvkid.github.io/PUVKID/?lang=en#project=Lung-CT-Privacy-Project&amp;view=doc&amp;file=en%2Fdocs%2Flung16.md">Open explorer ↗</a></p>
<p><a href="#user-content-reading-level-1">Level 1 · Beginner</a> &nbsp;·&nbsp; <a href="#user-content-reading-level-2">Level 2 · Explorer</a> &nbsp;·&nbsp; <a href="#user-content-reading-level-3">Level 3 · Practitioner</a> &nbsp;·&nbsp; <a href="#user-content-reading-level-4">Level 4 · Advanced</a> &nbsp;·&nbsp; <a href="#user-content-reading-level-5">Level 5 · Expert</a></p>
<!-- ky-reader:end -->

# Round 16 · Read-only experiment dashboard

<div id="16차--read-only-experiment-dashboard"></div>

[한국어](../../Conv1%20블러%20OK-NG%20실험/16차/docs/차수설명.md)

<div id="reading-level-1"></div>

## LEVEL 1 - Beginner

[LEVEL 1 · Project guide](levels/level1.md) · [Same level in Korean](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/16%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md#user-content-reading-level-1)

A **viewer of existing results**, with no training-start or stop controls.

Themes, typography and spacing are organized while measured results remain distinct from empty states.

| Input | Behavior | Output |
| :--- | :--- | :--- |
| **Private viewer snapshot** | Read registered metadata/gallery only | Local HTML dashboard |
| **Astryx CSS/tokens** | Apply light/dark rules | Consistent controls |
| **GET/HEAD requests** | Read-only whitelist | No experiment mutation |

<div id="reading-level-2"></div>

## LEVEL 2 - Explorer

[LEVEL 2 · Project guide](levels/level2.md) · [Same level in Korean](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/16%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md#user-content-reading-level-2)

| Part | Connection |
| :--- | :--- |
| **render_page.py** | Pure HTML generation; CT_EXPERIMENT_ROOT |
| **server.mjs** | Local read-only routes; CT_VIEWER_ROOT |
| **html_dashboard.py** | Formatting and navigation; no training imports |
| **CSS/font** | Astryx MIT and NanumGothic OFL assets |

This is not a direct React-component application. Official CSS and a vanilla adapter are used; Rust belongs to the theme-token generation path.

<div id="reading-level-3"></div>

## LEVEL 3 - Practitioner

[LEVEL 3 · Project guide](levels/level3.md) · [Same level in Korean](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/16%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md#user-content-reading-level-3)

| Setting | Meaning |
| :--- | :--- |
| **PYTHON_EXECUTABLE** | Explicit existing Python executable; default python |
| **CT_VIEWER_ROOT** | Own private snapshot/gallery folder |
| **CT_EXPERIMENT_ROOT** | Own private experiment folder for displayed paths |
| **node --test server.test.mjs** | Read-only route and path-boundary tests; ephemeral local port |

Medical images, snapshots and individual predictions are not included.

Missing private inputs remain missing; no fabricated experiment points or substitute images are supplied.

<div id="reading-level-4"></div>

## LEVEL 4 - Advanced

[LEVEL 4 · Project guide](levels/level4.md) · [Same level in Korean](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/16%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md#user-content-reading-level-4)

| Boundary | Rule |
| :---: | :--- |
| **Network** | 127.0.0.1; local Host only |
| **Methods** | GET/HEAD; POST rejected 405 |
| **Paths** | Reject absolute/parent/symlink escapes |
| **Files** | Registered CSS/fonts/snapshot/gallery paths only |
| **Training** | No start/stop/restart routes |

Existing services and research processes are not modified. UI responsiveness is not training-throughput evidence.

<div id="reading-level-5"></div>

## LEVEL 5 - Expert

[LEVEL 5 · Project guide](levels/level5.md) · [Same level in Korean](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/16%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md#user-content-reading-level-5)

| Evidence | Interpretation |
| :--- | :--- |
| **Existing UI checks** | Light/dark,390 pxoverflow, focus/hover and reduced-motion scope |
| **Rust token checks** | Generated CSS compared to deployed token strings |
| **Read-only HTTP checks** | Host, method and path whitelist behavior |
| **New portable copy** | Environment-based local roots; numerical learning code unchanged |
| **Not measured** | Clinical accuracy, training acceleration, all browsers/devices |

Valid historical review is reused; portability changes require their own checks. Local functionality does not by itself constitute publication approval.
