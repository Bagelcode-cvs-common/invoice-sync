# === 설정 ===

# Gmail에서 인보이스를 검색할 때 사용할 필터
# 예: 특정 발신자, 제목 패턴 등을 지정
# Gmail 검색 문법 사용: https://support.google.com/mail/answer/7190
GMAIL_QUERY = "to:ua-invoice@bagelcode.com has:attachment filename:pdf newer_than:30d"

# Google Drive에 업로드할 폴더 ID
# Google Drive에서 폴더를 열면 URL 끝에 있는 ID를 복사
# 예: https://drive.google.com/drive/folders/ABC123... -> "ABC123..."
DRIVE_FOLDER_ID = "1CYk0Cm2gdj1pc69Tv4xBxHeSCL-EqGCZ"

# OAuth 인증 파일 경로
CREDENTIALS_FILE = "credentials.json"
TOKEN_FILE = "token.json"
