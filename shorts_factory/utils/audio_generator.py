import os
import requests
import time
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")

def generate_audio(text, index, voice_id=None):
    """
    ElevenLabs API를 사용하여 고품질 오디오를 생성합니다.
    """
    if not voice_id:
        print("\n\033[91m❌ 오류: 목소리 ID가 지정되지 않았습니다.\033[0m")
        return None
    
    # 빨간색으로 디버그 메시지 출력
    print(f"\n\033[91m🛑 [DEBUG] 현재 적용된 목소리 ID: {voice_id}\033[0m")
    print(f"🎙️ ElevenLabs 오디오 생성 중 (장면 {index+1})...")
    
    output_dir = os.path.join(os.path.dirname(__file__), '..', 'audio_files')
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 캐시 방지를 위해 타임스탬프 추가
    timestamp = int(time.time())
    file_path = os.path.join(output_dir, f"scene_{index}_{timestamp}.mp3")
    
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": ELEVENLABS_API_KEY
    }
    
    data = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.75
        }
    }

    try:
        response = requests.post(url, json=data, headers=headers)
        if response.status_code == 200:
            content_size = len(response.content)
            if content_size < 1000:
                print(f"⚠️ 경고: 수신된 오디오 데이터가 너무 작습니다 ({content_size} bytes). 대본이 너무 짧거나 오류일 수 있습니다.")
            
            with open(file_path, "wb") as f:
                f.write(response.content)
            print(f"✅ 오디오 저장 완료 ({content_size} bytes): {file_path}")
            return file_path
        else:
            print(f"❌ ElevenLabs API 오류: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ 오디오 생성 중 예외 발생: {e}")
        return None

if __name__ == "__main__":
    # 테스트
    generate_audio("안녕하세요, 일레븐랩스로 생성한 고품질 목소리입니다.", 0)
