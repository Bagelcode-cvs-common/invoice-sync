# Invoice Sync 셋업 가이드

이 파일을 Claude Code에 복사 붙여넣기 하면 Claude가 셋업을 도와줍니다.

---

## 사전 준비사항 (Claude에게 보내기 전에)

1. **Soo에게 아래 두 파일 요청** (보안 파일이라 GitHub에 없어요. 슬랙이나 드라이브로 직접 받으세요)
   - `credentials.json`
   - `token.json`
   - 받은 파일 두 개를 `invoice_sync/` 폴더 안에 넣어두세요

2. **인보이스 업로드할 본인 Google Drive 폴더 URL 준비** → 아래 프롬프트에 붙여넣기

3. **Google Cloud Console 테스트 사용자 등록** → Soo에게 본인 @bagelcode.com 이메일을 등록해달라고 요청

---

아래 내용을 Claude Code에 붙여넣으세요:

---

## Claude에게 보낼 프롬프트

```
나는 Bagelcode의 UA 마케터야. 우리 팀에서 사용하는 Invoice Sync 스크립트를 내 환경에 셋업하고 싶어.

이 스크립트는 ua-invoice@bagelcode.com 그룹 이메일로 오는 인보이스 PDF를 자동으로 Google Drive에 업로드하고, Due Date 기준으로 월별 폴더에 분류해줘.

아래 순서대로 도와줘:

### 1단계: 코드 다운로드
GitHub에서 아래 레포를 클론해줘:
https://github.com/Bagelcode-cvs-common/invoice-sync

### 2단계: Python 패키지 설치
requirements.txt 기반으로 필요한 패키지를 설치해줘.

### 3단계: credentials.json / token.json 확인
Soo에게 받은 credentials.json과 token.json 파일을 invoice_sync/ 폴더에 넣었어.
파일이 두 개 다 제대로 있는지 확인해줘.

### 4단계: Google Drive 폴더 설정
인보이스를 업로드할 내 Google Drive 폴더 URL은 아래야:
[여기에 본인의 Google Drive 폴더 URL을 붙여넣기]

이 URL에서 폴더 ID를 추출해서 config.py의 DRIVE_FOLDER_ID를 수정해줘.

### 5단계: 실행
main.py를 실행해줘. 브라우저가 열리면 내 @bagelcode.com 계정으로 로그인할게.
그 다음 categorize.py를 실행해서 월별 폴더로 분류해줘.
```

---

## 참고

- 첫 실행 시 브라우저에서 Google 로그인 필요 (이후 자동 인증)
- "이 앱은 확인되지 않았습니다" 경고 → "Advanced" → "Go to Invoice Sync (unsafe)" 클릭
- 파일명 형식: `26APR02_업체이름.pdf` (이메일 수신일 기준)
- 월별 분류: PDF 내 Due Date 기준 (2026 March, 2026 April 등)
