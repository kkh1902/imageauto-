# 🏐 VolleyballAI - 배구선수 AI 자동화

ImageFX + Kling AI를 활용한 배구선수 비디오 자동 생성 프로그램입니다.

## ✨ 주요 기능

- 🎨 **ImageFX 이미지 생성**: Google ImageFX로 배구선수 이미지 자동 생성
- 🎬 **Kling AI 비디오 변환**: 생성된 이미지를 AI 비디오로 자동 변환
- 🌐 **웹 대시보드**: 실시간 진행상황 모니터링 및 설정 관리
- 🔄 **자동화 사이클**: 4사이클 반복 실행으로 다수 비디오 생성
- 💾 **세션 유지**: Chrome 프로필을 통한 로그인 세션 자동 저장

## 🚀 실행 방법

### 1. EXE 파일 실행 (권장)
```bash
# dist 폴더의 EXE 파일 실행
dist/VolleyballAI.exe
```

### 2. Python 스크립트 실행
```bash
# 의존성 설치
pip install -r requirements.txt

# 메인 애플리케이션 실행
python splash.py
```

### 3. 웹 대시보드 직접 실행
```bash
python dashboard.py
# 브라우저에서 http://localhost:5001 접속
```

## 🧪 테스트

### ImageFX 단독 테스트
```bash
python tests/test_imagefx.py
```

## 📁 프로젝트 구조

```
danceauto/
├── 🎯 splash.py              # 메인 실행 파일
├── 🌐 dashboard.py           # 웹 대시보드
├── 🤖 run.py                 # 자동화 실행 스크립트
├── 🎨 imagefx_automation.py  # ImageFX 자동화
├── 🎬 kling_automation.py    # Kling AI 자동화
├── 📦 dist/                  # 빌드된 EXE 파일
├── 🧪 tests/                 # 테스트 스크립트
├── 🌐 templates/             # 웹 템플릿
└── 📥 downloads/             # 생성된 이미지 저장소
```

## ⚙️ 설정

### 프롬프트 설정
- **Image Prompt**: ImageFX에서 사용할 이미지 생성 프롬프트
- **Positive Prompt**: Kling AI 비디오 생성용 긍정적 프롬프트  
- **Negative Prompt**: Kling AI 비디오 생성용 부정적 프롬프트
- **Cycles**: 반복 실행할 사이클 수 (기본: 4회)

### 환경 요구사항
- Windows 10/11
- Chrome 브라우저
- Python 3.8+ (스크립트 실행 시)

## 📝 사용 가이드

1. **첫 실행**: Google 계정 로그인 필요
2. **프롬프트 설정**: 웹 대시보드에서 원하는 프롬프트 입력
3. **자동화 시작**: "자동화 시작" 버튼 클릭
4. **진행상황 모니터링**: 실시간 로그로 진행상황 확인
5. **결과 확인**: downloads 폴더에서 생성된 이미지 확인

## 🔧 기술 스택

- **Backend**: Python, Flask, Selenium
- **Frontend**: HTML, CSS, JavaScript
- **AI Services**: Google ImageFX, Kling AI
- **Build**: PyInstaller

## 📄 라이선스

MIT License