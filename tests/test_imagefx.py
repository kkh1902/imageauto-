# -*- coding: utf-8 -*-
"""
ImageFX 단독 테스트 스크립트
이미지 생성만 테스트하고 Kling AI는 실행하지 않습니다.
"""
import os
import sys
import time
from imagefx_automation import ImageFXAutomation

# Windows에서 UTF-8 출력 설정
if sys.platform.startswith('win'):
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.detach())

def test_imagefx_only():
    """ImageFX만 테스트"""
    print("=" * 50)
    print("ImageFX 단독 테스트 시작")
    print("=" * 50)
    
    # ImageFX 자동화 객체 생성
    imagefx = ImageFXAutomation()
    
    try:
        # 테스트용 간단한 프롬프트
        test_prompt = input("테스트할 프롬프트를 입력하세요 (Enter = 기본값): ").strip()
        
        if not test_prompt:
            test_prompt = "A beautiful volleyball player in action"
            print(f"기본 프롬프트 사용: {test_prompt}")
        
        print(f"\n사용할 프롬프트: {test_prompt}")
        print("-" * 50)
        
        # ImageFX 실행
        print("ImageFX 이미지 생성 시작...")
        saved_images = imagefx.run(test_prompt)
        
        if saved_images:
            print(f"\n[SUCCESS] 이미지 생성 완료!")
            print(f"생성된 이미지 수: {len(saved_images)}개")
            print("저장된 이미지:")
            for i, img_path in enumerate(saved_images, 1):
                print(f"  {i}. {img_path}")
            
            # downloads 폴더 열기 (선택사항)
            downloads_dir = os.path.join(os.getcwd(), "downloads")
            if os.path.exists(downloads_dir):
                choice = input(f"\ndownloads 폴더를 열까요? (y/n): ").strip().lower()
                if choice == 'y':
                    os.startfile(downloads_dir)
        else:
            print("\n[FAILED] 이미지 생성 실패")
            
    except KeyboardInterrupt:
        print("\n\n사용자가 테스트를 중단했습니다.")
    except Exception as e:
        print(f"\n[ERROR] 테스트 중 오류 발생: {str(e)}")
    finally:
        # 브라우저 정리
        if hasattr(imagefx, 'driver') and imagefx.driver:
            print("\n브라우저를 정리하는 중...")
            try:
                imagefx.driver.quit()
                print("브라우저 정리 완료")
            except:
                pass
    
    print("\n=" * 50)
    print("ImageFX 테스트 완료")
    print("=" * 50)

def quick_test():
    """빠른 테스트 - 미리 정의된 프롬프트로"""
    print("=" * 50)
    print("ImageFX 빠른 테스트")
    print("=" * 50)
    
    imagefx = ImageFXAutomation()
    
    # 미리 정의된 간단한 프롬프트들
    test_prompts = [
        "apple",
        "red rose",
        "sunset beach"
    ]
    
    print("사용 가능한 테스트 프롬프트:")
    for i, prompt in enumerate(test_prompts, 1):
        print(f"  {i}. {prompt}")
    
    try:
        choice = input("\n번호를 선택하거나 Enter(1번 선택): ").strip()
        if not choice:
            choice = "1"
        
        prompt_index = int(choice) - 1
        if 0 <= prompt_index < len(test_prompts):
            selected_prompt = test_prompts[prompt_index]
        else:
            selected_prompt = test_prompts[0]
        
        print(f"\n선택된 프롬프트: {selected_prompt}")
        print("-" * 30)
        
        saved_images = imagefx.run(selected_prompt)
        
        if saved_images:
            print(f"\n[SUCCESS] 빠른 테스트 완료!")
            print(f"생성된 이미지: {len(saved_images)}개")
        else:
            print(f"\n[FAILED] 테스트 실패")
            
    except (ValueError, KeyboardInterrupt):
        print("\n테스트 취소됨")
    except Exception as e:
        print(f"\n[ERROR] 오류: {str(e)}")
    finally:
        if hasattr(imagefx, 'driver') and imagefx.driver:
            try:
                imagefx.driver.quit()
            except:
                pass

if __name__ == "__main__":
    print("ImageFX 테스트 모드 선택:")
    print("1. 일반 테스트 (프롬프트 직접 입력)")
    print("2. 빠른 테스트 (미리 정의된 프롬프트)")
    
    mode = input("\n모드를 선택하세요 (1 또는 2, Enter=1): ").strip()
    
    if mode == "2":
        quick_test()
    else:
        test_imagefx_only()
    
    input("\nEnter를 눌러 종료...")