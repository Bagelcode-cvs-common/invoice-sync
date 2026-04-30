"""
Gmail 인보이스 PDF → Google Drive 자동 업로드 스크립트

사용법:
  1. Google Cloud Console에서 프로젝트 생성 후 Gmail API, Google Drive API 활성화
  2. OAuth 2.0 클라이언트 ID 생성 → credentials.json 다운로드 → 이 폴더에 저장
  3. config.py에서 GMAIL_QUERY와 DRIVE_FOLDER_ID 설정
  4. python main.py 실행
"""

import base64
import hashlib
import os
import re
import sys
from datetime import datetime, timezone

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from config import CREDENTIALS_FILE, DRIVE_FOLDER_ID, GMAIL_QUERY, TOKEN_FILE

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/drive.file",
]

DOWNLOAD_DIR = "downloads"


def authenticate():
    """Google OAuth 인증을 수행하고 credentials를 반환합니다."""
    creds = None

    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_FILE):
                print(f"오류: {CREDENTIALS_FILE} 파일이 없습니다.")
                print("Google Cloud Console에서 OAuth 클라이언트 ID를 생성한 후")
                print("credentials.json을 이 폴더에 저장해주세요.")
                sys.exit(1)
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())

    return creds


def search_emails(gmail, query):
    """Gmail에서 쿼리에 맞는 이메일 목록을 검색합니다."""
    results = gmail.users().messages().list(userId="me", q=query).execute()
    messages = results.get("messages", [])

    # 페이지네이션 처리
    while "nextPageToken" in results:
        results = (
            gmail.users()
            .messages()
            .list(userId="me", q=query, pageToken=results["nextPageToken"])
            .execute()
        )
        messages.extend(results.get("messages", []))

    return messages


def extract_sender_name(headers):
    """이메일 헤더에서 발신자(업체) 이름을 추출합니다."""
    sender = ""
    for header in headers:
        if header["name"].lower() == "from":
            sender = header["value"]
            break

    # "Vungle <billing@vungle.com>" → "Vungle"
    match = re.match(r'^"?([^"<]+)"?\s*<', sender)
    if match:
        return match.group(1).strip()

    # "billing@vungle.com" → "vungle"
    match = re.search(r'@([^.]+)', sender)
    if match:
        return match.group(1).capitalize()

    return "Unknown"


def format_upload_filename(headers, internal_date_ms):
    """이메일 날짜와 발신자로 업로드 파일명을 생성합니다.
    형식: 26APR02_Vungle.pdf
    """
    # 이메일 발송 날짜 파싱
    date = datetime.fromtimestamp(int(internal_date_ms) / 1000, tz=timezone.utc)
    year_short = date.strftime("%y")       # "26"
    month = date.strftime("%b").upper()    # "APR"
    day = date.strftime("%d")             # "02"

    sender_name = extract_sender_name(headers)
    # 파일명에 쓸 수 없는 문자 제거
    sender_name = re.sub(r'[^\w\s-]', '', sender_name).strip()

    return f"{year_short}{month}{day}_{sender_name}.pdf"


def download_pdf_attachments(gmail, message_id, file_tracker):
    """이메일에서 PDF 첨부파일을 다운로드합니다.

    file_tracker: dict - 기존에 다운받은 파일 추적
      key: 기본 파일명 (예: "26APR04_Apple Advertising")
      value: list of (filepath, file_hash) tuples
    """
    msg = gmail.users().messages().get(userId="me", id=message_id).execute()
    downloaded = []

    headers = msg.get("payload", {}).get("headers", [])
    internal_date = msg.get("internalDate", "0")
    upload_name = format_upload_filename(headers, internal_date)
    base_name, ext = os.path.splitext(upload_name)

    parts = msg.get("payload", {}).get("parts", [])
    for part in parts:
        filename = part.get("filename", "")
        if not filename.lower().endswith(".pdf"):
            continue

        attachment_id = part.get("body", {}).get("attachmentId")
        if not attachment_id:
            continue

        attachment = (
            gmail.users()
            .messages()
            .attachments()
            .get(userId="me", messageId=message_id, id=attachment_id)
            .execute()
        )

        data = base64.urlsafe_b64decode(attachment["data"])
        file_hash = hashlib.sha256(data).hexdigest()

        # 같은 기본 파일명으로 이미 처리된 파일들 확인
        existing = file_tracker.get(base_name, [])

        # 파일 내용이 동일한지 확인 (해시 비교)
        is_duplicate = any(h == file_hash for _, h in existing)
        if is_duplicate:
            print(f"  건너뜀 (동일 파일): {filename}")
            continue

        # 번호 결정: 첫 번째면 번호 없음, 이후부터 _2, _3, ...
        count = len(existing)
        if count == 0:
            save_name = upload_name
        else:
            # 첫 번째 파일이 번호 없이 저장되었으므로 두 번째부터 _2
            save_name = f"{base_name}_{count + 1}{ext}"

        os.makedirs(DOWNLOAD_DIR, exist_ok=True)
        filepath = os.path.join(DOWNLOAD_DIR, save_name)

        with open(filepath, "wb") as f:
            f.write(data)

        # 트래커에 기록
        file_tracker.setdefault(base_name, []).append((filepath, file_hash))

        downloaded.append(filepath)
        print(f"  다운로드 완료: {filepath} (원본: {filename})")

    return downloaded


def upload_to_drive(drive, filepath, folder_id):
    """파일을 Google Drive 폴더에 업로드합니다."""
    filename = os.path.basename(filepath)

    # 중복 파일 확인
    query = f"name='{filename}' and '{folder_id}' in parents and trashed=false"
    existing = drive.files().list(q=query, fields="files(id, name)").execute()
    if existing.get("files"):
        print(f"  건너뜀 (이미 존재): {filename}")
        return None

    file_metadata = {"name": filename, "parents": [folder_id]}
    media = MediaFileUpload(filepath, mimetype="application/pdf")

    uploaded = (
        drive.files().create(body=file_metadata, media_body=media, fields="id, name").execute()
    )

    print(f"  업로드 완료: {uploaded['name']} (ID: {uploaded['id']})")
    return uploaded


def main():
    print("=== 인보이스 자동 동기화 시작 ===\n")

    # 인증
    print("Google 인증 중...")
    creds = authenticate()
    gmail = build("gmail", "v1", credentials=creds)
    drive = build("drive", "v3", credentials=creds)
    print("인증 완료!\n")

    # 이메일 검색
    print(f"Gmail 검색 중: {GMAIL_QUERY}")
    messages = search_emails(gmail, GMAIL_QUERY)
    print(f"검색된 이메일: {len(messages)}건\n")

    if not messages:
        print("인보이스 이메일이 없습니다.")
        return

    # PDF 다운로드 및 업로드
    total_uploaded = 0
    total_skipped = 0
    file_tracker = {}  # 파일 내용 중복 검사용 트래커
    for i, msg in enumerate(messages, 1):
        print(f"[{i}/{len(messages)}] 이메일 처리 중...")
        downloaded = download_pdf_attachments(gmail, msg["id"], file_tracker)

        for filepath in downloaded:
            result = upload_to_drive(drive, filepath, DRIVE_FOLDER_ID)
            if result:
                total_uploaded += 1
            else:
                total_skipped += 1

    print(f"\n=== 완료! 업로드: {total_uploaded}개 / 동일파일 건너뜀: {total_skipped}개 ===")


if __name__ == "__main__":
    main()
