"""Google Drive에 테스트 폴더를 생성하는 스크립트"""

from googleapiclient.discovery import build
from main import authenticate

creds = authenticate()
drive = build("drive", "v3", credentials=creds)

folder_metadata = {
    "name": "Invoice-TEST-UA-Soo",
    "mimeType": "application/vnd.google-apps.folder",
}

folder = drive.files().create(body=folder_metadata, fields="id, name").execute()
print(f"폴더 생성 완료!")
print(f"이름: {folder['name']}")
print(f"ID: {folder['id']}")
print(f"\n이 ID를 config.py의 DRIVE_FOLDER_ID에 설정하세요.")
