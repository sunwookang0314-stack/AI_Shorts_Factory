# 🎬 AI 쇼츠 자동화 공장 - 완전 기술 문서

**Version:** v1.3.0 | **Updated:** 2025-01-29

---

## 📋 빠른 참조

### 프로젝트 개요
- **목적**: 주제 입력 → 완성된 9:16 쇼츠 영상 자동 생성
- **비용**: $0.03/영상 (SVD 제거 후)
- **속도**: 25초 영상을 5분 안에 생성
- **품질**: Flux-1.1-Pro 극강 실사 + ElevenLabs 한국어 TTS

### 기술 스택
| 기술 | 용도 |
|------|------|
| GPT-4o | 대본 생성 |
| Flux (Replicate) | 이미지 생성 |
| ElevenLabs | 음성 합성 |
| MoviePy | 영상 편집 |
| Pillow | 이미지 처리 |

---

## 🏗️ 시스템 아키텍처

### 파이프라인
```
사용자 입력 → GPT-4o 대본 → [병렬] TTS + 이미지 → MoviePy 합성 → MP4
```

### 핵심 모듈
- `main.py` - 진입점, 배치 관리
- `script_generator.py` - GPT-4o 대본 생성
- `audio_generator.py` - ElevenLabs TTS
- `image_generator.py` - Flux 이미지
- `video_generator.py` - MoviePy 합성

---

## 🧮 핵심 알고리즘

### 1. Shot Type 시스템 (시각적 다양성)

**문제**: 모든 장면이 인물 → 단조로움

**해결**: 3가지 타입 강제 분배
- `character` (인물) - 최대 50%, 3연속 금지
- `object` (사물) - 네거티브 프롬프트 자동
- `scenery` (풍경) - 네거티브 프롬프트 자동

```python
# script_generator.py
if shot_type in ["object", "scenery"]:
    prompt += ", no humans, nobody, empty scene"
```

### 2. Duration Calculator

**공식**:
```python
scene_count = round(duration / 2.5)
char_count = duration * 12  # 한국어 초당 12자
```

**진화**:
- v1.0: x6 → 18초 ❌
- v1.1: x10 → 22초 ❌
- v1.3: x12 → 25초 ✅

### 3. Ken Burns 효과 (SVD 대체)

**9:16 크롭 + 줌인**:
```python
# 1. 이미지 비율 계산 후 중앙 크롭
# 2. 부드러운 줌인 (1.0x → 1.05x)
clip.resize(lambda t: 1.0 + 0.05 * (t / duration))
```

**장점**: 비용 $0, 100% 안정성

---

## 📚 라이브러리 가이드

### OpenAI GPT-4o
- **문서**: https://platform.openai.com/docs/api-reference/chat
- **용도**: 대본 생성 (REST API 직접 호출)
- **비용**: $0.01/영상

```python
requests.post(
    "https://api.openai.com/v1/chat/completions",
    json={"model": "gpt-4o", "temperature": 0.9}
)
```

### Replicate Flux
- **문서**: https://replicate.com/black-forest-labs/flux-1.1-pro
- **모델**: Schnell ($0.003) vs Pro ($0.04)
- **방식**: Polling (3초 간격)

### ElevenLabs TTS
- **문서**: https://elevenlabs.io/docs/api-reference/text-to-speech
- **Voice ID**: 3종 (여자 귓속말, 남자 장난/진중)
- **설정**: stability 0.5, similarity_boost 0.75

### MoviePy
- **문서**: https://zulko.github.io/moviepy/
- **클래스**: ImageClip, CompositeVideoClip, CompositeAudioClip
- **인코딩**: H.264 (libx264), 24fps

---

## 🚨 트러블슈팅

### 문제 1: SVD 422 오류
**원인**: 하드코딩 버전 만료  
**해결**: SVD 포기 → Ken Burns 전환

### 문제 2: BGM NameError
**원인**: BGM 제거 후 변수 참조 남음  
**해결**: batch_videos 구조에서 mood, bgm_path 제거

### 문제 3: MoviePy ImportError
**원인**: 버전별 import 경로 다름  
**해결**: Try-except fallback
```python
try:
    from moviepy import ImageClip
except:
    from moviepy.editor import ImageClip
```

### 문제 4: JSON 파싱 오류
**원인**: GPT-4o가 주석 포함 JSON 반환  
**해결**: 프롬프트에 "No comments" 명시

### 문제 5: 영상 길이 부정확
**원인**: Multiplier 너무 작음  
**해결**: x6 → x12로 변경

---

## ⚡ 최적화

### 비용
- **전**: SVD $0.024 + Flux Pro $0.4 = $0.42
- **후**: Ken Burns $0 + Flux Schnell $0.03 = $0.03
- **절감**: 14배

### 성능
- Polling 간격: 3초
- 타임아웃: 30초
- 메모리: clip.close() 정리
- 파일: FIFO 10개

---

## 🔐 환경 변수

```bash
# .env
OPENAI_API_KEY=sk-proj-XXX
REPLICATE_API_TOKEN=r8_XXX
FLUX_MODEL=schnell  # or "pro"
ELEVENLABS_API_KEY=XXX
VOICE_ID_MAN_PLAYFUL=c6SfcYrb2t09NHXiT80T
```

---

## 🔄 데이터 구조

### generated_script.json
```json
{
  "title": "영상 제목",
  "character_description": "Korean young man in streetwear",
  "scenes": [
    {
      "text": "장면 대사",
      "image_prompt": "Cinematic shot...",
      "shot_type": "character",
      "sfx_tag": "shock"
    }
  ]
}
```

### 파일명 규칙
- 오디오: `scene_{index}_{timestamp}.mp3`
- 이미지: `scene_{index}.png`
- 영상: `output_{YYYYMMDD_HHMMSS}.mp4`

---

## 🚀 향후 개선

### 단기
- GPU 가속 (CUDA FFmpeg)
- 병렬 처리 (multiprocessing)
- 캐싱 시스템

### 중기
- 웹 UI (Gradio)
- DB 연동
- A/B 테스트

### 장기
- 자체 TTS/이미지 모델
- 유튜브 자동 업로드

---

**✅ 이 문서로 프로젝트 전체를 완벽히 이해할 수 있습니다!**
