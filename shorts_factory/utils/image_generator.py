import os
import requests
import time
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

def generate_image(prompt, index, character_desc=None, shot_type="character"):
    """
    Replicate API를 직접 호출하여 이미지를 생성합니다.
    character_desc: 첫 장면부터 캐릭터 일관성 유지를 위한 묘사
    shot_type: "character", "object", "scenery"
    """
    try:
        REPLICATE_API_TOKEN = os.getenv("REPLICATE_API_TOKEN")
        if not REPLICATE_API_TOKEN:
            print("❌ 오류: .env 파일에 REPLICATE_API_TOKEN이 설정되어 있지 않습니다.")
            return None

        # 파일 경로 설정
        output_dir = os.path.join(os.path.dirname(__file__), '..', 'image_files')
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        filename = os.path.join(output_dir, f"scene_{index}.png")
        
        print(f"🎨 Flux 이미지 생성 시도 (API 직접 호출): {prompt[:30]}...")
        
        headers = {
            "Authorization": f"Token {REPLICATE_API_TOKEN}",
            "Content-Type": "application/json"
        }

        # 캐릭터 일관성 + 퀄리티 키워드 추가
        if character_desc and shot_type == "character":
            enhanced_prompt = f"cinematic shot, 4k quality, professional lighting, {character_desc}, {prompt}, detailed background"
        else:
            enhanced_prompt = f"cinematic shot, 4k quality, professional lighting, {prompt}, detailed background"
        
        # 네거티브 프롬프트 주입 (object, scenery 타입일 경우)
        if shot_type in ["object", "scenery"]:
            negative_keywords = ", no humans, nobody, empty scene, object focus only, still life, no faces"
            enhanced_prompt += negative_keywords
            print(f"  🚫 네거티브 프롬프트 적용: {shot_type}")
        
        # 모델 선택 (.env에서 설정)
        flux_model = os.getenv("FLUX_MODEL", "flux-schnell").strip()
        
        # 모델별 최적화 파라미터
        if flux_model == "flux-1.1-pro":
            # Flux-1.1-Pro: 극강 실사, 최고 퀄리티 (그록 수준)
            model_url = "https://api.replicate.com/v1/models/black-forest-labs/flux-1.1-pro/predictions"
            data = {
                "input": {
                    "prompt": enhanced_prompt,
                    "aspect_ratio": "9:16",
                    "output_format": "png",
                    "output_quality": 100,
                    "safety_tolerance": 2,
                    "prompt_upsampling": True
                }
            }
            print(f"  🔥 [ULTRA MODE] Flux-1.1-Pro (그록 수준 실사)")
        else:
            # Flux-Schnell: 빠른 생성, 가성비 (기본)
            model_url = "https://api.replicate.com/v1/models/black-forest-labs/flux-schnell/predictions"
            data = {
                "input": {
                    "prompt": enhanced_prompt,
                    "go_fast": True,
                    "megapixels": "1",
                    "num_outputs": 1,
                    "aspect_ratio": "9:16",
                    "output_format": "png",
                    "output_quality": 80
                }
            }
            print(f"  ⚡ [FAST MODE] Flux-Schnell (가성비)")
        
        # 모델 예측 시작
        response = requests.post(
            model_url,
            json=data,
            headers=headers
        )
        
        if response.status_code != 201:
            print(f"❌ Replicate API 요청 실패: {response.status_code} - {response.text}")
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
                # 결과 처리: 모델별로 다른 형식 처리
                output = status_data.get("output", [])
                
                # Flux-1.1-Pro는 string, Flux-Schnell은 list
                if isinstance(output, str):
                    # Flux-1.1-Pro 형식
                    image_url = output
                    print(f"  📸 [Pro 형식] 이미지 URL 수신")
                elif isinstance(output, list) and len(output) > 0:
                    # Flux-Schnell 형식
                    image_url = str(output[0])
                    print(f"  📸 [Schnell 형식] 이미지 URL 수신")
                else:
                    print(f"❌ Replicate 결과가 비어있거나 형식이 잘못되었습니다. Output: {output}")
                    return None
                
                break
            elif status == "failed":
                print(f"❌ Replicate 이미지 생성 실패: {status_data.get('error')}")
                return None
            
            # 1초 대기 후 다시 확인
            time.sleep(1)

        # 3. 이미지 다운로드 및 저장
        print(f"⬇️ 이미지 다운로드 중...")
        image_content = requests.get(image_url).content
        with open(filename, "wb") as f:
            f.write(image_content)
            
        print(f"✅ 이미지 저장 완료: {filename}")
        return filename

    except Exception as e:
        print(f"❌ 이미지 생성 중 예외 발생: {e}")
        return None

if __name__ == "__main__":
    # 테스트 코드
    generate_image("A futuristic city with purple neon lights", 0)
