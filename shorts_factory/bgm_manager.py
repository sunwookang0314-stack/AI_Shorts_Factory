import requests
import os
import random
import re
import json
from dotenv import load_dotenv

# .env 파일 로드 (OpenAI API Key 사용)
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Freesound API Key
FREESOUND_API_KEY = "InpHn6OZHZlk65dsUMRXV0HY2tshDBcW7JTP0l2p"

def is_korean(text):
    """텍스트에 한글이 포함되어 있는지 확인"""
    return bool(re.search(r'[가-힣]', text))

def translate_korean_to_english(korean_text):
    """
    한글 키워드를 OpenAI API를 사용하여 영어로 번역합니다.
    """
    print(f"🔄 한글 입력 감지 → 영어로 번역 중: '{korean_text}'")
    
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "gpt-4o-mini",
        "messages": [
            {
                "role": "system",
                "content": "You are a translator. Translate the given Korean word or phrase to English. Return ONLY the English translation, nothing else. Use simple, common English words suitable for music/BGM searches."
            },
            {
                "role": "user",
                "content": korean_text
            }
        ],
        "temperature": 0.3
    }
    
    try:
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            translated = result['choices'][0]['message']['content'].strip()
            print(f"✅ 번역 완료: '{korean_text}' → '{translated}'")
            return translated
        else:
            print(f"⚠️ 번역 실패 (API 오류), 원문 사용: {response.status_code}")
            return korean_text
    except Exception as e:
        print(f"⚠️ 번역 중 오류 발생, 원문 사용: {e}")
        return korean_text

def download_bgm(mood, user_keyword=None):
    """
    mood (분위기) 문자열을 입력받아, 어울리는 mp3 파일을 assets/bgm 폴더에 다운로드하고 그 경로를 반환합니다.
    """
    print(f"Searching for BGM with mood: {mood}...")
    
    # 저장 폴더 생성 (절대 경로로 안정성 확보)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    save_dir = os.path.join(base_dir, "..", "assets", "bgm")
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)
        print(f"Created directory: {save_dir}")

    # 1. 검색 API 설정
    # 매번 다른 결과를 위해 주제어 앞에 랜덤 수식어 추가 (선택사항)
    search_url = "https://freesound.org/apiv2/search/text/"
    
    # 쿼리 다양화를 위해 moods를 섞음
    variations = ["cinematic", "background", "atmosphere", "ambient", "scoring"]
    random.shuffle(variations)
    query = f"{mood} {' '.join(variations[:2])} music"
    
    # Filter: 1분~5분 (60~300초), CC0 라이선스, 멜로디 음악만
    # tag:music = 음악 태그 필수
    # -tag:field-recording = 길거리 소리 제외
    # -tag:ambience = 주변 소음 제외
    filters = 'duration:[60 TO 300] AND license:"Creative Commons 0" AND tag:music AND -tag:field-recording AND -tag:ambience'
    
    # 매번 다른 결과를 위해 정렬 방식과 페이지를 랜덤화
    sort_methods = ["downloads_desc", "rating_desc", "relevance", "duration_desc"]
    selected_sort = random.choice(sort_methods)
    random_page = 1  # 1페이지 우선 (최신/인기 BGM)
    
    params = {
        "query": query,
        "filter": filters,
        "sort": selected_sort,
        "fields": "id,name,previews",
        "token": FREESOUND_API_KEY,
        "page_size": 15,
        "page": random_page
    }
    
    # 사용자 입력 키워드가 있으면 최우선 사용
    if user_keyword and user_keyword.strip():
        # 한글 감지 및 자동 번역
        if is_korean(user_keyword):
            user_keyword = translate_korean_to_english(user_keyword)
        
        print(f"✨ 사용자 지정 BGM 키워드 사용: '{user_keyword}'")
        queries_to_try = [
            user_keyword,                                # 1순위: 사용자 입력 (최우선)
            "upbeat background music",                   # 2순위: 일반적인 기본값
            "cinematic atmosphere"                       # 3순위: 최후의 수단
        ]
    else:
        # AI 자동 추천 모드
        print(f"🤖 AI 자동 추천 키워드 사용: '{mood}'")
        queries_to_try = [
            f"{mood} {' '.join(variations[:2])} music",  # 1순위: 상세 검색
            f"{mood} music",                            # 2순위: 분위기만 검색
            "upbeat energetic background music",        # 3순위: 넓은 범위의 분위기 검색
            "cinematic atmosphere"                      # 4순위: 최후의 수단
        ]

    results = []  # 초기화 추가 (버그 수정)
    for current_query in queries_to_try:
        params["query"] = current_query
        print(f"DEBUG: Freesound Attempting Query: '{current_query}' (Page: {params['page']})")
        
        try:
            response = requests.get(search_url, params=params)
            response.raise_for_status()
            results = response.json().get("results", [])

            # 결과가 없으면 다음 쿼리로 (단, 페이지가 1이 아니면 1페이지부터 다시 시도)
            if not results and params["page"] != 1:
                print(f"⚠️ No results on page {params['page']}, trying page 1 for this query...")
                params["page"] = 1
                response = requests.get(search_url, params=params)
                results = response.json().get("results", [])

            if results:
                print(f"✅ Found {len(results)} results for query: '{current_query}'")
                break
            else:
                print(f"⚠️ No results for '{current_query}', trying next fallback...")
        except Exception as e:
            print(f"⚠️ Query trial failed: {e}")
            continue

    if not results:
        print(f"❌ All Freesound search attempts failed for mood: {mood}")
        return None

    if results:
        # 3. 결과 중 완전 랜덤 선택
        try:
            selected_sound = random.choice(results)
            sound_id = selected_sound['id']
            preview_url = selected_sound['previews']['preview-hq-mp3']
            
            # 파일 경로 설정 (중복 방지를 위해 sound_id 포함)
            file_path = os.path.join(save_dir, f"{sound_id}.mp3")
            
            # 4. 다운로드
            print(f"🎵 New BGM Picked: '{selected_sound['name']}' (ID: {sound_id})")
            audio_response = requests.get(preview_url)
            audio_response.raise_for_status()
            
            with open(file_path, "wb") as f:
                f.write(audio_response.content)
                
            print(f"Successfully downloaded to: {file_path}")
            return file_path
        except Exception as e:
            print(f"❌ Error during specific file download: {e}")
            return None
    
    return None

if __name__ == "__main__":
    # "sad" 키워드로 테스트 다운로드 시도
    result_path = download_bgm("sad")
    if result_path:
        print(f"Test Successful! Path: {result_path}")
    else:
        print("Test Failed. Please check the API key and internet connection.")
