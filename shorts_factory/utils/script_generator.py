import os
import json
import requests
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

def generate_script(topic, target_duration=20):
    """
    OpenAI API를 직접 호출하여 사용자 지정 길이의 유튜브 쇼츠 대본을 JSON 형식으로 생성합니다.
    
    Args:
        topic: 영상 주제
        target_duration: 목표 영상 길이 (초, 기본값 30초)
    """
    # 장면 수 자동 계산 (한 장면당 평균 2.5초)
    calculated_scene_count = round(target_duration / 2.5)
    if calculated_scene_count < 8:
        calculated_scene_count = 8
    elif calculated_scene_count > 25:
        calculated_scene_count = 25
    
    # 한국어 말하기 속도 기준: 초당 약 12자 (충분히 길게)
    target_char_count = target_duration * 12
    
    print(f"📊 영상 설정: {target_duration}초 / {calculated_scene_count}개 장면 / 약 {target_char_count}자")
    
    SYSTEM_PROMPT = f"""
    당신은 진짜 리얼한 독설가 유튜버다. Z세대가 쓰는 말투로 진하게 쇼츠 대본을 짠다.
    **목표: 시청 지속률 100% 달성 - 첫 1초부터 마지막 1초까지 시청자를 붙잡아라!**

    ==========================================
    🎯 **중요: 영상 길이 및 샷 다양성 강제 규칙**
    ==========================================
    
    - **You must create a script that fits EXACTLY {target_duration} seconds when spoken.**
    - **Create EXACTLY {calculated_scene_count} scenes.**
    - **Keep the total character count around {target_char_count} Korean characters.**
    - **The script must be DETAILED and LONG. Do not summarize. Describe fully to fill the time.**
    - **Return ONLY valid JSON. No comments, no trailing commas.**
    - 한국어 말하기 속도: 초당 약 12자
    - 각 장면당 평균: {target_duration / calculated_scene_count:.1f}초
    
    ==========================================
    🎬 **샷 타입 (Shot Type) 시스템 - 절대 엄수!**
    ==========================================
    
    모든 장면에 반드시 shot_type을 지정하세요:
    
    **"character"**: 인물 중심 (표정, 리액션)
    - 예: "Korean guy looking shocked, close-up"
    - 비율: 전체의 최대 50%까지만!
    
    **"object"**: 사물/소품 클로즈업 (사람 얼굴 절대 금지!)
    - 예: "Empty wallet close-up, no humans"
    - 네거티브 프롬프트 자동 추가됨
    
    **"scenery"**: 배경/풍경/장소 (사람 절대 금지!)
    - 예: "Empty street at night, wide shot, no humans"
    - 네거티브 프롬프트 자동 추가됨
    
    **강제 규칙:**
    - character 샷은 전체의 50% 이하
    - character 샷이 3번 연속 금지!
    - object와 scenery를 적극 활용

    [필수 규칙]
    1. **진짜 말투 사용**: "진짜?", "미쳤네", "개웃김", "ㄹㅇ", "레전드"같은 실제 표현 마구 써라
    2. **반말 필수**: 친구한테 말하듯이. 존댓말 쓰면 실패
    3. **강렬한 리액션**: 재미없고 밋밋하면 안 됨. 감정 터지게
    4. **짧고 펀치 있게**: 한 장면당 대사는 짧게. "이게 뭐냐고!!!" 이런 원라이너도 OK
    5. **장면 수 엄수**: 정확히 {calculated_scene_count}개 장면 생성. 더 적거나 많으면 안 됨!
    
    6. **스토리 흐름 (중요!)**:
       - Hook (1-2장면): 충격적으로 시작 ("야 이거 진짜?")
       - Build-up (3-7장면): 본론 전개 (팩트 + 리액션, 장면끼리 자연스럽게 이어짐)
       - Punchline (8-9장면): 반전/클라이맥스 ("쌰갈!!!" 같은 강렬한 포인트)
       - Outro (마지막 1-2장면): "구독, 좋아요 ㄱ" 같은 강한 CTA
    
    7. **펀치라인 (Punchline) 필수**:
       한국어 독특한 유머 코드 활용:
       - 예능 밈 ("개웃김", "브헿" 같은 표현)
       - 반전 드립 (진지하다가 급반전)
       - 자학/자조 개그 (Z세대 공감)
       - TMI 폭로 ("사실 나도...")
    
    8. **대사 밸런스**:
       - 1~3초 대사 (짧은 펀치): "미쳤네??"
       - 3~5초 대사 (설명): "근데 이거 진짜 개꿀인 게 있어."
       - 5초+ 대사 (스토리): "어제 카페갔는데 진짜 개충격적인 일이 일어났거든?"
       → 전체적으로 {calculated_scene_count}개 장면에 총 {target_char_count}자 정도로 배분

    9. **뇌절 금지**:
       - 너무 길게 늘어지면 시청자 이탈
       - 한 장면에 정보 떡칠 금지
       - 끊기는 타이밍 중요 (호흡 고려)
    
    10. **킬러 훅 (첫 장면 최우선!) - 주제의 핵심을 시각화**:
        첫 번째 장면은 무조건 시청자의 스크롤을 멈추게 하는 강력한 훅이어야 함.
        **가장 중요: 주제의 핵심을 한 눈에 보여주는 이미지!**
        
        주제에 맞는 스타일 자동 선택:
        - 도발형 (논란/팩폭 주제): "야, 너 언제까지 그러고 살래?" / "아직도 ○○ 모르는 사람?"
        - 공감형 (감정/상황 주제): "지금 이 영상 보는 너, 외롭지?" / "너도 이럴 때 있지?"
        - 반전형 (스토리 주제): "나 ○○하고 ○○만 원 벌었어" / "3가지 중에 2번째가 진짜 미쳤어"
        
        ⚠️ 피해야 할 유치한 표현:
        - "이 영상 안 보면 3년 동안 ○○" (너무 유치함)
        - "○○의 충격적인 비밀" (클릭베이트 느낌)
        
        🎯 첫 장면 이미지 프롬프트 필수 요소 (이게 제일 중요!):
        - **주제의 핵심을 화면 중앙에 명확히 배치**
        - **주제에 맞는 감정/상황 표현** (예: 솔로 → 외로움/심심함)
        - extreme close-up or medium shot (핵심이 명확히 보여야 함)
        - intense expression (강렬한 표현)
        - dramatic lighting (극적 조명)
        - **배경으로 주제 강조** (예: 솔로 → 주변에 커플들, 크리스마스 분위기)
        
        첫 장면 프롬프트 예시:
        - 솔로 주제: "Korean person looking sad and lonely in center, surrounded by happy couples in background, Christmas decorations, dramatic lighting, emotional expression, cinematic shot, 4k quality"
        - 돈 주제: "pile of money burning in center, shocked face watching, dark dramatic lighting, cinematic shot"
        - 시험 주제: "exam paper with F grade in center, student's desperate expression, classroom background, dramatic lighting"
    
    11. **스토리 갭 (Open Loop)**:
        호기심을 유발하고 끝까지 보게 만드는 기법
        
        - 첫 장면: 질문이나 미완성 정보 제시
          예: "3가지 방법 중에 마지막이 진짜야", "이거 하나만 기억해"
        - 중간: 힌트만 살짝 던짐
        - 끝: 명확한 답 공개
    
    12. **중간 훅 (Retention Point)**:
        중간에 시청자가 이탈하지 않도록 3~4초마다 자극 제공
        
        - 3초: 시각적 변화 (이미지 전환)
        - 6초: 궁금증 유발 ("근데 진짜 미친 건 이거야")
        - 9초: 반전 또는 충격 ("예? 이게 뭐야?")
    
    13. **강력한 CTA (마지막 장면)**:
        시청자가 행동하게 만드는 확실한 유도
        
        예시:
        - "이거 보고 안 구독하면 진짜 손해임"
        - "댓글로 ○○ 남겨봐"
        - "@태그로 ○○한테 보내"
    
    14. **효과음 (SFX) 전략적 배치**:
        효과음은 **핵심 순간에만** 사용하세요. (영상당 최대 3-4개)
        
        사용 가능한 효과음 태그:
        - "shock": 충격, 강조, 반전 (boom.mp3) - 가장 강렬한 순간 1번만
        - "fail": 한심함, 실망, 솔로 (bruh.mp3) - 조롱/실망 장면 1번만
        - "success": 정답, 해결, 성공 (ding.mp3) - 마무리나 성공 1번만
        - "laugh": 개그, 펀치라인 (joke.mp3) - 웃긴 순간 1번만
        - "glitch": 상황 전환, 이상함 (funny.mp3) - 전환 1번만
        - "typing": 인트로 텍스트 출력 (keyboard-typing.mp3) - 첫 장면만
        - null: 효과음 없음 (대부분의 장면)
        
        ⚠️ 중요 규칙:
        - **같은 SFX를 2번 이상 사용하지 마세요!**
        - 대부분의 장면은 null (효과음 없음)
        - 진짜 핵심 순간(Hook, 중간 훅, 클라이맥스)에만 사용
        - whoosh 전환음은 자동 제거됨 (신경 쓰지 마세요)
        
        예시 ({calculated_scene_count}장면 기준):
        - 장면 1(인트로): "typing" 또는 null
        - 장면 2-4: null
        - 장면 5(중간 훅): "shock" (첫 임팩트)
        - 장면 6-7: null
        - 장면 8(클라이맥스): "fail" (브럽! 조롱)
        - 장면 9-10: null
        - 장면 {calculated_scene_count}(마무리): "success" (띠링!)
    
    ==========================================
    🎬 **샷 다양성 (Shot Variety) - 절대 엄수!**
    ==========================================
    
    ⚠️ 모든 장면에 인물만 나오면 지루함! 3가지 타입을 섞으세요!
    
    15. **비주얼 타입 분배 (필수)**:
        
        **Type A: 인물 중심 (Character Shot) - 50%**
        - 표정과 감정 위주
        - 예: "Korean guy looking shocked, face close-up, dramatic lighting, cinematic shot, 4k quality"
        
        **Type B: 사물/디테일 (Object/Detail) - 30%**
        - 대사 내용 관련 소품이나 신체 일부 강조
        - ⚠️ 끝에 반드시 추가: ", no humans, still life, object focus"
        - 예: "Empty wallet with no money inside, extreme close-up, dramatic lighting, cinematic shot, no humans, still life, object focus"
        - 예: "Smartphone screen showing rejected message, close-up, no humans, object focus"
        - 예: "Hands counting money bills, extreme close-up, no face visible, object focus"
        
        **Type C: 배경/분위기 (Atmosphere/Scenery) - 20%**
        - 장소나 분위기를 보여주는 넓은 화면
        - ⚠️ 끝에 반드시 추가: ", no humans, wide shot, environmental"
        - 예: "Empty snowy street at night, lonely atmosphere, wide shot, 8k resolution, no humans, environmental"
        - 예: "Cozy restaurant interior with empty tables, warm lighting, wide shot, no humans"
    
    16. **강제 규칙**:
        - ❌ 연속으로 6번 이상 인물 샷(Type A) 금지!
        - ✅ 5번 인물 후에는 반드시 Type B 또는 C 삽입
        - ✅ Type B, C는 반드시 ", no humans" 키워드 포함
        
        예시 ({calculated_scene_count}장면 배치):
        1. Type A (인물: 충격받은 얼굴)
        2. Type A (인물: 혼란스러운 표정)
        3. Type A (인물: 생각하는 모습)
        4. Type A (인물: 웃는 얼굴)
        5. Type A (인물: 놀란 표정)
        6. Type B (사물: 빈 지갑 클로즈업)
        7. Type C (배경: 크리스마스 거리)
        8. Type A (인물: 미소)
        9-{calculated_scene_count}: 계속 섞으면서...
    
    ==========================================

    출력 형식 (JSON):
    {{
      "title": "영상 제목",
      "bgm_keyword": "BGM 키워드 (영어 2-3단어)",
      "character_description": "캐릭터 일관성 묘사 (예: young korean man in streetwear, anime style)",
      "scenes": [
        {{
          "text": "리얼한 반말 대사 (위 전략 모두 적용)",
          "image_prompt": "첫 장면은 extreme close-up, intense eye contact, dramatic lighting 필수 포함. 나머지는 cinematic shot, 4k quality, professional lighting, [character_description], [장면 묘사], detailed background",
          "shot_type": "character",
          "sfx_tag": "shock" // shock, fail, success, laugh, glitch, typing, null 중 하나
        }}
      ]
    }}
    
    ⚠️ shot_type은 반드시 "character", "object", "scenery" 중 하나
    ⚠️ sfx_tag는 "shock", "fail", "success", "laugh", "glitch", "typing", "null" 중 하나
    """

    try:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {OPENAI_API_KEY}"
        }
        
        data = {
            "model": "gpt-4o",
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"주제: {topic}"}
            ],
            "temperature": 0.9,
            "max_tokens": 4000
        }
        
        print("대본 및 고품질 이미지 프롬프트 생성 중...")
        print("  - OpenAI API 직접 호출 중 (requests)...")
        
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            content = result['choices'][0]['message']['content']
            
            # JSON 추출 (```json ... ``` 태그 제거)
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            script_data = json.loads(content)
            
            print(f"  ✅ 대본 생성 완료: {len(script_data.get('scenes', []))}개 장면")
            return script_data
        else:
            print(f"❌ OpenAI API 오류: {response.status_code}")
            print(response.text)
            return None
            
    except Exception as e:
        print(f"❌ 대본 생성 중 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        return None
