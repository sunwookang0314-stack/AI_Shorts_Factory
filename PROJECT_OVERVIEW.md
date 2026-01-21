# AI 쇼츠 자동 생성 시스템 - 프로젝트 현황 (2025-12-28)

## 📋 프로젝트 정보

**프로젝트명**: AI 쇼츠 자동 생성 공장 (AI Shorts Factory)  
**버전**: v2.2 Viral Edition  
**목적**: 유튜브 쇼츠/틱톡/릴스용 **시청 지속률 100% 바이럴 영상** 자동 생성  
**개발 환경**: Python 3.14 (Windows)  
**최종 업데이트**: 2025-12-28 00:13

---

## 🎯 핵심 기능 (완성)

### 1. 완전 자동화 파이프라인
```
주제 입력 → AI 대본 → 이미지/오디오 생성 → 영상 합성 → 후처리
```

### 2. 시청 지속률 극대화 시스템 ⭐ NEW!
- **킬러 훅**: 도발/공감/반전형 3가지 패턴
- **첫 장면 강화**: 극적 조명, 눈맞춤, 초근접
- **스토리 갭**: 질문 → 힌트 → 답
- **8초 중간 훅**: "쌰갈!!!" 배치
- **감정 곡선**: 공감 → 분노 → 해소
- **페이싱**: 빠름-느림-빠름 리듬

### 3. 극강 실사 이미지 (Flux-1.1-Pro)
- 실행 시 선택 가능
- 그록(Grok) 수준 퀄리티
- Fast/Ultra 모드 전환

### 4. 배치 생성 (1-10개)
```
단일 생성 (1개) or 배치 생성 (2-10개)
→ 각 영상 개별 BGM 입력
→ 완료 후 번호 선택해서 수정
```

### 5. 8가지 후처리 옵션
1. 노래 변경
2. 영상 변경
3. 목소리 변경
4. BGM 볼륨 조절
5. 자막 스타일 변경 (5종)
6. 처음부터 다시
7. **고퀄리티 썸네일 추출** ⭐ NEW!
8. 종료

---

## 📁 프로젝트 구조

```
ai숏폼 자동화 공장/
├── PROJECT_OVERVIEW.md              # 이 파일
├── PHASE3_PLAN.md                   # 바이럴 공장 계획
├── IMAGE_MODEL_GUIDE.md             # 이미지 모델 전환 가이드
│
├── shorts_factory/
│   ├── main.py                      # 메인 실행 (배치 생성, 퀄리티 선택)
│   ├── .env                         # API 키 + 모델 설정
│   ├── bgm_manager.py               # BGM 순차 검색 (1→2→3→4)
│   │
│   ├── utils/
│   │   ├── script_generator.py     # 시청 지속률 최적화 대본 생성 ⭐
│   │   ├── audio_generator.py      # ElevenLabs TTS (3가지 목소리)
│   │   ├── image_generator.py      # Flux-Schnell/Pro 자동 전환 ⭐
│   │   ├── video_generator.py      # MoviePy 영상 합성
│   │   └── thumbnail_generator.py  # 고퀄리티 썸네일 ⭐
│   │
│   ├── audio_files/                 # TTS 오디오 (임시)
│   ├── image_files/                 # 생성된 이미지 (임시)
│   ├── output_*.mp4                 # 최종 영상 (최대 10개)
│   ├── bgm.mp3                      # 현재 BGM
│   ├── thumbnail.jpg                # 썸네일 ⭐
│   └── generated_script.json        # 대본 JSON
```

---

## 🔧 기술 스택

### AI 서비스
| 서비스 | 용도 | 비용 |
|--------|------|------|
| **OpenAI GPT-4o** | 바이럴 대본 생성 | $0.01/대본 |
| **ElevenLabs** | 음성 합성 (TTS) | $0.30/영상 |
| **Replicate Flux-Schnell** | 이미지 (가성비) | $0.04/영상 |
| **Replicate Flux-1.1-Pro** | 이미지 (극강) | $0.52/영상 |
| **Freesound** | 무료 BGM 검색 | 무료 |

### Python 라이브러리
- **MoviePy**: 영상 합성
- **Pillow**: 썸네일 생성
- **requests**: API 호출

---

## ⚙️ 환경 설정 (.env)

```env
# OpenAI
OPENAI_API_KEY=sk-proj-...

# ElevenLabs Voice IDs (3가지)
VOICE_ID_WOMAN_WHISPER=sH0W...
VOICE_ID_MAN_PLAYFUL=c6Sf...
VOICE_ID_MAN_SERIOUS=MUMZp...
ELEVENLABS_API_KEY=sk_...

# Replicate
REPLICATE_API_TOKEN=r8_...

# 이미지 모델 선택
FLUX_MODEL=flux-schnell  # or flux-1.1-pro
```

---

## 🎬 사용 워크플로우

### 실행
```powershell
cd "ai숏폼 자동화 공장\shorts_factory"
python main.py
```

### 단일 생성
```
1. 생성 모드: 1 (단일)
2. 목소리: 1/2/3
3. 이미지 퀄리티: 1 (빠름) or 2 (극강)
4. 주제: "크리스마스 솔로"
5. BGM: "christmas"
6. 생성 → 수정 메뉴
```

### 배치 생성 (3개)
```
1. 생성 모드: 2 (배치)
2. 개수: 3
3. 주제들:
   - 크리스마스 솔로
   - 설날 친척
   - 시험 망함
4. 목소리: 2 (장난)
5. 이미지: 2 (극강)
6. 각 영상마다 BGM 입력
7. 완료 후 번호 선택해서 수정
```

---

## 🎯 시청 지속률 최적화 전략 (v2.2)

### 킬러 훅 시스템
```python
# 첫 장면 자동 최적화
도발형: "야, 너 언제까지 그러고 살래?"
공감형: "지금 이 영상 보는 너, 외롭지?"
반전형: "나 ○○하고 100만 원 벌었어"

# 첫 이미지 자동 강화
- extreme close-up (초근접)
- intense eye contact (눈맞춤)
- dramatic lighting (극적 조명)
```

### 시청 지속 기법
```
0-3초: 킬러 훅 (도발/공감/반전)
8초: 중간 훅 ("쌰갈!!!")
15초: 클라이맥스
20초: 마무리 펀치라인
```

### 스토리 구조
```
Hook (1-2장면): 충격 시작
Build-up (3-7장면): 자연스러운 전개
Punchline (8-9장면): "쌰갈!!!" 클라이맥스
Ending (10~장면): 멘트 마무리
```

---

## 💡 주요 업그레이드 내역

### v2.2 (2025-12-28) - Viral Edition
- ✅ 시청 지속률 극대화 시스템
- ✅ 킬러 훅 3가지 패턴
- ✅ 스토리 갭, 8초 법칙, 감정 곡선, 페이싱
- ✅ BGM 순차 검색 (1→2→3→4)
- ✅ 고퀄리티 썸네일 (그라데이션, 자동 줄바꿈)

### v2.1 (2025-12-27)
- ✅ Flux-1.1-Pro 극강 실사
- ✅ 이미지 퀄리티 선택 메뉴
- ✅ 배치 생성 후 개별 수정
- ✅ 파일 10개 제한 + 사용자 선택 삭제

### v2.0 (2025-12-24)
- ✅ 캐릭터 일관성 시스템
- ✅ Z세대 리얼 말투
- ✅ 배치 생성 (1-10개)
- ✅ 8가지 후처리 옵션

---

## 📊 성능 및 비용

### 단일 영상 (13장면 기준)

| 모드 | 소요 시간 | 비용 |
|------|-----------|------|
| **Fast Mode** | ~2분 | $0.35 |
| **Ultra Mode** | ~3분 | $0.83 |

**세부 비용:**
- GPT-4o 대본: $0.01
- ElevenLabs TTS: $0.30
- Flux-Schnell: $0.04 (13장)
- Flux-1.1-Pro: $0.52 (13장)

### 배치 생성 (3개, Fast Mode)
- 소요 시간: ~6분
- 총 비용: ~$1.05

---

## 🚀 로드맵

### Phase 1: 완료 ✅
자유 주제 쇼츠 자동 생성 + 시청 지속률 최적화

### Phase 2: 계획 중
지도 기반 추천 쇼츠 (맛집, 여행지)

### Phase 3: 계획 중
바이럴 패턴 분석 공장 (PHASE3_PLAN.md 참조)

---

## 💻 시스템 요구사항

### 필수
- Windows 10/11
- Python 3.14
- 16GB RAM 이상
- 인터넷 연결

### API 키
- OpenAI API Key
- ElevenLabs API Key
- Replicate API Token

---

## 🎨 생성 예시

### 입력
```
주제: "크리스마스에 솔로인 사람 돌려까기"
목소리: 장난스러운 (남자)
이미지: 극강 실사 모드
BGM: "christmas"
```

### 출력
- **영상**: output_20251228_001234.mp4 (25초, 1080x1920)
- **썸네일**: thumbnail.jpg
- **대본**: generated_script.json

### 특징
- 첫 장면: 도발적 훅 + 극적 이미지
- 8초: "쌰갈!!!" 중간 훅
- 자연스러운 장면 연결
- 캐릭터 일관성 유지

---

## 📝 주요 파일 설명

### main.py
- 생성 모드 선택 (단일/배치)
- 목소리 선택 (3가지)
- 이미지 퀄리티 선택 (Fast/Ultra)
- 배치 루프 관리
- 8가지 후처리 메뉴

### script_generator.py ⭐
- 시청 지속률 최적화 대본 생성
- 킬러 훅 3가지 패턴
- 스토리 갭, 8초 법칙, 감정 곡선
- 자연스러운 장면 연결
- 대명사 과다 사용 방지

### image_generator.py
- Flux-Schnell / Flux-1.1-Pro 자동 전환
- 캐릭터 일관성 유지
- 9:16 세로형 HD

### thumbnail_generator.py ⭐
- 고퀄리티 썸네일 자동 생성
- 상단 그라데이션 오버레이
- 자동 줄바꿈 (글씨 안 잘림)
- 굵은 드롭 섀도우

### bgm_manager.py
- Freesound API 순차 검색 (1→2→3→4 페이지)
- 한글 키워드 자동 번역
- 멜로디 음악만 필터링

---

## 🎯 현재 프로젝트 상태

### 완성도: 95%

**완료 ✅**
- 자동 생성 파이프라인
- 시청 지속률 최적화
- 배치 생성
- 극강 실사 모드
- 고퀄리티 썸네일
- 완벽한 후처리 시스템

**개선 가능 🔄**
- Phase 2 (지도 기반)
- Phase 3 (바이럴 공장)

---

## 📞 참고 문서

- `IMAGE_MODEL_GUIDE.md`: Flux 모델 전환 가이드
- `PHASE3_PLAN.md`: 바이럴 공장 계획
- `task.md`: 현재 작업 체크리스트
- `walkthrough.md`: 기능별 사용법

---

**마지막 업데이트**: 2025-12-28 00:13  
**현재 버전**: v2.2 Viral Edition  
**상태**: Production Ready 🚀
