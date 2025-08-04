import os
import time
import pickle
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys


class KlingAutomation:
    def __init__(self, driver=None, profile_dir="selenium_profile"):
        self.driver = driver
        self.profile_dir = profile_dir
        self.cookies_file = "google_cookies.pkl"
        self.kling_cookies_file = "kling_cookies.pkl"
        self.positive_prompt = """The volleyball player stands confidently on the court, facing slightly toward the camera. She starts gently swaying her hips side to side in a playful, rhythmic motion. Her upper body remains relaxed and slightly leans with each sway to enhance the fluidity. As the rhythm builds, she shifts her weight from one leg to the other, making her hip movements wider and more pronounced. She adds small upward bounces with her knees to match the beat, creating a lively and natural flow. Her ponytail swings softly with the motion. The movements are lively, smooth, and natural, with realistic reactions from her uniform and hair, creating an energetic and joyful scene. Natural and realistic motion throughout."""
        self.negative_prompt = """blurry movements, jitter, unnatural hip motion, stiff body, disjointed limb motion, robotic movement, exaggerated facial expressions, facial distortions, unnatural clothing movement, incorrect upper body posture, slow motion, broken animation loops, cartoony motion"""
        
    def setup_driver(self):
        """Chrome 드라이버 설정 (ImageFX와 동일한 프로필 사용)"""
        if self.driver is None:
            options = webdriver.ChromeOptions()
            
            # 사용자 프로필 디렉토리 설정 (ImageFX와 동일)
            user_data_dir = os.path.join(os.getcwd(), self.profile_dir)
            options.add_argument(f"user-data-dir={user_data_dir}")
            
            # 기타 옵션
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_argument("--no-first-run")
            options.add_argument("--disable-extensions")
            options.add_argument("--disable-default-apps")
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            
            self.driver = webdriver.Chrome(options=options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
    def save_cookies(self, filename=None):
        """쿠키 저장"""
        if filename is None:
            filename = self.cookies_file
        cookies = self.driver.get_cookies()
        with open(filename, 'wb') as f:
            pickle.dump(cookies, f)
        print(f"쿠키 저장됨: {filename}")
            
    def load_cookies(self, filename=None):
        """쿠키 로드"""
        if filename is None:
            filename = self.cookies_file
        if os.path.exists(filename):
            with open(filename, 'rb') as f:
                cookies = pickle.load(f)
                for cookie in cookies:
                    try:
                        self.driver.add_cookie(cookie)
                    except:
                        pass
            print(f"쿠키 로드됨: {filename}")
            return True
        return False
        
    def check_kling_logged_in(self):
        """Kling AI 로그인 상태 확인"""
        try:
            login_status = self.driver.execute_script("""
                // 로그인 페이지에 있는지 확인
                const isLoginPage = window.location.href.includes('login') || 
                                   window.location.href.includes('auth');
                
                // 업로드 영역이 있는지 확인 (로그인 완료 후)
                const hasUploader = document.querySelector('.uploader') || 
                                   document.querySelector('input[type="file"]');
                
                return {
                    isLoginPage: isLoginPage,
                    hasUploader: !!hasUploader,
                    isLoggedIn: !isLoginPage && !!hasUploader
                };
            """)
            return login_status['isLoggedIn']
        except:
            return False
            
    def handle_kling_login(self):
        """Kling AI 로그인 처리"""
        try:
            print("Kling AI 로그인 상태 확인 중...")
            
            # Kling AI 페이지는 이미 열려있음 (upload_to_kling_ai에서 이동함)
            # 먼저 Kling AI 쿠키 로드 시도
            if os.path.exists(self.kling_cookies_file):
                print("저장된 Kling AI 쿠키를 로드합니다...")
                if self.load_cookies(self.kling_cookies_file):
                    self.driver.refresh()
                    time.sleep(5)
                    
                    # 로그인 상태 확인
                    if self.check_kling_logged_in():
                        print("이미 Kling AI에 로그인되어 있습니다.")
                        return True
            
            # Google 로그인 버튼 클릭 시도
            google_login_button = self.driver.execute_script("""
                // Google 로그인 버튼 찾기
                const googleButtons = document.querySelectorAll('button');
                for (let btn of googleButtons) {
                    if (btn.textContent.includes('Google') || 
                        btn.innerHTML.includes('google') ||
                        btn.getAttribute('aria-label')?.includes('Google')) {
                        return btn;
                    }
                }
                
                // 다른 방법: 아이콘으로 찾기
                const allButtons = document.querySelectorAll('button, a');
                for (let elem of allButtons) {
                    const svg = elem.querySelector('svg');
                    if (svg && svg.innerHTML.includes('google')) {
                        return elem;
                    }
                }
                
                return null;
            """)
            
            if google_login_button:
                print("Google 로그인 버튼을 찾았습니다.")
                google_login_button.click()
                time.sleep(5)
                
                # Google 인증 창 처리
                self.handle_google_auth()
                return True
                
            else:
                # 로그인 상태 재확인
                if self.check_kling_logged_in():
                    print("이미 로그인되어 있습니다.")
                    return True
                else:
                    print("Google 로그인 버튼을 찾을 수 없습니다.")
                    return False
                    
        except Exception as e:
            print(f"Kling AI 로그인 처리 중 오류: {str(e)}")
            return False
            
    def login_if_needed(self):
        """필요한 경우 로그인"""
        if not self.check_kling_logged_in():
            return self.handle_kling_login()
        else:
            print("이미 Kling AI에 로그인되어 있습니다.")
            return True
            
    def handle_google_auth(self):
        """Google 인증 창 처리"""
        try:
            print("Google 인증 창 처리 중...")
            time.sleep(3)
            
            # 현재 열린 창 확인
            window_handles = self.driver.window_handles
            print(f"현재 열린 창 수: {len(window_handles)}")
            
            if len(window_handles) > 1:
                # 새 창으로 전환
                self.driver.switch_to.window(window_handles[-1])
                print("Google 인증 창으로 전환")
                
                # Google 쿠키 로드
                if os.path.exists(self.cookies_file):
                    print("저장된 Google 쿠키를 로드합니다...")
                    # Google 계정 페이지로 이동
                    self.driver.get("https://accounts.google.com")
                    time.sleep(2)
                    self.load_cookies(self.cookies_file)
                    self.driver.refresh()
                    time.sleep(3)
                
                # 계정 선택 화면이 나타나는 경우
                account_selected = self.driver.execute_script("""
                    // 첫 번째 계정 선택 (이메일이 표시된 div 클릭)
                    const accounts = document.querySelectorAll('[data-identifier]');
                    if (accounts.length > 0) {
                        console.log('계정 찾음:', accounts[0].getAttribute('data-identifier'));
                        accounts[0].click();
                        return true;
                    }
                    
                    // 대안: 이메일이 표시된 div 클릭
                    const emailDivs = document.querySelectorAll('div[data-email]');
                    if (emailDivs.length > 0) {
                        console.log('이메일 div 찾음:', emailDivs[0].getAttribute('data-email'));
                        emailDivs[0].click();
                        return true;
                    }
                    
                    // 다른 대안: data-identifier를 포함한 모든 요소
                    const allElements = document.querySelectorAll('*[data-identifier]');
                    if (allElements.length > 0) {
                        console.log('data-identifier 요소 찾음');
                        allElements[0].click();
                        return true;
                    }
                    
                    return false;
                """)
                
                if account_selected:
                    print("Google 계정 선택 완료")
                    time.sleep(5)  # 인증 처리 대기
                else:
                    print("Google 계정 선택 화면이 없거나 이미 로그인되어 있습니다.")
                
                # 창이 자동으로 닫혔는지 확인
                time.sleep(2)
                window_handles = self.driver.window_handles
                if len(window_handles) == 1:
                    print("Google 인증 창이 자동으로 닫혔습니다.")
                else:
                    # 원래 창으로 돌아가기
                    self.driver.switch_to.window(window_handles[0])
                
            # 로그인 완료 대기
            self.wait_for_kling_login()
            
        except Exception as e:
            print(f"Google 인증 창 처리 중 오류: {str(e)}")
            # 원래 창으로 돌아가기
            try:
                self.driver.switch_to.window(self.driver.window_handles[0])
            except:
                pass
                
    def wait_for_kling_login(self):
        """Kling AI 로그인 완료 대기"""
        print("Kling AI 로그인 완료 대기 중...")
        for i in range(30):  # 30초 대기
            try:
                if self.check_kling_logged_in():
                    print("Kling AI 로그인 완료!")
                    # 로그인 완료 후 Kling AI 쿠키 저장
                    self.save_cookies(self.kling_cookies_file)
                    break
                else:
                    print(f"로그인 진행 중... ({i+1}/30)")
                    
                time.sleep(1)
                
            except Exception as e:
                print(f"로그인 상태 확인 중 오류: {e}")
                time.sleep(1)
                continue
                
    def upload_to_kling_ai(self, image_paths):
        """Kling AI에 이미지 업로드"""
        try:
            print("Kling AI로 이동 중...")
            self.driver.get("https://app.klingai.com/global/image-to-video/frame-mode/new?ra=4")
            time.sleep(5)
            
            # Kling AI 로그인 확인 및 처리
            self.handle_kling_login()
            
            # 첫 번째 이미지만 업로드 (테스트용)
            if image_paths and len(image_paths) > 0:
                first_image = image_paths[0]
                print(f"첫 번째 이미지 업로드: {first_image}")
                
                # 파일 업로드 input 찾기
                file_input = self.driver.execute_script("""
                    const fileInput = document.querySelector('input[type="file"][accept*=".jpg"]');
                    if (fileInput) {
                        console.log('파일 입력 찾음');
                        return fileInput;
                    }
                    return null;
                """)
                
                if file_input:
                    # 파일 경로를 절대 경로로 변환
                    abs_path = os.path.abspath(first_image)
                    print(f"절대 경로: {abs_path}")
                    
                    # 파일 업로드
                    file_input.send_keys(abs_path)
                    print("이미지 업로드 완료!")
                    time.sleep(5)
                    
                    # 업로드 완료 대기
                    self.wait_for_upload_complete()
                    
                    # Positive prompt 입력
                    self.input_positive_prompt()
                    
                    # Negative prompt 입력
                    self.input_negative_prompt()
                    
                    # Generate 버튼 클릭
                    self.click_generate_button()
                    
                else:
                    print("파일 업로드 input을 찾을 수 없습니다.")
                    
        except Exception as e:
            print(f"Kling AI 업로드 중 오류: {str(e)}")
            
    def wait_for_upload_complete(self):
        """업로드 완료 대기"""
        print("업로드 완료 대기 중...")
        for i in range(30):  # 30초 대기
            try:
                # 업로드 진행 상태 확인
                upload_status = self.driver.execute_script("""
                    // 업로딩 중인지 확인
                    const uploading = document.querySelector('.uploading');
                    const isUploading = uploading && uploading.style.display !== 'none';
                    
                    // 업로드된 이미지가 있는지 확인
                    const uploadedImage = document.querySelector('img[src*="http"]');
                    
                    console.log('업로딩 중:', isUploading);
                    console.log('업로드된 이미지:', !!uploadedImage);
                    
                    return {
                        isUploading: isUploading,
                        hasImage: !!uploadedImage
                    };
                """)
                
                if not upload_status['isUploading'] and upload_status['hasImage']:
                    print("업로드 완료!")
                    break
                elif upload_status['isUploading']:
                    print(f"업로드 중... ({i+1}/30)")
                else:
                    print(f"업로드 상태 확인 중... ({i+1}/30)")
                    
                time.sleep(1)
                
            except Exception as e:
                print(f"업로드 상태 확인 중 오류: {e}")
                time.sleep(1)
                continue
                
    def input_positive_prompt(self):
        """Positive prompt 입력"""
        try:
            print("Positive prompt 입력 중...")
            import pyperclip
            
            # contenteditable div 찾기 (tiptap 에디터)
            prompt_input = self.driver.execute_script("""
                // contenteditable div로 찾기 (첫 번째 것)
                const editables = document.querySelectorAll('div[contenteditable="true"][role="textbox"]');
                console.log('찾은 contenteditable 요소 개수:', editables.length);
                
                if (editables.length > 0) {
                    console.log('첫 번째 contenteditable을 Positive prompt로 사용');
                    return editables[0];
                }
                
                // tiptap 클래스로 찾기
                const tiptapEditors = document.querySelectorAll('.tiptap');
                if (tiptapEditors.length > 0) {
                    console.log('첫 번째 tiptap 에디터를 Positive prompt로 사용');
                    return tiptapEditors[0];
                }
                
                // ProseMirror 클래스로 찾기
                const proseMirrors = document.querySelectorAll('.ProseMirror');
                if (proseMirrors.length > 0) {
                    console.log('첫 번째 ProseMirror 에디터를 Positive prompt로 사용');
                    return proseMirrors[0];
                }
                
                return null;
            """)
            
            if prompt_input:
                # 클립보드에 텍스트 복사
                pyperclip.copy(self.positive_prompt)
                print(f"클립보드에 복사됨: {self.positive_prompt[:50]}...")
                
                # 요소 클릭하여 포커스
                self.driver.execute_script("arguments[0].click(); arguments[0].focus();", prompt_input)
                time.sleep(0.5)
                
                # 기존 내용 모두 선택 후 삭제
                prompt_input.send_keys(Keys.CONTROL + "a")
                time.sleep(0.2)
                prompt_input.send_keys(Keys.DELETE)
                time.sleep(0.3)
                
                # 클립보드에서 붙여넣기
                prompt_input.send_keys(Keys.CONTROL + "v")
                time.sleep(1)
                
                print(f"Positive prompt 입력 완료!")
                
                # 입력된 내용 확인
                entered_text = self.driver.execute_script("""
                    const element = arguments[0];
                    return element.textContent || element.innerText || '';
                """, prompt_input)
                
                print(f"입력된 길이: {len(entered_text)} 문자")
                time.sleep(2)
            else:
                print("Positive prompt 입력 필드를 찾을 수 없습니다.")
                
        except Exception as e:
            print(f"Positive prompt 입력 중 오류: {str(e)}")
            
    def input_negative_prompt(self):
        """Negative prompt 입력"""
        try:
            print("Negative prompt 입력 중...")
            import pyperclip
            
            # Negative prompt 입력 필드 찾기 (두 번째 contenteditable)
            negative_input = self.driver.execute_script("""
                // contenteditable div로 찾기 (두 번째 것)
                const editables = document.querySelectorAll('div[contenteditable="true"][role="textbox"]');
                console.log('찾은 contenteditable 요소 개수:', editables.length);
                
                if (editables.length > 1) {
                    console.log('두 번째 contenteditable을 Negative prompt로 사용');
                    return editables[1];
                }
                
                // tiptap 클래스로 찾기 (두 번째)
                const tiptapEditors = document.querySelectorAll('.tiptap');
                if (tiptapEditors.length > 1) {
                    console.log('두 번째 tiptap 에디터를 Negative prompt로 사용');
                    return tiptapEditors[1];
                }
                
                // ProseMirror 클래스로 찾기 (두 번째)
                const proseMirrors = document.querySelectorAll('.ProseMirror');
                if (proseMirrors.length > 1) {
                    console.log('두 번째 ProseMirror 에디터를 Negative prompt로 사용');
                    return proseMirrors[1];
                }
                
                return null;
            """)
            
            if negative_input:
                # 클립보드에 텍스트 복사
                pyperclip.copy(self.negative_prompt)
                print(f"클립보드에 복사됨: {self.negative_prompt[:50]}...")
                
                # 요소 클릭하여 포커스
                self.driver.execute_script("arguments[0].click(); arguments[0].focus();", negative_input)
                time.sleep(0.5)
                
                # 기존 내용 모두 선택 후 삭제
                negative_input.send_keys(Keys.CONTROL + "a")
                time.sleep(0.2)
                negative_input.send_keys(Keys.DELETE)
                time.sleep(0.3)
                
                # 클립보드에서 붙여넣기
                negative_input.send_keys(Keys.CONTROL + "v")
                time.sleep(1)
                
                print(f"Negative prompt 입력 완료!")
                
                # 입력된 내용 확인
                entered_text = self.driver.execute_script("""
                    const element = arguments[0];
                    return element.textContent || element.innerText || '';
                """, negative_input)
                
                print(f"입력된 길이: {len(entered_text)} 문자")
                time.sleep(2)
            else:
                print("Negative prompt 입력 필드를 찾을 수 없습니다.")
                
        except Exception as e:
            print(f"Negative prompt 입력 중 오류: {str(e)}")
            
    def click_generate_button(self):
        """Generate 버튼 클릭"""
        try:
            print("Generate 버튼 클릭 중...")
            
            # Generate 버튼 찾기
            generate_button = self.driver.execute_script("""
                // Generate 버튼 찾기 - 여러 방법으로 시도
                
                // 1. 텍스트로 찾기
                const allButtons = document.querySelectorAll('button');
                for (let btn of allButtons) {
                    const text = btn.textContent || btn.innerText || '';
                    if (text.includes('Generate') || text.includes('생성') || text.includes('제작')) {
                        console.log('Generate 버튼을 텍스트로 찾음:', text);
                        return btn;
                    }
                }
                
                // 2. 클래스명으로 찾기 (제공된 HTML 구조 기반)
                const criticalButton = document.querySelector('button.generic-button.critical.large');
                if (criticalButton && criticalButton.textContent.includes('Generate')) {
                    console.log('Generate 버튼을 클래스로 찾음');
                    return criticalButton;
                }
                
                // 3. data-v 속성으로 찾기
                const dataVButtons = document.querySelectorAll('button[data-v-33ee88cb]');
                for (let btn of dataVButtons) {
                    if (btn.textContent.includes('Generate')) {
                        console.log('Generate 버튼을 data-v 속성으로 찾음');
                        return btn;
                    }
                }
                
                // 4. 특정 스타일을 가진 버튼 찾기
                const styledButtons = document.querySelectorAll('button[style*="--generic-button"]');
                for (let btn of styledButtons) {
                    if (btn.textContent.includes('Generate')) {
                        console.log('Generate 버튼을 스타일로 찾음');
                        return btn;
                    }
                }
                
                console.log('Generate 버튼을 찾을 수 없음');
                return null;
            """)
            
            if generate_button:
                print("Generate 버튼 찾음!")
                
                # 버튼이 클릭 가능한지 확인
                is_clickable = self.driver.execute_script("""
                    const btn = arguments[0];
                    return !btn.disabled && btn.offsetParent !== null;
                """, generate_button)
                
                if is_clickable:
                    # 버튼 클릭
                    self.driver.execute_script("arguments[0].click();", generate_button)
                    print("[SUCCESS] Generate 버튼 클릭 완료!")
                    print("비디오 생성이 시작되었습니다. 생성 완료까지 기다려주세요.")
                    time.sleep(2)
                else:
                    print("Generate 버튼이 비활성화되어 있거나 클릭할 수 없습니다.")
                    print("모든 필수 입력 사항이 완료되었는지 확인하세요.")
            else:
                print("Generate 버튼을 찾을 수 없습니다.")
                print("페이지를 확인하여 수동으로 Generate 버튼을 클릭하세요.")
                
        except Exception as e:
            print(f"Generate 버튼 클릭 중 오류: {str(e)}")