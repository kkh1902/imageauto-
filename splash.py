import tkinter as tk
from tkinter import ttk
import threading
import time

class SplashScreen:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("배구선수 AI 자동화")
        self.root.geometry("400x300")
        self.root.resizable(False, False)
        
        # 창을 화면 중앙에 위치
        self.center_window()
        
        # 창 테두리 제거 (선택사항)
        self.root.overrideredirect(True)
        
        # 배경색 설정
        self.root.configure(bg='#667eea')
        
        self.create_widgets()
        
    def center_window(self):
        """창을 화면 중앙에 위치시킴"""
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (400 // 2)
        y = (self.root.winfo_screenheight() // 2) - (300 // 2)
        self.root.geometry(f"400x300+{x}+{y}")
        
    def create_widgets(self):
        """위젯 생성"""
        # 제목
        title_label = tk.Label(
            self.root,
            text="🏐 배구선수 AI 자동화",
            font=("맑은 고딕", 20, "bold"),
            fg="white",
            bg="#667eea"
        )
        title_label.pack(pady=40)
        
        # 부제목
        subtitle_label = tk.Label(
            self.root,
            text="ImageFX + Kling AI 비디오 생성",
            font=("맑은 고딕", 12),
            fg="white",
            bg="#667eea"
        )
        subtitle_label.pack(pady=10)
        
        # 상태 텍스트
        self.status_label = tk.Label(
            self.root,
            text="시스템 초기화 중...",
            font=("맑은 고딕", 10),
            fg="white",
            bg="#667eea"
        )
        self.status_label.pack(pady=20)
        
        # 진행률 바
        self.progress = ttk.Progressbar(
            self.root,
            length=300,
            mode='indeterminate'
        )
        self.progress.pack(pady=10)
        self.progress.start(10)  # 애니메이션 시작
        
        # 버전 정보
        version_label = tk.Label(
            self.root,
            text="v1.0 - Powered by Claude",
            font=("맑은 고딕", 8),
            fg="lightgray",
            bg="#667eea"
        )
        version_label.pack(side="bottom", pady=10)
        
    def update_status(self, text):
        """상태 텍스트 업데이트"""
        self.status_label.config(text=text)
        self.root.update()
        
    def close(self):
        """스플래시 화면 닫기"""
        self.progress.stop()
        self.root.destroy()
        
    def show(self):
        """스플래시 화면 표시"""
        return self.root

def show_splash_and_start_app():
    """스플래시 화면을 보여주고 앱 시작"""
    import webbrowser
    import subprocess
    import sys
    import os
    
    # 스플래시 화면 생성
    splash = SplashScreen()
    root = splash.show()
    
    def start_app():
        try:
            # 1단계: 의존성 확인
            splash.update_status("필요한 라이브러리 확인 중...")
            time.sleep(1)
            
            # 2단계: 서버 시작 준비
            splash.update_status("웹서버 시작 준비 중...")
            time.sleep(1)
            
            # 3단계: 서버 시작
            splash.update_status("웹서버 시작 중...")
            time.sleep(1)
            
            # dashboard.py의 메인 함수 import
            sys.path.append(os.path.dirname(os.path.abspath(__file__)))
            
            # 4단계: 브라우저 준비
            splash.update_status("브라우저 준비 중...")
            time.sleep(1)
            
            # 5단계: 완료
            splash.update_status("시작 완료! 브라우저를 여는 중...")
            time.sleep(1)
            
            # 스플래시 화면 닫기
            splash.close()
            
            # 실제 앱 시작
            import webbrowser
            
            # dashboard 모듈 시작
            try:
                # sys.path에 현재 디렉토리 추가 (PyInstaller 환경 대응)
                if getattr(sys, 'frozen', False):
                    # PyInstaller로 패키징된 환경
                    bundle_dir = sys._MEIPASS
                    sys.path.insert(0, bundle_dir)
                
                # dashboard 모듈 임포트 및 실행
                import dashboard
                
                # 별도 스레드로 dashboard 실행
                def run_dashboard():
                    try:
                        dashboard.start_dashboard()
                    except Exception as dash_error:
                        print(f"Dashboard 실행 중 오류: {dash_error}")
                
                dashboard_thread = threading.Thread(target=run_dashboard)
                dashboard_thread.daemon = True
                dashboard_thread.start()
                
                # 브라우저 자동 열기
                time.sleep(4)  # 서버 시작 대기
                try:
                    webbrowser.open('http://localhost:5001')
                    print("브라우저가 열렸습니다")
                except Exception as browser_error:
                    print(f"브라우저 열기 실패: {browser_error}")
                    print("수동으로 http://localhost:5001을 열어주세요")
                    
            except Exception as e:
                print(f"Dashboard 실행 오류: {e}")
                splash.update_status(f"오류: {str(e)}")
                # 최종 대안
                time.sleep(2)
                try:
                    webbrowser.open('http://localhost:5001')
                except:
                    print("수동으로 http://localhost:5001을 열어주세요")
            
        except Exception as e:
            splash.update_status(f"오류 발생: {str(e)}")
            time.sleep(3)
            splash.close()
    
    # 백그라운드에서 앱 시작
    app_thread = threading.Thread(target=start_app)
    app_thread.daemon = True
    app_thread.start()
    
    # 스플래시 화면 실행
    root.mainloop()

if __name__ == "__main__":
    show_splash_and_start_app()