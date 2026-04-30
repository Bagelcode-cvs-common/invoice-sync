"""Google Drive 테스트 폴더의 파일을 모두 삭제하는 스크립트"""

from googleapiclient.discovery import build
from main import authenticate
from config import DRIVE_FOLDER_ID

creds = authenticate()
drive = build("drive", "v3", credentials=creds)

query = f"'{DRIVE_FOLDER_ID}' in parents and trashed=false"
results = drive.files().list(q=query, fields="files(id, name)", pageSize=100).execute()
files = results.get("files", [])

print(f"삭제할 파일: {len(files)}개")
for f in files:
    drive.files().delete(fileId=f["id"]).execute()
    print(f"  삭제: {f['name']}")

print("정리 완료!")
