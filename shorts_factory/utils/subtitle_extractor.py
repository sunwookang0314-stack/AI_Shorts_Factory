"""
자막 추출 모듈 - Faster Whisper를 사용한 단어 단위 타임스탬프 생성
"""

import os
import sys

# faster-whisper 임포트 (로컬 모델)
try:
    from faster_whisper import WhisperModel
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False
    print("⚠️  faster-whisper 미설치. 단어별 자막 기능 비활성화됨")
    print("   설치: pip install faster-whisper")

# 전역 모델 인스턴스 (재사용을 위한 캐싱)
_whisper_model = None


def get_whisper_model(model_size="base"):
    """
    Whisper 모델 인스턴스를 가져옵니다 (싱글톤 패턴).
    
    Args:
        model_size: 모델 크기 ("tiny", "base", "small", "medium", "large")
                   - tiny: 가장 빠름, 정확도 낮음
                   - base: 균형잡힌 선택 (추천)
                   - small: 더 정확하지만 느림
    
    Returns:
        WhisperModel 인스턴스 또는 None
    """
    global _whisper_model
    
    if not WHISPER_AVAILABLE:
        return None
    
    if _whisper_model is None:
        try:
            print(f"🤖 Whisper 모델 로드 중 (크기: {model_size})...")
            # CPU에서 실행, INT8 양자화로 속도 향상
            _whisper_model = WhisperModel(model_size, device="cpu", compute_type="int8")
            print(f"   ✅ 모델 로드 완료")
        except Exception as e:
            print(f"   ❌ 모델 로드 실패: {e}")
            return None
    
    return _whisper_model


def generate_word_timestamps(audio_path, language="ko"):
    """
    오디오 파일에서 단어 단위 타임스탬프를 추출합니다.
    
    Args:
        audio_path: TTS 오디오 파일 경로 (.mp3)
        language: 언어 코드 (기본값: "ko" - 한국어)
    
    Returns:
        단어별 타임스탬프 리스트:
        [
            {'start': 0.0, 'end': 0.5, 'word': '현재'},
            {'start': 0.5, 'end': 1.0, 'word': '영포티들의'},
            ...
        ]
        
        실패 시 빈 리스트 반환
    """
    
    if not WHISPER_AVAILABLE:
        print(f"  ⚠️  Whisper 사용 불가 - 자막 타임스탬프 추출 실패")
        return []
    
    if not os.path.exists(audio_path):
        print(f"  ❌ 오디오 파일 없음: {audio_path}")
        return []
    
    try:
        model = get_whisper_model("base")
        if model is None:
            return []
        
        print(f"  🎤 단어 타임스탬프 추출 중: {os.path.basename(audio_path)}")
        
        # Transcribe with word-level timestamps
        segments, info = model.transcribe(
            audio_path,
            language=language,
            word_timestamps=True,  # 단어별 타임스탬프 활성화
            vad_filter=True,       # Voice Activity Detection (침묵 제거)
            beam_size=5            # 검색 정확도 (높을수록 느리지만 정확)
        )
        
        word_list = []
        
        # 세그먼트에서 단어 추출
        for segment in segments:
            if hasattr(segment, 'words') and segment.words:
                for word_info in segment.words:
                    word_data = {
                        'start': round(word_info.start, 2),
                        'end': round(word_info.end, 2),
                        'word': word_info.word.strip()
                    }
                    word_list.append(word_data)
        
        print(f"     ✅ {len(word_list)}개 단어 추출 완료")
        
        return word_list
    
    except Exception as e:
        print(f"  ❌ 타임스탬프 추출 실패: {e}")
        import traceback
        traceback.print_exc()
        return []


def generate_sentence_fallback(audio_path, text, duration):
    """
    Whisper를 사용할 수 없을 때의 폴백: 전체 문장을 하나의 자막으로 반환
    
    Args:
        audio_path: 오디오 파일 경로 (사용 안 함)
        text: 표시할 텍스트
        duration: 오디오 길이 (초)
    
    Returns:
        단일 자막 리스트:
        [{'start': 0.0, 'end': duration, 'word': text}]
    """
    return [
        {
            'start': 0.0,
            'end': duration,
            'word': text
        }
    ]


def extract_all_scene_words(audio_files_dir, scenes):
    """
    모든 장면의 오디오 파일에서 단어별 타임스탬프를 추출합니다.
    
    Args:
        audio_files_dir: audio_files 디렉토리 경로
        scenes: generated_script.json의 scenes 리스트
    
    Returns:
        장면별 단어 타임스탬프 딕셔너리:
        {
            0: [{'start': 0.0, 'end': 0.5, 'word': '현재'}, ...],
            1: [...],
            ...
        }
    """
    print("\n📝 전체 장면 단어 타임스탬프 추출 시작...")
    
    # 오디오 파일 매핑
    audio_files = sorted([f for f in os.listdir(audio_files_dir) if f.endswith('.mp3')])
    scene_audio_map = {}
    
    for f in audio_files:
        parts = f.split('_')
        if len(parts) >= 2:
            try:
                idx = int(parts[1])
                # 가장 최신 파일 선택
                if idx not in scene_audio_map or f > scene_audio_map[idx]:
                    scene_audio_map[idx] = f
            except ValueError:
                continue
    
    # 각 장면별 단어 추출
    all_words = {}
    
    for scene_idx in sorted(scene_audio_map.keys()):
        audio_file = scene_audio_map[scene_idx]
        audio_path = os.path.join(audio_files_dir, audio_file)
        
        print(f"\n장면 {scene_idx + 1}:")
        words = generate_word_timestamps(audio_path, language="ko")
        
        if not words and scene_idx < len(scenes):
            # 폴백: Whisper 실패 시 전체 문장 사용
            print(f"  ⚠️  단어 추출 실패 - 문장 전체 사용")
            try:
                from moviepy.editor import AudioFileClip
                audio_clip = AudioFileClip(audio_path)
                duration = audio_clip.duration
                audio_clip.close()
                words = generate_sentence_fallback(audio_path, scenes[scene_idx]['text'], duration)
            except:
                words = []
        
        all_words[scene_idx] = words
    
    print(f"\n✅ 전체 {len(all_words)}개 장면의 단어 추출 완료\n")
    
    return all_words


# 테스트용 메인
if __name__ == "__main__":
    # 테스트: 단일 오디오 파일
    test_audio = "audio_files/scene_0_1766943234.mp3"
    
    if os.path.exists(test_audio):
        print("=" * 60)
        print("테스트: 단어 타임스탬프 추출")
        print("=" * 60)
        
        words = generate_word_timestamps(test_audio)
        
        if words:
            print("\n추출된 단어:")
            for w in words:
                print(f"  [{w['start']:.2f}s - {w['end']:.2f}s] {w['word']}")
        else:
            print("\n단어 추출 실패")
    else:
        print(f"테스트 파일 없음: {test_audio}")
