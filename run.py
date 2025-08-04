# -*- coding: utf-8 -*-
import os
import sys
import time
from imagefx_automation import ImageFXAutomation
from kling_automation import KlingAutomation

# Windows에서 UTF-8 출력 설정
if sys.platform.startswith('win'):
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.detach())


class MainAutomation:
    def __init__(self, profile_dir="selenium_profile"):
        self.profile_dir = profile_dir
        self.imagefx = ImageFXAutomation(profile_dir)
        self.kling = None
        
    def run_single_cycle(self, prompt, cycle_number):
        """단일 사이클 실행"""
        try:
            print(f"\n===== 사이클 {cycle_number}/4 시작 =====")
            
            # ImageFX로 이미지 생성
            saved_images = self.imagefx.run(prompt)
            
            if saved_images:
                # Kling AI 초기화 (ImageFX와 같은 드라이버 사용)
                if self.kling is None:
                    self.kling = KlingAutomation(self.imagefx.driver, self.profile_dir)
                
                # Kling AI로 이미지 업로드
                self.kling.upload_to_kling_ai(saved_images)
                
                print(f"사이클 {cycle_number} 완료! 비디오 생성이 시작되었습니다.")
                
                # 다음 사이클을 위해 잠시 대기 (비디오 생성 시작 확인)
                if cycle_number < 4:
                    print(f"다음 사이클까지 30초 대기...")
                    time.sleep(30)
                
                return True
            else:
                print(f"사이클 {cycle_number}: ImageFX에서 이미지 생성 실패")
                return False
                
        except Exception as e:
            print(f"사이클 {cycle_number} 오류 발생: {str(e)}")
            return False
    
    def run(self, prompt):
        """전체 프로세스 4번 반복 실행"""
        successful_cycles = 0
        
        try:
            print("자동화 프로세스 시작 - 총 4사이클 실행")
            print(f"프롬프트: {prompt[:50]}...")
            
            for cycle in range(1, 5):  # 1부터 4까지
                success = self.run_single_cycle(prompt, cycle)
                if success:
                    successful_cycles += 1
                else:
                    print(f"사이클 {cycle} 실패, 계속 진행...")
                    
        except Exception as e:
            print(f"전체 프로세스 오류: {str(e)}")
            
        finally:
            print(f"\n전체 작업 완료!")
            print(f"성공한 사이클: {successful_cycles}/4")
            print(f"총 {successful_cycles}개의 비디오가 생성 중입니다.")
            
            if self.imagefx.driver:
                print("\n브라우저를 열어두어 비디오 생성 상태를 확인하세요.")
                print("모든 비디오 생성이 완료되면 수동으로 브라우저를 닫으세요.")
                print("또는 60초 후 자동으로 닫힙니다...")
                time.sleep(60)
                self.imagefx.driver.quit()


if __name__ == "__main__":
    # 사용 예제
    automation = MainAutomation()
    
    # 프롬프트 입력
    prompt = "Half body portrait. A tall, elegant Korean female volleyball player, standing 1.8 meters tall, poses confidently on an indoor court after a match. She is wearing a modern, form-fitting volleyball uniform with a cropped top and clean white team shorts that reflect her athletic professionalism. Her hair is neatly tied back, and she offers a warm smile to a much shorter sports reporter holding a microphone. She stands proudly near the volleyball net, surrounded by a brightly lit gymnasium filled with cheering fans. She has expressive eyes, refined makeup, a slender waist, and strong, athletic legs. She looks to be around 20 years old. The scene feels energetic, inspiring, and highly realistic."
    print(f"프롬프트: {prompt[:50]}...")  # 첫 50자만 출력
    
    # 실행
    automation.run(prompt)