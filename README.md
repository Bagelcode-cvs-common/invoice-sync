# Invoice Sync - Gmail → Google Drive 자동 업로드

ua-invoice@bagelcode.com으로 수신되는 인보이스 PDF를 자동으로 Google Drive에 업로드하고, Due Date 기준으로 월별 폴더에 분류하는 스크립트입니다.

---

## 셋업 가이드 (팀원용)

### 1. 코드 다운로드

```bash
git clone <이 레포 URL>
cd invoice-sync
```

### 2. Python 패키지 설치

```bash
pip3 install -r requirements.txt
```

### 3. credentials.json 받기

Soo에게 `credentials.json` 파일을 요청하세요. 이 파일을 `invoice_sync/` 폴더에 저장합니다.

> ⚠️ 이 파일은 Git에 포함되지 않습니다. Slack DM 등으로 직접 전달받으세요.

### 4. Google Cloud 프로젝트에 본인 이메일 등록

Soo가 Google Cloud Console에서 본인의 이메일을 테스트 사용자로 추가해야 합니다.
(이미 추가되어 있다면 이 단계는 건너뛰세요)

### 5. config.py 설정

`config.py` 파일을 열어서 `DRIVE_FOLDER_ID`를 수정합니다:

```python
# 업로드할 Google Drive 폴더 URL에서 ID를 복사
# 예: https://drive.google.com/drive/folders/ABC123... → "ABC123..."
DRIVE_FOLDER_ID = "여기에_본인_Drive_폴더_ID"
```

Google Drive에서 업로드할 폴더를 열고, URL 마지막 부분의 ID를 복사해서 붙여넣으세요.

### 6. 실행

```bash
# 인보이스 다운로드 & 업로드
python3 main.py

# 월별 폴더로 분류 (Due Date 기준)
python3 categorize.py
```

첫 실행 시 브라우저가 열리면서 Google 로그인을 요청합니다.
**본인의 @bagelcode.com 계정**으로 로그인하고 권한을 허용해주세요.

---

## 파일명 형식

업로드되는 파일명: `26APR02_업체이름.pdf`
- `26` = 2026년
- `APR02` = 이메일 수신 월일
- 같은 날 같은 업체에서 여러 인보이스가 온 경우: `_2`, `_3` 번호 추가

## 월별 분류

`categorize.py`는 PDF 내용에서 Due Date를 읽어 월별 폴더에 분류합니다:
- `2026 March/` - 3월 결제 건
- `2026 April/` - 4월 결제 건
- `Uncategorized/` - Due Date를 자동 인식하지 못한 건

---

## 문제 해결

| 문제 | 해결 |
|------|------|
| `credentials.json 파일이 없습니다` | Soo에게 파일 요청 |
| 브라우저 인증 화면에서 "이 앱은 확인되지 않았습니다" | "고급" → "계속" 클릭 |
| `File not found` 에러 | `DRIVE_FOLDER_ID`가 올바른지 확인 |
| 인보이스가 검색되지 않음 | ua-invoice@bagelcode.com에 수신된 이메일이 있는지 확인 |
