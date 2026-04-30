"""다운로드된 PDF 인보이스를 Due Date 기준으로 월별 폴더에 분류하는 스크립트"""

import os
import re

import pdfplumber
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from config import DRIVE_FOLDER_ID
from main import authenticate

DOWNLOAD_DIR = "downloads"

# 월 이름 매핑
MONTH_NAMES = {
    1: "January", 2: "February", 3: "March", 4: "April",
    5: "May", 6: "June", 7: "July", 8: "August",
    9: "September", 10: "October", 11: "November", 12: "December",
}

MONTH_LOOKUP = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}


def extract_due_date_month(filepath):
    """PDF에서 Due Date를 추출하여 (year, month) 반환. 못 찾으면 None."""
    try:
        with pdfplumber.open(filepath) as pdf:
            text = ""
            for page in pdf.pages[:2]:
                text += (page.extract_text() or "") + "\n"
    except Exception:
        return None

    text_lower = text.lower()

    # 패턴 1: "Due Date: 4/30/2026" 또는 "Due Date 4/30/2026"
    match = re.search(r'due\s*date\s*[:\s]\s*(\d{1,2})/(\d{1,2})/(\d{4})', text_lower)
    if match:
        month = int(match.group(1))
        year = int(match.group(3))
        return (year, month)

    # 패턴 2: "Due Date : 15 May 2026" 또는 "Due Date: 30-Apr-2026"
    match = re.search(r'due\s*date\s*[:\s]\s*(\d{1,2})[\s\-]+([a-z]+)[\s\-]+(\d{4})', text_lower)
    if match:
        month_str = match.group(2).lower()
        month = MONTH_LOOKUP.get(month_str)
        year = int(match.group(3))
        if month:
            return (year, month)

    # 패턴 3: "DUE DATE: 30-Apr-2026" (일-월-년)
    match = re.search(r'due\s*date\s*[:\s]\s*(\d{1,2})[\-\s]([a-z]+)[\-\s](\d{4})', text_lower)
    if match:
        month_str = match.group(2).lower()
        month = MONTH_LOOKUP.get(month_str)
        year = int(match.group(3))
        if month:
            return (year, month)

    # 패턴 4: "DUE DATES\n2026-05-02" 또는 "DUE DATE\n2026-05-02"
    match = re.search(r'due\s*date[s]?\s*[\n\r:]\s*(\d{4})-(\d{2})-(\d{2})', text_lower)
    if match:
        year = int(match.group(1))
        month = int(match.group(2))
        return (year, month)

    # 패턴 5: "Due Date\n05/15/26" (MM/DD/YY)
    match = re.search(r'due\s*date\s*[\n\r:]\s*(\d{2})/(\d{2})/(\d{2,4})', text_lower)
    if match:
        month = int(match.group(1))
        year = int(match.group(3))
        if year < 100:
            year += 2000
        return (year, month)

    return None


def get_or_create_folder(drive, parent_id, folder_name):
    """Drive에서 폴더를 찾거나, 없으면 새로 생성합니다."""
    query = f"name='{folder_name}' and '{parent_id}' in parents and mimeType='application/vnd.google-apps.folder' and trashed=false"
    results = drive.files().list(q=query, fields="files(id, name)").execute()
    files = results.get("files", [])

    if files:
        return files[0]["id"]

    folder_metadata = {
        "name": folder_name,
        "mimeType": "application/vnd.google-apps.folder",
        "parents": [parent_id],
    }
    folder = drive.files().create(body=folder_metadata, fields="id, name").execute()
    print(f"  폴더 생성: {folder_name}")
    return folder["id"]


def upload_to_folder(drive, filepath, folder_id):
    """파일을 Drive 폴더에 업로드합니다."""
    filename = os.path.basename(filepath)

    # 중복 확인
    query = f"name='{filename}' and '{folder_id}' in parents and trashed=false"
    existing = drive.files().list(q=query, fields="files(id, name)").execute()
    if existing.get("files"):
        print(f"  건너뜀 (이미 존재): {filename}")
        return

    file_metadata = {"name": filename, "parents": [folder_id]}
    media = MediaFileUpload(filepath, mimetype="application/pdf")
    uploaded = drive.files().create(body=file_metadata, media_body=media, fields="id, name").execute()
    print(f"  업로드: {uploaded['name']}")


def main():
    print("=== 인보이스 월별 분류 시작 ===\n")

    creds = authenticate()
    drive = build("drive", "v3", credentials=creds)

    files = sorted(os.listdir(DOWNLOAD_DIR))
    pdf_files = [f for f in files if f.lower().endswith(".pdf")]

    print(f"총 {len(pdf_files)}개 PDF 분석 중...\n")

    categorized = {}   # {(year, month): [filepath, ...]}
    uncategorized = []  # Due Date를 못 찾은 파일

    for f in pdf_files:
        filepath = os.path.join(DOWNLOAD_DIR, f)
        result = extract_due_date_month(filepath)

        if result:
            year, month = result
            folder_name = f"{year} {MONTH_NAMES[month]}"
            categorized.setdefault(folder_name, []).append(filepath)
            print(f"  {f} → {folder_name}")
        else:
            uncategorized.append(filepath)
            print(f"  {f} → 분류 불가 (Due Date 없음)")

    # 결과 요약
    print(f"\n--- 분류 결과 ---")
    for folder_name, file_list in sorted(categorized.items()):
        print(f"  {folder_name}: {len(file_list)}개")
    if uncategorized:
        print(f"  분류 불가: {len(uncategorized)}개")

    # 사용자 확인
    print(f"\nDrive 폴더에 업로드합니다...\n")

    # 월별 폴더 생성 및 업로드
    for folder_name, file_list in sorted(categorized.items()):
        print(f"\n[{folder_name}]")
        folder_id = get_or_create_folder(drive, DRIVE_FOLDER_ID, folder_name)

        for filepath in file_list:
            upload_to_folder(drive, filepath, folder_id)

    # 분류 불가 파일은 "Uncategorized" 폴더에
    if uncategorized:
        print(f"\n[Uncategorized]")
        folder_id = get_or_create_folder(drive, DRIVE_FOLDER_ID, "Uncategorized")
        for filepath in uncategorized:
            upload_to_folder(drive, filepath, folder_id)

    print(f"\n=== 완료! ===")


if __name__ == "__main__":
    main()
