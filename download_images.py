"""블로그 HTML에서 이미지 검색 키워드를 추출하고 Unsplash + Pexels에서 후보 다운로드 + 미리보기 생성"""

import re
import sys
import os
import httpx
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

UNSPLASH_ACCESS_KEY = os.getenv("UNSPLASH_ACCESS_KEY", "")
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY", "")
UNSPLASH_API_URL = "https://api.unsplash.com/search/photos"
PEXELS_API_URL = "https://api.pexels.com/v1/search"
CANDIDATES_PER_SOURCE = 3


def extract_image_keywords(html_path: str) -> list[dict]:
    """HTML 파일에서 IMAGE 주석의 설명과 검색 키워드를 추출"""
    content = Path(html_path).read_text(encoding="utf-8")
    pattern = r'<!-- IMAGE: (.+?) \| 검색: "(.+?)" -->'
    matches = re.findall(pattern, content)
    return [{"description": desc, "query": query} for desc, query in matches]


def download_from_unsplash(query: str, save_path: Path, prefix: str) -> list[dict]:
    """Unsplash API에서 후보 이미지 여러 장 다운로드"""
    if not UNSPLASH_ACCESS_KEY:
        print("  [!] UNSPLASH_ACCESS_KEY 미설정 → Unsplash 건너뜀")
        return []

    headers = {"Authorization": f"Client-ID {UNSPLASH_ACCESS_KEY}"}
    params = {"query": query, "per_page": CANDIDATES_PER_SOURCE, "orientation": "landscape"}

    try:
        response = httpx.get(UNSPLASH_API_URL, headers=headers, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()

        if not data.get("results"):
            print(f"  [Unsplash] '{query}' 검색 결과 없음")
            return []

        downloaded = []
        for j, photo in enumerate(data["results"], 1):
            image_url = photo["urls"]["regular"]
            thumb_url = photo["urls"]["small"]
            photographer = photo["user"]["name"]

            img_response = httpx.get(image_url, timeout=30)
            img_response.raise_for_status()

            filename = f"{prefix}_unsplash_{j}.jpg"
            filepath = save_path / filename
            filepath.write_bytes(img_response.content)

            downloaded.append({
                "source": "Unsplash",
                "filename": filename,
                "filepath": str(filepath),
                "photographer": photographer,
                "thumb_url": thumb_url,
            })
            print(f"  [Unsplash {j}/{CANDIDATES_PER_SOURCE}] {photographer}")

        return downloaded

    except Exception as e:
        print(f"  [Unsplash] 실패: {e}")
        return []


def download_from_pexels(query: str, save_path: Path, prefix: str) -> list[dict]:
    """Pexels API에서 후보 이미지 여러 장 다운로드"""
    if not PEXELS_API_KEY:
        print("  [!] PEXELS_API_KEY 미설정 → Pexels 건너뜀")
        return []

    headers = {"Authorization": PEXELS_API_KEY}
    params = {"query": query, "per_page": CANDIDATES_PER_SOURCE, "orientation": "landscape"}

    try:
        response = httpx.get(PEXELS_API_URL, headers=headers, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()

        if not data.get("photos"):
            print(f"  [Pexels] '{query}' 검색 결과 없음")
            return []

        downloaded = []
        for j, photo in enumerate(data["photos"], 1):
            image_url = photo["src"]["large"]
            thumb_url = photo["src"]["medium"]
            photographer = photo["photographer"]

            img_response = httpx.get(image_url, timeout=30)
            img_response.raise_for_status()

            filename = f"{prefix}_pexels_{j}.jpg"
            filepath = save_path / filename
            filepath.write_bytes(img_response.content)

            downloaded.append({
                "source": "Pexels",
                "filename": filename,
                "filepath": str(filepath),
                "photographer": photographer,
                "thumb_url": thumb_url,
            })
            print(f"  [Pexels {j}/{CANDIDATES_PER_SOURCE}] {photographer}")

        return downloaded

    except Exception as e:
        print(f"  [Pexels] 실패: {e}")
        return []


def generate_preview_html(all_results: list[dict], output_path: Path):
    """후보 이미지를 한눈에 비교할 수 있는 미리보기 HTML 생성"""
    html_parts = [
        """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<title>블로그 이미지 미리보기</title>
<style>
  body { font-family: 'Apple SD Gothic Neo', sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; background: #f5f5f5; }
  h1 { text-align: center; color: #333; }
  .image-group { background: #fff; border-radius: 12px; padding: 24px; margin-bottom: 32px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
  .image-group h2 { color: #1a73e8; font-size: 18px; margin-top: 0; }
  .image-group .desc { color: #666; font-size: 14px; margin-bottom: 16px; }
  .candidates { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }
  .candidate { border: 2px solid #e0e0e0; border-radius: 8px; overflow: hidden; transition: border-color 0.2s; cursor: pointer; }
  .candidate:hover { border-color: #1a73e8; }
  .candidate img { width: 100%; height: 200px; object-fit: cover; display: block; }
  .candidate .info { padding: 10px; font-size: 13px; color: #555; }
  .candidate .info .source { font-weight: bold; color: #1a73e8; }
  .badge { display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: bold; color: #fff; }
  .badge.unsplash { background: #111; }
  .badge.pexels { background: #05a081; }
  .no-result { color: #999; font-style: italic; padding: 20px; text-align: center; }
  .tip { text-align: center; color: #888; font-size: 14px; margin-top: 8px; margin-bottom: 32px; }
</style>
</head>
<body>
<h1>🖼 블로그 이미지 후보 미리보기</h1>
<p class="tip">각 위치별로 가장 적합한 이미지를 골라 티스토리에 업로드하세요</p>
"""
    ]

    for item in all_results:
        idx = item["index"]
        desc = item["description"]
        query = item["query"]
        candidates = item["candidates"]

        html_parts.append(f"""
<div class="image-group">
  <h2>📍 이미지 {idx}번</h2>
  <p class="desc"><strong>설명:</strong> {desc}<br><strong>검색어:</strong> {query}</p>
  <div class="candidates">
""")

        if candidates:
            for c in candidates:
                source_lower = c["source"].lower()
                filepath = c["filename"]
                html_parts.append(f"""
    <div class="candidate">
      <img src="images/{filepath}" alt="{desc}" loading="lazy">
      <div class="info">
        <span class="badge {source_lower}">{c['source']}</span>
        📸 {c['photographer']}<br>
        📁 {filepath}
      </div>
    </div>
""")
        else:
            html_parts.append('    <p class="no-result">검색 결과가 없습니다</p>')

        html_parts.append("  </div>\n</div>")

    html_parts.append("</body></html>")

    preview_path = output_path / "preview.html"
    preview_path.write_text("\n".join(html_parts), encoding="utf-8")
    return preview_path


def main():
    if len(sys.argv) < 2:
        print("사용법: python download_images.py <html_파일_경로>")
        print("예시:   python download_images.py output/빨래_냄새_제거/final.html")
        sys.exit(1)

    html_path = sys.argv[1]
    if not Path(html_path).exists():
        print(f"파일을 찾을 수 없습니다: {html_path}")
        sys.exit(1)

    output_dir = Path(html_path).parent
    images_dir = output_dir / "images"
    images_dir.mkdir(exist_ok=True)

    keywords = extract_image_keywords(html_path)
    if not keywords:
        print("이미지 키워드를 찾을 수 없습니다.")
        sys.exit(1)

    sources = []
    if UNSPLASH_ACCESS_KEY:
        sources.append("Unsplash")
    if PEXELS_API_KEY:
        sources.append("Pexels")

    if not sources:
        print("[!] UNSPLASH_ACCESS_KEY 또는 PEXELS_API_KEY를 .env에 설정해주세요.")
        sys.exit(1)

    per_keyword = CANDIDATES_PER_SOURCE * len(sources)
    print(f"\n총 {len(keywords)}개 위치 × {per_keyword}장 후보 = 최대 {len(keywords) * per_keyword}장 다운로드")
    print(f"이미지 소스: {', '.join(sources)}\n")

    all_results = []
    total_downloaded = 0

    for i, kw in enumerate(keywords, 1):
        prefix = f"{i:02d}"
        print(f"[{i}/{len(keywords)}] {kw['description']}")
        print(f"         검색: {kw['query']}")

        candidates = []
        candidates.extend(download_from_unsplash(kw["query"], images_dir, prefix))
        candidates.extend(download_from_pexels(kw["query"], images_dir, prefix))
        total_downloaded += len(candidates)

        all_results.append({
            "index": i,
            "description": kw["description"],
            "query": kw["query"],
            "candidates": candidates,
        })
        print()

    # 미리보기 HTML 생성
    preview_path = generate_preview_html(all_results, output_dir)

    # 결과 요약
    print(f"{'=' * 50}")
    print(f"✅ 다운로드 완료: 총 {total_downloaded}장")
    print(f"📁 이미지 저장: {images_dir}")
    print(f"🖼  미리보기 열기: {preview_path}")
    print()
    print("사용 방법:")
    print(f"  1. 브라우저에서 preview.html 열기")
    print(f"  2. 각 위치별로 가장 적합한 이미지 선택")
    print(f"  3. 선택한 이미지를 티스토리에 업로드")


if __name__ == "__main__":
    main()
