import os
import requests
import time
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

def generate_music(prompt, duration=30):
    """
    Replicate AI (meta/musicgen)를 사용하여 배경음악을 생성합니다.
    """
    try:
        REPLICATE_API_TOKEN = os.getenv("REPLICATE_API_TOKEN")
        if not REPLICATE_API_TOKEN:
            print("❌ 오류: .env 파일에 REPLICATE_API_TOKEN이 설정되어 있지 않습니다.")
            return None

        print(f"🎵 AI 배경음악 생성 중 (모델: musicgen, 프롬프트: {prompt})...")
        
        headers = {
            "Authorization": f"Token {REPLICATE_API_TOKEN}",
            "Content-Type": "application/json"
        }

        # 1. 예측(Prediction) 생성 요청 (모델별 엔드포인트 사용)
        url = "https://api.replicate.com/v1/models/meta/musicgen/predictions"
        data = {
            "input": {
                "prompt": prompt[:500],
                "duration": duration,
                "model_version": "stereo-large"
            }
        }

        response = requests.post(url, json=data, headers=headers)
        
        if response.status_code != 201:
            print("⚠️ 모델 전용 엔드포인트 이슈 발생, 글로벌 엔드포인트 및 특정 버전으로 재시도...")
            url = "https://api.replicate.com/v1/predictions"
            # MusicGen-Large stable version ID (Verified via browser)
            data = {
                "version": "671ac645ce5e552cc63a54a2bbff63fcf798043055d2dac5fc9e36a837eedcfb",
                "input": {
                    "prompt": prompt[:500],
                    "duration": duration,
                    "model_version": "stereo-large",
                    "output_format": "mp3"
                }
            }
            response = requests.post(url, json=data, headers=headers)
        
        if response.status_code != 201:
            print(f"❌ Replicate API 요청 최종 실패 (MusicGen): {response.status_code} - {response.text}")
            return None

        prediction = response.json()
        prediction_id = prediction["id"]

        # 2. 완료될 때까지 폴링(Polling)
        while True:
            poll_response = requests.get(
                f"https://api.replicate.com/v1/predictions/{prediction_id}",
                headers=headers
            )
            status_data = poll_response.json()
            status = status_data["status"]

            if status == "succeeded":
                music_url = status_data.get("output")
                if music_url:
                    break
                else:
                    print("❌ Replicate MusicGen 결과가 비어있습니다.")
                    return None
            elif status == "failed":
                print(f"❌ Replicate MusicGen 생성 실패: {status_data.get('error')}")
                return None
            
            time.sleep(2)

        # 3. 음악 다운로드 및 저장
        output_path = os.path.join(os.path.dirname(__file__), '..', 'bgm.mp3')
        print(f"⬇️ 배경음악 다운로드 중...")
        music_content = requests.get(music_url).content
        with open(output_path, "wb") as f:
            f.write(music_content)
            
        print(f"✅ 배경음악 생성 및 저장 완료: {output_path}")
        return output_path

    except Exception as e:
        print(f"❌ 배경음악 생성 중 예외 발생: {e}")
        return None

if __name__ == "__main__":
    # 테스트
    generate_music("Upbeat electronic synthwave with deep bass", duration=10)
