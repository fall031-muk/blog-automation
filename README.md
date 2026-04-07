# 블로그 자동화 (Blog Automation)

티스토리 블로그 글을 자동으로 생성하는 AI 에이전트 시스템입니다.
Claude Code와 대화하면서 트렌드 기반 주제 선정부터 SEO 최적화된 HTML 글 작성까지 한 번에 처리합니다.

## 주요 기능

- **트렌드 기반 주제 추천** — 실시간 검색 트렌드 분석 후 카테고리별 주제 제안
- **SEO 최적화 글 작성** — 키워드 밀도, 제목 구조, 태그까지 자동 최적화
- **이미지 자동 다운로드** — Unsplash + Pexels에서 후보 이미지 다운로드 및 미리보기 HTML 생성
- **티스토리 즉시 발행** — HTML 모드에 그대로 붙여넣기

## 에이전트 파이프라인

```
topic-researcher → outline-planner → content-writer → seo-reviewer
(주제 선정)        (구조 기획)        (HTML 작성)      (SEO 검수)
```

## 시작하기

### 1. 환경 설정

```bash
pip install -r requirements.txt
cp .env.example .env
```

`.env` 파일에 API 키를 입력하세요:

```
UNSPLASH_ACCESS_KEY=your_key_here
PEXELS_API_KEY=your_key_here
```

- Unsplash: https://unsplash.com/developers
- Pexels: https://www.pexels.com/api/

### 2. 글 생성 (Claude Code에서)

```
# 카테고리로 주제 추천받기
"건강" 카테고리로 블로그 글 1개 만들어줘

# 특정 주제로 바로 작성
"여름철 에어컨 전기세 절약하는 법"으로 블로그 글 써줘
```

### 3. 이미지 다운로드

```bash
python download_images.py output/글_제목/final.html
```

- `images/` 폴더에 위치별 후보 이미지 저장 (소스별 최대 3장)
- `preview.html` 자동 생성 → 브라우저에서 열어 한눈에 비교 후 선택

### 4. 티스토리 발행

1. `output/글_제목/final.html` 내용 복사
2. 티스토리 에디터 → HTML 모드 → 붙여넣기
3. `preview.html`에서 고른 이미지를 해당 위치에 업로드

## 카테고리

생활정보 · 맛집 · 건강 · 재테크 · 여행 · 육아 · 반려동물 · IT

## 글 스타일

| 항목 | 기준 |
|------|------|
| 톤 | ~해요체, 친근하지만 신뢰감 있게 |
| 분량 | 1,500 ~ 2,500자 |
| SEO | 키워드 밀도 1.5~2.5% |
| 이미지 | 글당 4~6개 |
| 태그 | 10~12개 |

## 프로젝트 구조

```
blog-automation/
├── CLAUDE.md              # AI 에이전트 설정
├── download_images.py     # 이미지 다운로드 + 미리보기
├── requirements.txt
├── .env.example
└── output/                # 생성된 글 (git 제외)
    └── 글_제목/
        ├── final.html     # 발행용 HTML
        ├── preview.html   # 이미지 미리보기
        └── images/        # 후보 이미지들
```
