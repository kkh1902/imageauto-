import os
import time
import pickle
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException
import requests
from datetime import datetime


class ImageFXAutomation:
    def __init__(self, profile_dir="selenium_profile"):
        self.profile_dir = profile_dir
        self.driver = None
        self.cookies_file = "google_cookies.pkl"
        
    def setup_driver(self):
        """Chrome 드라이버 설정 with persistent profile"""
        options = webdriver.ChromeOptions()
        
        # 사용자 프로필 디렉토리 설정 (로그인 상태 유지) - 고정된 하나의 프로필 사용
        user_data_dir = os.path.join(os.getcwd(), self.profile_dir)
        options.add_argument(f"user-data-dir={user_data_dir}")
        
        # 기타 옵션
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--no-first-run")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-default-apps")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # 다운로드 디렉토리 설정
        download_dir = os.path.join(os.getcwd(), "downloads")
        if not os.path.exists(download_dir):
            os.makedirs(download_dir)
            
        prefs = {
            "download.default_directory": download_dir,
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True
        }
        options.add_experimental_option("prefs", prefs)
        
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
        
    def login_if_needed(self):
        """필요한 경우 Google 로그인"""
        # 먼저 ImageFX로 바로 가서 로그인 상태 확인
        print("로그인 상태 확인 중...")
        self.driver.get("https://labs.google/fx/ko/tools/image-fx")
        time.sleep(5)
        
        # 로그인 페이지로 리다이렉트되었는지 확인
        current_url = self.driver.current_url
        if "accounts.google.com" in current_url:
            print("로그인이 필요합니다.")
            print("자동으로 30초 대기 후 진행합니다...")
            time.sleep(30)
            
            # 로그인 후 다시 ImageFX로 이동
            self.driver.get("https://labs.google/fx/ko/tools/image-fx")
            time.sleep(5)
            return True
        else:
            print("이미 로그인되어 있습니다.")
            return True
        
    def navigate_to_imagefx(self):
        """ImageFX 페이지로 이동"""
        # 이미 ImageFX 페이지에 있으면 스킵
        current_url = self.driver.current_url
        if "image-fx" in current_url and "labs.google" in current_url:
            print("이미 ImageFX 페이지에 있습니다.")
        else:
            print("ImageFX 페이지로 이동 중...")
            self.driver.get("https://labs.google/fx/ko/tools/image-fx")
            time.sleep(10)  # 페이지 완전 로딩 대기
            
        # 세로 모드로 설정
        self.set_portrait_mode()
        
    def set_portrait_mode(self):
        """세로 모드로 변경"""
        print("세로 모드로 변경 중...")
        
        # 페이지가 완전히 로드될 때까지 대기
        time.sleep(3)
        
        aspect_ratio_success = self.driver.execute_script("""
            // 다양한 방법으로 가로세로 비율 버튼 찾기
            
            // 1. role="combobox"인 버튼 중 텍스트 확인
            const aspectButtons = document.querySelectorAll('button[role="combobox"]');
            for (let btn of aspectButtons) {
                const text = btn.textContent || btn.innerText || '';
                console.log('Combobox 버튼 텍스트:', text);
                if (text.includes('가로세로') || text.includes('비율') || 
                    text.includes('16:9') || text.includes('9:16') ||
                    text.includes('Aspect') || text.includes('ratio')) {
                    console.log('가로세로 비율 버튼 찾음 (combobox)');
                    btn.click();
                    return true;
                }
            }
            
            // 2. 모든 버튼 중에서 아이콘이나 텍스트로 찾기
            const allButtons = document.querySelectorAll('button');
            for (let btn of allButtons) {
                const text = btn.textContent || btn.innerText || '';
                const ariaLabel = btn.getAttribute('aria-label') || '';
                
                // 아이콘 확인
                const icon = btn.querySelector('i');
                const iconText = icon ? icon.textContent : '';
                
                if (text.includes('16:9') || text.includes('9:16') ||
                    ariaLabel.includes('aspect') || ariaLabel.includes('ratio') ||
                    iconText.includes('aspect_ratio')) {
                    console.log('가로세로 비율 버튼 찾음 (일반 버튼):', text || ariaLabel);
                    btn.click();
                    return true;
                }
            }
            
            // 3. 특정 클래스로 찾기
            const specificButton = document.querySelector('button.sc-7d2e2cf5-1[role="combobox"]');
            if (specificButton) {
                console.log('특정 클래스로 가로세로 비율 버튼 찾음');
                specificButton.click();
                return true;
            }
            
            console.log('가로세로 비율 버튼을 찾을 수 없음');
            return false;
        """)
        
        if aspect_ratio_success:
            time.sleep(1)  # 드롭다운 열리기 대기
            
            # 세로 모드 옵션 선택
            portrait_success = self.driver.execute_script("""
                // 세로 모드 옵션 찾기 - 더 광범위한 검색
                
                // 1. role="option"인 요소들
                const options = document.querySelectorAll('[role="option"]');
                console.log('옵션 개수:', options.length);
                
                for (let option of options) {
                    const text = option.textContent || option.innerText || '';
                    console.log('옵션 텍스트:', text);
                    if (text.includes('세로') || text.includes('9:16') || 
                        text.includes('Portrait') || text.includes('portrait')) {
                        console.log('세로 모드 옵션 찾음:', text);
                        option.click();
                        return true;
                    }
                }
                
                // 2. 드롭다운 메뉴 아이템들
                const menuItems = document.querySelectorAll('[data-radix-collection-item], .radix-select-item, [role="menuitem"]');
                for (let item of menuItems) {
                    const text = item.textContent || item.innerText || '';
                    if (text.includes('9:16') || text.includes('세로')) {
                        console.log('메뉴 아이템으로 세로 모드 찾음:', text);
                        item.click();
                        return true;
                    }
                }
                
                // 3. 리스트 아이템들
                const listItems = document.querySelectorAll('li');
                for (let item of listItems) {
                    const text = item.textContent || item.innerText || '';
                    if (text === '9:16' || text.includes('세로 모드')) {
                        console.log('리스트 아이템으로 세로 모드 찾음:', text);
                        item.click();
                        return true;
                    }
                }
                
                // 4. 모든 클릭 가능한 요소 중에서 9:16 텍스트 찾기
                const allClickable = document.querySelectorAll('div[tabindex], span[tabindex], button, a');
                for (let elem of allClickable) {
                    const text = elem.textContent || elem.innerText || '';
                    if (text.trim() === '9:16' || text.includes('세로 모드')) {
                        console.log('클릭 가능한 요소로 세로 모드 찾음:', text);
                        elem.click();
                        return true;
                    }
                }
                
                console.log('세로 모드 옵션을 찾을 수 없음');
                return false;
            """)
            
            if portrait_success:
                print("세로 모드 설정 완료")
                time.sleep(2)
            else:
                print("세로 모드 옵션을 찾을 수 없습니다.")
        else:
            print("가로세로 비율 버튼을 찾을 수 없습니다.")
            
    def generate_image(self, prompt):
        """이미지 생성"""
        try:
            print("프롬프트 입력 필드 찾는 중...")
            
            # 정확한 텍스트 입력 필드 찾기 (실제 HTML 구조 기반)
            prompt_input = self.driver.execute_script("""
                // 정확한 선택자로 텍스트 입력 영역 찾기
                const textbox = document.querySelector('div[role="textbox"][contenteditable="true"]');
                if (textbox) {
                    console.log('텍스트박스 찾음:', textbox);
                    return textbox;
                }
                
                // 대안: data-slate-editor 속성을 가진 요소 찾기
                const slateEditor = document.querySelector('div[data-slate-editor="true"]');
                if (slateEditor) {
                    console.log('Slate 에디터 찾음:', slateEditor);
                    return slateEditor;
                }
                
                // 대안: 클래스명으로 찾기
                const textElement = document.querySelector('.sc-2725bd1-0.cteBvX');
                if (textElement) {
                    console.log('클래스로 찾음:', textElement);
                    return textElement;
                }
                
                return null;
            """)
                
            if not prompt_input:
                print("프롬프트 입력 필드를 찾을 수 없습니다.")
                return False
                
            print("프롬프트 입력 필드 찾음")
            
            # 직접 타이핑 방식으로 텍스트 입력
            self.direct_typing_input(prompt_input, prompt)
            
            print(f"프롬프트 입력됨: {prompt[:50]}...")
            time.sleep(2)
            
            # 카지노 버튼(상식 여행) 정확히 찾기 및 클릭
            print("생성 버튼(상식 여행) 찾는 중...")
            
            generate_success = self.driver.execute_script("""
                // 정확한 카지노 버튼 찾기 - 더 구체적으로
                const casinoButton = document.querySelector('button.sc-7d2e2cf5-1.hhaFVo.sc-2519865f-4.kdkDdJ');
                if (casinoButton) {
                    console.log('정확한 클래스로 카지노 버튼 찾음');
                    casinoButton.scrollIntoView();
                    casinoButton.click();
                    return true;
                }
                
                // 대안: casino 아이콘이 있는 버튼
                const allButtons = document.querySelectorAll('button');
                for (let btn of allButtons) {
                    const icon = btn.querySelector('i');
                    if (icon && icon.textContent === 'casino') {
                        console.log('casino 아이콘으로 버튼 찾음');
                        btn.scrollIntoView();
                        btn.click();
                        return true;
                    }
                }
                
                // 대안: "상식 여행" 텍스트가 있는 버튼
                for (let btn of allButtons) {
                    if (btn.textContent.includes('상식 여행')) {
                        console.log('상식 여행 텍스트로 버튼 찾음');
                        btn.scrollIntoView();
                        btn.click();
                        return true;
                    }
                }
                
                console.log('카지노 버튼을 찾을 수 없음');
                return false;
            """)
            
            if generate_success:
                print("생성 버튼(상식 여행) 클릭 성공")
            else:
                print("생성 버튼을 찾을 수 없습니다. 10초 대기 후 진행합니다.")
                time.sleep(10)
                    
            # 이미지 생성 상태 확인 및 대기
            print("이미지 생성 상태 확인 중...")
            
            # 실제 생성된 이미지가 나타날 때까지 대기
            for i in range(120):  # 최대 120초 대기 (2분)
                try:
                    # 생성 완료 상태 및 실제 이미지 확인
                    generation_status = self.driver.execute_script("""
                        // "더 생성하기" 버튼 확인
                        const generateMoreBtn = Array.from(document.querySelectorAll('button')).find(btn => 
                            btn.textContent.includes('더 생성하기') || 
                            btn.textContent.includes('Generate more') ||
                            btn.innerHTML.includes('refresh')
                        );
                        
                        // 다양한 방법으로 이미지 찾기
                        const allImages = document.querySelectorAll('img');
                        const canvases = document.querySelectorAll('canvas');
                        
                        // 실제 생성된 이미지 확인 (여러 조건)
                        const generatedImages = Array.from(allImages).filter(img => {
                            if (!img.src || !img.complete) return false;
                            
                            // 크기 조건
                            const hasSize = img.naturalWidth > 100 && img.naturalHeight > 100;
                            
                            // URL 조건 (더 관대하게)
                            const hasValidSrc = img.src.startsWith('http') || img.src.startsWith('data:');
                            
                            // 제외할 이미지들
                            const isNotIcon = !img.src.includes('icon') && 
                                            !img.src.includes('logo') && 
                                            !img.src.includes('button') &&
                                            !img.alt?.includes('icon');
                            
                            return hasSize && hasValidSrc && isNotIcon;
                        });
                        
                        // 캔버스 요소도 확인
                        const validCanvases = Array.from(canvases).filter(canvas => 
                            canvas.width > 100 && canvas.height > 100
                        );
                        
                        // 이미지가 포함된 컨테이너 확인
                        const imageContainers = document.querySelectorAll('.sc-d90fd836-2, .sc-fcc22c00-1');
                        const hasImageContainers = imageContainers.length > 0;
                        
                        console.log('총 이미지:', allImages.length);
                        console.log('필터된 이미지:', generatedImages.length);
                        console.log('캔버스:', validCanvases.length);
                        console.log('이미지 컨테이너:', imageContainers.length);
                        
                        return {
                            hasGenerateButton: !!generateMoreBtn,
                            imageCount: generatedImages.length,
                            canvasCount: validCanvases.length,
                            hasRealImages: generatedImages.length > 0 || validCanvases.length > 0,
                            totalImages: allImages.length,
                            hasContainers: hasImageContainers
                        };
                    """)
                    
                    if generation_status['hasGenerateButton'] and generation_status['hasRealImages']:
                        print(f"이미지 생성 완료! (이미지 {generation_status['imageCount']}개, 캔버스 {generation_status['canvasCount']}개 발견)")
                        break
                    elif generation_status['hasGenerateButton']:
                        print(f"생성 버튼은 있지만 이미지 로딩 중... ({i+1}/120) - 총 이미지: {generation_status['totalImages']}")
                    else:
                        print(f"생성 중... ({i+1}/120) - 총 이미지: {generation_status['totalImages']}")
                    
                    # 30초마다 현재 페이지 상태 출력
                    if (i + 1) % 30 == 0:
                        print(f"현재 상태: 생성버튼={generation_status['hasGenerateButton']}, 이미지={generation_status['imageCount']}, 캔버스={generation_status['canvasCount']}")
                    
                    time.sleep(1)
                    
                except Exception as e:
                    print(f"상태 확인 중 오류: {e}")
                    time.sleep(1)
                    continue
            
            return True
            
        except Exception as e:
            print(f"이미지 생성 중 오류: {str(e)}")
            return False
            
    def direct_typing_input(self, element, text):
        """직접 타이핑 방식으로 텍스트 입력"""
        try:
            print("직접 타이핑 방식으로 텍스트 입력 시도...")
            
            # 먼저 웹엘리먼트로 변환 (JavaScript 객체인 경우)
            if not hasattr(element, 'send_keys'):
                # JavaScript에서 반환된 요소를 Selenium WebElement로 찾기
                element = self.driver.execute_script("""
                    const textbox = document.querySelector('div[role="textbox"][contenteditable="true"]');
                    if (textbox) return textbox;
                    
                    const slateEditor = document.querySelector('div[data-slate-editor="true"]');
                    if (slateEditor) return slateEditor;
                    
                    const textElement = document.querySelector('.sc-2725bd1-0.cteBvX');
                    if (textElement) return textElement;
                    
                    return null;
                """)
                
                if not element:
                    print("WebElement를 찾을 수 없습니다.")
                    return False
            
            # 요소 클릭하여 포커스
            try:
                element.click()
                time.sleep(0.3)
            except:
                # JavaScript로 클릭 시도
                self.driver.execute_script("arguments[0].click(); arguments[0].focus();", element)
                time.sleep(0.3)
            
            # 기존 내용 모두 선택 후 삭제
            try:
                element.send_keys(Keys.CONTROL + "a")
                time.sleep(0.2)
                element.send_keys(Keys.DELETE)
                time.sleep(0.3)
            except:
                # JavaScript로 내용 클리어
                self.driver.execute_script("""
                    const element = arguments[0];
                    element.innerHTML = '';
                    element.textContent = '';
                    if (element.value !== undefined) element.value = '';
                """, element)
                time.sleep(0.3)
            
            # 텍스트를 작은 덩어리로 나누어 빠르게 입력
            print(f"텍스트 입력 시작: {text}")
            chunk_size = 5  # 5글자씩 입력
            for i in range(0, len(text), chunk_size):
                chunk = text[i:i+chunk_size]
                try:
                    element.send_keys(chunk)
                    time.sleep(0.02)  # 각 덩어리당 20ms 지연 (더 빠르게)
                except:
                    # 문제가 있는 경우 한 글자씩 입력
                    for char in chunk:
                        try:
                            element.send_keys(char)
                            time.sleep(0.01)  # 한 글자당 10ms
                        except:
                            self.driver.execute_script("""
                                const element = arguments[0];
                                const char = arguments[1];
                                element.textContent += char;
                                element.dispatchEvent(new Event('input', { bubbles: true }));
                            """, element, char)
                            time.sleep(0.01)
            
            print(f"직접 타이핑 완료: {text[:50]}...")
            time.sleep(0.5)
            
            # 입력 이벤트 강제 발생
            self.driver.execute_script("""
                const element = arguments[0];
                element.dispatchEvent(new Event('input', { bubbles: true }));
                element.dispatchEvent(new Event('change', { bubbles: true }));
            """, element)
            
            time.sleep(0.5)
            
            # 입력된 내용 확인
            entered_text = self.driver.execute_script("""
                const element = arguments[0];
                return element.textContent || element.value || element.innerText || '';
            """, element)
            
            print(f"직접 타이핑으로 입력된 텍스트: '{entered_text.strip()}'")
            
            # 텍스트가 포함되어 있는지 확인 (정확히 일치하지 않아도 주요 내용이 있으면 성공으로 간주)
            if len(entered_text.strip()) > 10 and text[:20] in entered_text:
                print("[SUCCESS] 직접 타이핑 방식 성공!")
                return True
            else:
                print("[FAILED] 직접 타이핑 방식 실패")
                print(f"예상 텍스트 포함: '{text[:20]}'")
                print(f"실제 입력된 텍스트: '{entered_text.strip()}'")
                return False
                
        except Exception as e:
            print(f"직접 타이핑 방식 오류: {str(e)}")
            return False
    
    # Removed clipboard paste method as requested - using direct typing instead
            
    def save_generated_images(self):
        """생성된 이미지 저장"""
        try:
            print("생성된 이미지 찾는 중...")
            
            # JavaScript로 생성된 이미지 찾기 (단순하고 확실한 방법)
            image_info = self.driver.execute_script("""
                const images = [];
                
                // 모든 이미지 확인하되 4개만 저장
                const allImages = document.querySelectorAll('img');
                
                console.log('전체 이미지 개수:', allImages.length);
                
                for (let img of allImages) {
                    if (images.length >= 4) break; // 4개만 저장
                    
                    if (img.src && img.complete && 
                        img.naturalWidth > 400 && img.naturalHeight > 400) {
                        
                        // Google 서버 이미지이고 아이콘이 아닌 것만
                        const isGoogleImage = img.src.includes('googleusercontent.com') || 
                                            img.src.includes('gstatic.com') ||
                                            img.src.startsWith('data:image');
                        
                        const isNotIcon = !img.src.includes('icon') && 
                                        !img.src.includes('logo') && 
                                        !img.src.includes('button') &&
                                        !img.alt?.includes('icon');
                        
                        if (isGoogleImage && isNotIcon) {
                            images.push({
                                type: 'volleyball_generated',
                                src: img.src,
                                index: `volleyball_${images.length}`,
                                width: img.naturalWidth,
                                height: img.naturalHeight
                            });
                            console.log(`배구선수 이미지 추가: ${img.naturalWidth}x${img.naturalHeight}`);
                        }
                    }
                }
                
                console.log('최종 배구선수 이미지 개수:', images.length);
                return images;
            """)
            
            if not image_info:
                print("생성된 이미지를 찾을 수 없습니다.")
                print("10초 더 대기 후 다시 시도합니다...")
                time.sleep(10)
                return []
                
            # 이미지 저장
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            saved_count = 0
            saved_paths = []
            
            print(f"발견된 이미지: {len(image_info)}개")
            
            for idx, img_data in enumerate(image_info):
                try:
                    img_src = img_data['src']
                    img_type = img_data['type']
                    
                    # 이미지 다운로드
                    if img_src.startswith("data:"):
                        # Base64 이미지 처리
                        import base64
                        img_data_b64 = img_src.split(",")[1]
                        img_bytes = base64.b64decode(img_data_b64)
                        
                        filename = f"volleyball_{timestamp}_{idx}_{img_type}.png"
                        filepath = os.path.join("downloads", filename)
                        
                        with open(filepath, "wb") as f:
                            f.write(img_bytes)
                            
                        saved_count += 1
                        saved_paths.append(filepath)
                        print(f"이미지 저장됨: {filename}")
                        
                    else:
                        # URL 이미지 다운로드
                        response = requests.get(img_src)
                        if response.status_code == 200:
                            filename = f"volleyball_{timestamp}_{idx}_{img_type}.png"
                            filepath = os.path.join("downloads", filename)
                            
                            with open(filepath, "wb") as f:
                                f.write(response.content)
                                
                            saved_count += 1
                            saved_paths.append(filepath)
                            print(f"이미지 저장됨: {filename}")
                        else:
                            print(f"이미지 다운로드 실패: {response.status_code}")
                    
                except Exception as e:
                    print(f"이미지 저장 중 오류: {str(e)}")
                    continue
                    
            print(f"총 {saved_count}개 이미지 저장 완료")
            return saved_paths
            
        except Exception as e:
            print(f"이미지 저장 중 오류: {str(e)}")
            return []
            
    def clear_downloads_folder(self):
        """downloads 폴더의 모든 이미지 삭제"""
        try:
            download_dir = os.path.join(os.getcwd(), "downloads")
            if os.path.exists(download_dir):
                # 지원하는 이미지 확장자
                image_extensions = ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp']
                
                # downloads 폴더의 모든 파일 확인
                for filename in os.listdir(download_dir):
                    file_path = os.path.join(download_dir, filename)
                    
                    # 파일인지 확인하고 이미지 파일인지 확인
                    if os.path.isfile(file_path):
                        file_ext = os.path.splitext(filename)[1].lower()
                        if file_ext in image_extensions:
                            try:
                                os.remove(file_path)
                                print(f"삭제됨: {filename}")
                            except Exception as e:
                                print(f"파일 삭제 실패 {filename}: {e}")
                
                print("downloads 폴더 정리 완료")
            else:
                print("downloads 폴더가 존재하지 않습니다.")
        except Exception as e:
            print(f"downloads 폴더 정리 중 오류: {e}")
            
    def run(self, prompt):
        """전체 프로세스 실행"""
        try:
            # downloads 폴더의 모든 이미지 삭제
            self.clear_downloads_folder()
            
            self.setup_driver()
            
            # 로그인
            if not self.login_if_needed():
                print("로그인 실패")
                return None
            
            # Google 쿠키 저장 (ImageFX 로그인 후)
            self.save_cookies(self.cookies_file)
                
            # ImageFX로 이동
            self.navigate_to_imagefx()
            
            # 이미지 생성
            if self.generate_image(prompt):
                # 이미지 저장
                saved_images = self.save_generated_images()
                if saved_images:
                    print("이미지 생성 및 저장 완료!")
                    return saved_images
                else:
                    print("이미지 저장 실패")
                    return None
            else:
                print("이미지 생성 실패")
                return None
                
        except Exception as e:
            print(f"오류 발생: {str(e)}")
            return None
            
        finally:
            # ImageFX 작업 완료 후 드라이버는 유지 (Kling AI에서 사용)
            pass