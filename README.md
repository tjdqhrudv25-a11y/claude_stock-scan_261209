# 스캐너 설치 (한 번만)
1. github.com 로그인 → New repository → 이름 입력(예: stock-scanner) → **Public** → Create
2. "uploading an existing file" 로 이 폴더의 파일 전체(index.html, fetch_data.py, README.md, .github 폴더)를 업로드 → Commit
   - .github 폴더가 안 올라가면: Add file → Create new file → 파일명에 `.github/workflows/update.yml` 입력 후 내용 붙여넣기
3. Settings → Pages → Build and deployment → Source 를 **GitHub Actions** 로 선택
4. Actions 탭에서 update-and-deploy 실행 확인 (업로드 직후 자동 실행. 안 돌면 Run workflow 클릭). 약 10~20분
5. 주소: https://내아이디.github.io/저장소이름/  → 이후 매 평일 자동 갱신
