"""PDF 내용을 확인해서 결제 기한/청구 월 패턴을 파악하는 스크립트"""

import os
import pdfplumber

DOWNLOAD_DIR = "downloads"

files = sorted(os.listdir(DOWNLOAD_DIR))
for f in files:
    if not f.lower().endswith(".pdf"):
        continue
    filepath = os.path.join(DOWNLOAD_DIR, f)
    print(f"\n{'='*60}")
    print(f"파일: {f}")
    print(f"{'='*60}")
    try:
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages[:1]:  # 첫 페이지만
                text = page.extract_text() or ""
                # 처음 500자만 출력
                print(text[:500])
    except Exception as e:
        print(f"오류: {e}")
