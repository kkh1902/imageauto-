import os
import json
import time
import threading
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory
import subprocess
import glob
import webbrowser

app = Flask(__name__)
app.config['SECRET_KEY'] = 'volleyball_automation_dashboard'

# 전역 상태 관리
automation_status = {
    'running': False,
    'current_cycle': 0,
    'total_cycles': 4,
    'successful_cycles': 0,
    'current_step': 'idle',
    'start_time': None,
    'last_update': None,
    'logs': [],
    'process': None
}

def get_serializable_status():
    """JSON 직렬화 가능한 상태 반환"""
    status = automation_status.copy()
    # Popen 객체는 직렬화할 수 없으므로 제거
    if 'process' in status and status['process'] is not None:
        status['process'] = True  # 프로세스가 실행 중임을 나타냄
    else:
        status['process'] = None
    return status

# 설정 관리
settings = {
    'image_prompt': "Half body portrait. A tall, elegant Korean female volleyball player, standing 1.8 meters tall, poses confidently on an indoor court after a match. She is wearing a modern, form-fitting volleyball uniform with a cropped top and clean white team shorts that reflect her athletic professionalism. Her hair is neatly tied back, and she offers a warm smile to a much shorter sports reporter holding a microphone. She stands proudly near the volleyball net, surrounded by a brightly lit gymnasium filled with cheering fans. She has expressive eyes, refined makeup, a slender waist, and strong, athletic legs. She looks to be around 20 years old. The scene feels energetic, inspiring, and highly realistic.",
    'positive_prompt': "The volleyball player stands confidently on the court, facing slightly toward the camera. She starts gently swaying her hips side to side in a playful, rhythmic motion. Her upper body remains relaxed and slightly leans with each sway to enhance the fluidity. As the rhythm builds, she shifts her weight from one leg to the other, making her hip movements wider and more pronounced. She adds small upward bounces with her knees to match the beat, creating a lively and natural flow. Her ponytail swings softly with the motion. The movements are lively, smooth, and natural, with realistic reactions from her uniform and hair, creating an energetic and joyful scene. Natural and realistic motion throughout.",
    'negative_prompt': "blurry movements, jitter, unnatural hip motion, stiff body, disjointed limb motion, robotic movement, exaggerated facial expressions, facial distortions, unnatural clothing movement, incorrect upper body posture, slow motion, broken animation loops, cartoony motion",
    'cycles': 4,
    'delay_between_cycles': 30
}

def add_log(message, level='info'):
    """로그 추가"""
    log_entry = {
        'timestamp': datetime.now().strftime('%H:%M:%S'),
        'message': message,
        'level': level
    }
    automation_status['logs'].append(log_entry)
    automation_status['last_update'] = datetime.now().isoformat()
    
    # 최대 100개 로그만 유지
    if len(automation_status['logs']) > 100:
        automation_status['logs'] = automation_status['logs'][-100:]
    
    # 로그만 저장 (웹소켓 없이)

def get_file_stats():
    """생성된 파일 통계"""
    downloads_dir = os.path.join(os.getcwd(), "downloads")
    if not os.path.exists(downloads_dir):
        return {'images': 0, 'latest_images': []}
    
    image_files = glob.glob(os.path.join(downloads_dir, "volleyball_*.png"))
    image_files.sort(key=os.path.getmtime, reverse=True)
    
    # 최근 20개 이미지만
    latest_images = []
    for img_path in image_files[:20]:
        filename = os.path.basename(img_path)
        file_size = os.path.getsize(img_path)
        mod_time = datetime.fromtimestamp(os.path.getmtime(img_path)).strftime('%H:%M:%S')
        
        latest_images.append({
            'filename': filename,
            'size_kb': round(file_size / 1024, 1),
            'time': mod_time
        })
    
    return {
        'images': len(image_files),
        'latest_images': latest_images
    }

@app.route('/')
def dashboard():
    """메인 대시보드"""
    file_stats = get_file_stats()
    return render_template('dashboard.html', 
                         status=automation_status, 
                         settings=settings,
                         file_stats=file_stats)

@app.route('/api/status')
def api_status():
    """현재 상태 API"""
    file_stats = get_file_stats()
    return jsonify({
        'automation': get_serializable_status(),
        'settings': settings,
        'files': file_stats
    })

@app.route('/api/start', methods=['POST'])
def api_start():
    """자동화 시작"""
    global automation_status
    
    if automation_status['running']:
        return jsonify({'error': '이미 실행 중입니다'}), 400
    
    try:
        # 설정 업데이트
        data = request.get_json()
        if data:
            if 'image_prompt' in data:
                settings['image_prompt'] = data['image_prompt']
            if 'positive_prompt' in data:
                settings['positive_prompt'] = data['positive_prompt']
            if 'negative_prompt' in data:
                settings['negative_prompt'] = data['negative_prompt']
            if 'cycles' in data:
                settings['cycles'] = int(data['cycles'])
        
        # 상태 초기화
        automation_status.update({
            'running': True,
            'current_cycle': 0,
            'total_cycles': settings['cycles'],
            'successful_cycles': 0,
            'current_step': 'starting',
            'start_time': datetime.now().isoformat(),
            'logs': []
        })
        
        add_log('🚀 자동화 프로세스 시작!', 'success')
        
        # 백그라운드에서 실행
        def run_automation():
            process = None
            try:
                # Windows에서 UTF-8 환경 설정
                env = os.environ.copy()
                env['PYTHONIOENCODING'] = 'utf-8'
                
                process = subprocess.Popen(['python', 'run.py'], 
                                         stdout=subprocess.PIPE, 
                                         stderr=subprocess.PIPE,
                                         text=True,
                                         encoding='utf-8',
                                         errors='replace',  # 인코딩 오류 처리
                                         env=env)
                automation_status['process'] = process
                
                # 실시간 로그 읽기
                while process.poll() is None:
                    try:
                        output = process.stdout.readline()
                        if output:
                            add_log(output.strip())
                    except UnicodeDecodeError:
                        add_log('⚠️ 인코딩 오류로 일부 출력을 건너뜁니다', 'warning')
                    time.sleep(0.1)
                
                # 남은 출력 읽기
                remaining_output, error_output = process.communicate()
                if remaining_output:
                    for line in remaining_output.split('\n'):
                        if line.strip():
                            add_log(line.strip())
                
                if error_output:
                    add_log(f'stderr: {error_output}', 'error')
                
                # 프로세스 완료
                automation_status['running'] = False
                automation_status['current_step'] = 'completed'
                automation_status['process'] = None  # JSON 직렬화를 위해 None으로 설정
                add_log('✅ 자동화 프로세스 완료!', 'success')
                
            except Exception as e:
                automation_status['running'] = False
                automation_status['current_step'] = 'error'
                automation_status['process'] = None  # JSON 직렬화를 위해 None으로 설정
                add_log(f'❌ 오류 발생: {str(e)}', 'error')
        
        thread = threading.Thread(target=run_automation)
        thread.daemon = True
        thread.start()
        
        return jsonify({'message': '자동화 시작됨'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stop', methods=['POST'])
def api_stop():
    """자동화 중지"""
    global automation_status
    
    if not automation_status['running']:
        return jsonify({'error': '실행 중이 아닙니다'}), 400
    
    try:
        if automation_status['process']:
            automation_status['process'].terminate()
            automation_status['process'] = None  # JSON 직렬화를 위해 None으로 설정
        
        automation_status['running'] = False
        automation_status['current_step'] = 'stopped'
        add_log('⏹️ 자동화 프로세스 중지됨', 'warning')
        
        return jsonify({'message': '자동화 중지됨'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/settings', methods=['POST'])
def api_update_settings():
    """설정 업데이트"""
    try:
        data = request.get_json()
        
        if 'image_prompt' in data:
            settings['image_prompt'] = data['image_prompt']
        if 'positive_prompt' in data:
            settings['positive_prompt'] = data['positive_prompt']
        if 'negative_prompt' in data:
            settings['negative_prompt'] = data['negative_prompt']
        if 'cycles' in data:
            settings['cycles'] = int(data['cycles'])
        if 'delay_between_cycles' in data:
            settings['delay_between_cycles'] = int(data['delay_between_cycles'])
        
        add_log('⚙️ 설정이 업데이트되었습니다', 'info')
        return jsonify({'message': '설정 저장됨', 'settings': settings})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/images/<filename>')
def serve_image(filename):
    """이미지 파일 서빙"""
    downloads_dir = os.path.join(os.getcwd(), "downloads")
    return send_from_directory(downloads_dir, filename)

# 웹소켓 관련 코드 제거

def open_browser():
    """2초 후 브라우저 자동 열기"""
    time.sleep(2)
    webbrowser.open('http://localhost:5001')

def start_dashboard():
    """대시보드 시작 함수"""
    print("배구선수 비디오 자동화 대시보드 시작!")
    print("브라우저가 자동으로 열립니다...")
    
    # 브라우저 자동 열기
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    # Flask 앱 실행
    app.run(debug=False, host='0.0.0.0', port=5001)

if __name__ == '__main__':
    start_dashboard()