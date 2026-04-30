# Invoice Sync 셋업 가이드

## 시작 전 준비 (2가지만!)

1. **Soo(수연)에게 슬랙으로 파일 2개 요청**
   - `credentials.json`
   - `token.json`
   - 받은 파일은 바탕화면에 잠깐 놔두세요

2. **Claude Code 앱 설치** (없다면): https://claude.ai/download

---

## 아래 전체를 복사해서 Claude Code에 붙여넣기 하세요

```
나는 Bagelcode UA 마케터야. Invoice Sync 스크립트를 내 컴퓨터에 셋업해줘.

이 스크립트는 ua-invoice@bagelcode.com으로 오는 인보이스 PDF를 Google Drive에 자동 업로드하고 Due Date 기준으로 월별 폴더에 분류해줘.

아래 순서대로 진행해줘:

### 1단계: 코드 다운로드
아래 GitHub 레포를 내 바탕화면에 클론해줘:
https://github.com/Bagelcode-cvs-common/invoice-sync

### 2단계: 패키지 설치
requirements.txt 기반으로 필요한 패키지 설치해줘.

### 3단계: 인증 파일 이동
바탕화면에 있는 credentials.json과 token.json을 invoice-sync 폴더 안으로 옮겨줘.

### 4단계: Google Drive 폴더 설정
내가 인보이스를 저장할 Google Drive 폴더 URL을 알려줄게.
폴더 ID를 추출해서 config.py의 DRIVE_FOLDER_ID에 넣어줘.
(폴더 URL을 지금 알려줄게, 잠깐만)

### 5단계: 실행
main.py 실행해줘. 브라우저 열리면 내 @bagelcode.com 계정으로 로그인할게.
로그인 완료되면 categorize.py도 실행해서 월별 폴더 분류까지 해줘.
```
