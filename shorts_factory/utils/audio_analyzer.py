"""
오디오 리듬 분석기 - Librosa를 사용한 비트/온셋 검출
"""

import librosa
import numpy as np


def analyze_beats(audio_path):
    """
    librosa를 사용하여 BGM의 비트(Beat)와 온셋(Onset)을 분석합니다.
    
    Args:
        audio_path: BGM 파일 경로
    
    Returns:
        {
            'tempo': float,           # BPM
            'beat_times': list,       # 비트 타임스탬프 (강박)
            'onset_times': list,      # 온셋 타임스탬프 (음악적 공격 지점)
            'duration': float         # 전체 길이
        }
        
        실패 시 None 반환
    """
    try:
        print(f"🎵 음악 리듬 분석 중: {audio_path}")
        
        # 오디오 로드
        y, sr = librosa.load(audio_path, sr=None)
        duration = len(y) / sr
        
        # 비트 감지 (강박)
        tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
        beat_times = librosa.frames_to_time(beat_frames, sr=sr)
        
        # 온셋 감지 (음악적 공격 지점 - 더 많은 전환 포인트)
        onset_frames = librosa.onset.onset_detect(
            y=y, 
            sr=sr,
            wait=int(sr * 0.3),        # 최소 0.3초 간격
            pre_avg=3,
            post_avg=3,
            pre_max=3,
            post_max=3
        )
        onset_times = librosa.frames_to_time(onset_frames, sr=sr)
        
        print(f"  ✅ 리듬 분석 완료:")
        print(f"     - 템포: {tempo:.1f} BPM")
        print(f"     - 비트: {len(beat_times)}개")
        print(f"     - 온셋: {len(onset_times)}개")
        print(f"     - 길이: {duration:.2f}초")
        
        return {
            'tempo': float(tempo),
            'beat_times': beat_times.tolist(),
            'onset_times': onset_times.tolist(),
            'duration': duration
        }
    
    except Exception as e:
        print(f"  ⚠️ 리듬 분석 실패: {e}")
        return None


def get_best_cut_point(current_time, tts_duration, beat_times, max_wait=0.8):
    """
    TTS가 끝난 후 가장 가까운 비트 타이밍을 찾아 자연스러운 전환 지점을 계산합니다.
    
    핵심 로직:
    - TTS가 끝나는 시점: current_time + tts_duration
    - 그 직후에 오는 비트를 찾아서 해당 시점까지 영상을 유지
    - "말이 끝나고 -> 음악의 '쿵!' 박자까지 기다렸다가 -> 전환"
    
    Args:
        current_time: 현재 장면 시작 시간 (초)
        tts_duration: TTS 오디오 길이 (초)
        beat_times: 비트 타임스탬프 리스트
        max_wait: 비트를 기다리는 최대 시간 (초, 기본값 0.8초)
    
    Returns:
        float: 장면 지속 시간 (초)
               - 적절한 비트가 있으면: 해당 비트까지의 시간
               - 비트가 너무 멀면: tts_duration + 0.5 (폴백)
    """
    
    # 비트 정보가 없으면 기본값 반환
    if not beat_times or len(beat_times) == 0:
        return tts_duration + 0.5
    
    tts_end_time = current_time + tts_duration
    beat_array = np.array(beat_times)
    
    # TTS 끝난 후에 오는 비트들만 필터링
    future_beats = beat_array[beat_array > tts_end_time]
    
    if len(future_beats) == 0:
        # 이후 비트가 없으면 폴백
        return tts_duration + 0.5
    
    # 가장 가까운 미래 비트
    next_beat = future_beats[0]
    wait_time = next_beat - tts_end_time
    
    # 비트가 너무 멀면 (max_wait 초과) 폴백
    if wait_time > max_wait:
        return tts_duration + 0.5
    
    # 비트까지 기다림
    scene_duration = next_beat - current_time
    
    return scene_duration


def analyze_bgm_beats(bgm_path):
    """
    [레거시 함수 - 하위 호환성 유지]
    librosa를 사용하여 BGM의 비트(박자)를 분석합니다.
    
    새 코드에서는 analyze_beats()를 사용하세요.
    """
    try:
        print(f"🎵 BGM 비트 분석 중: {bgm_path}")
        
        # 오디오 로드
        y, sr = librosa.load(bgm_path, sr=None)
        
        # 비트 감지
        tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
        beat_times = librosa.frames_to_time(beat_frames, sr=sr)
        
        print(f"  ✅ 비트 분석 완료: {len(beat_times)}개 비트, 템포 {tempo:.1f} BPM")
        
        return {
            'tempo': tempo,
            'beat_times': beat_times.tolist(),
            'duration': len(y) / sr
        }
    
    except Exception as e:
        print(f"  ⚠️ 비트 분석 실패 (librosa 없음?): {e}")
        return None


def find_nearest_beat(target_time, beat_times):
    """
    주어진 시간(target_time)에서 가장 가까운 비트 시간을 찾습니다.
    """
    if not beat_times or len(beat_times) == 0:
        return target_time
    
    beat_array = np.array(beat_times)
    idx = np.argmin(np.abs(beat_array - target_time))
    return beat_array[idx]


def sync_to_beat(scene_end_times, beat_times):
    """
    각 장면의 끝 시간을 가장 가까운 비트에 맞춥니다.
    """
    if not beat_times:
        return scene_end_times
    
    synced_times = []
    for end_time in scene_end_times:
        synced_time = find_nearest_beat(end_time, beat_times)
        synced_times.append(synced_time)
    
    return synced_times

