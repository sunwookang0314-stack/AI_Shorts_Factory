import os
import requests
import shutil
import json
import time

from PIL import Image, ImageDraw, ImageFont
import numpy as np

# 로컬 모듈 임포트
from .audio_analyzer import analyze_beats, get_best_cut_point
from .subtitle_extractor import generate_word_timestamps

# SFX 매핑 딕셔너리
SFX_MAPPING = {
    'transition': 'whoosh.mp3',
    'shock': 'boom.mp3',
    'fail': 'bruh.mp3',
    'success': 'ding.mp3',
    'laugh': 'joke.mp3',
    'glitch': 'funny.mp3',  # glitch/funny 효과음 (볼륨 주의)
    'typing': 'keyboard-typing.mp3'
}

# SFX 볼륨 설정 (각 효과음별 적정 볼륨)
SFX_VOLUMES = {
    'shock': 0.20,      # boom - 강렬한 충격
    'fail': 0.18,       # bruh - 실망/한심함
    'success': 0.25,    # ding - 성공 (적당히 밝게)
    'laugh': 0.12,      # joke - 웃음소리 (원래 시끄러움)
    'glitch': 0.08,     # funny - 매우 크므로 많이 줄임
    'typing': 0.15,     # 타이핑 소리
    'transition': 0.10  # whoosh (사용 안 함)
}

def download_bgm_from_url(url, save_path):
    """URL에서 파일을 다운로드하여 저장합니다."""
    try:
        response = requests.get(url)
        with open(save_path, "wb") as f:
            f.write(response.content)
        print(f"✅ 기본 BGM 다운로드 완료: {save_path}")
    except Exception as e:
        print(f"❌ 기본 BGM 다운로드 실패: {e}")

import textwrap

def create_subtitle_image(text, font_path, font_size=38, bg_color=(60, 60, 60), opacity=200, padding=25):
    """자막 이미지 생성"""
    try:
        font = ImageFont.truetype(font_path, font_size)
    except:
        font = ImageFont.load_default()

    if len(text) > 18:
        wrapped_text = textwrap.fill(text, width=18)
        lines = wrapped_text.split('\n')
    else:
        lines = [text]
    
    if len(lines) > 2:
        lines = [lines[0], ' '.join(lines[1:])]
        if len(lines[1]) > 20: 
            lines[1] = lines[1][:17] + "..."

    line_metrics = []
    for line in lines:
        left, top, right, bottom = font.getbbox(line)
        line_metrics.append({'w': right - left, 'h': bottom - (top if top > 0 else 0), 'top': top})

    max_width = max([m['w'] for m in line_metrics])
    total_height = sum([m['h'] for m in line_metrics]) + (len(lines) - 1) * 10

    img_width = max_width + padding * 2
    img_height = total_height + padding * 2

    img = Image.new('RGBA', (img_width, img_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    bg_rect = [0, 0, img_width, img_height]
    draw.rounded_rectangle(bg_rect, radius=18, fill=(*bg_color, opacity))

    current_y = padding
    for i, line in enumerate(lines):
        line_w = line_metrics[i]['w']
        line_x = (img_width - line_w) // 2
        draw.text((line_x, current_y), line, font=font, fill=(255, 255, 255, 255))
        current_y += line_metrics[i]['h'] + 10

    return np.array(img)

def get_subtitle_style_preset(style_name="default"):
    """자막 스타일 프리셋"""
    presets = {
        "default": {"font_size": 38, "bg_color": (60, 60, 60), "opacity": 200, "padding": 25, "position": 0.8},
        "large": {"font_size": 48, "bg_color": (40, 40, 40), "opacity": 230, "padding": 30, "position": 0.8},
        "minimal": {"font_size": 32, "bg_color": (80, 80, 80), "opacity": 160, "padding": 20, "position": 0.8},
    }
    return presets.get(style_name, presets["default"])

def create_zoom_clip(image_path, duration):
    """
    Ken Burns 효과 (줌인) - 9:16 쇼츠 규격
    안정적이고 빠른 로컬 연산
    """
    from PIL import Image as PILImage
    try:
        from moviepy import ImageClip
    except:
        from moviepy.editor import ImageClip
    
    # 이미지 로드
    img = PILImage.open(image_path)
    img_width, img_height = img.size
    
    # 9:16 비율 (1080x1920)
    target_width = 1080
    target_height = 1920
    target_ratio = target_width / target_height
    img_ratio = img_width / img_height
    
    # 화면 꽉 채우기 위해 크롭
    if img_ratio > target_ratio:
        # 이미지가 더 넓음 - 세로를 맞추고 가로 크롭
        new_height = target_height
        new_width = int(new_height * img_ratio)
        img_resized = img.resize((new_width, new_height), PILImage.Resampling.LANCZOS)
        
        # 중앙 크롭
        left = (new_width - target_width) // 2
        img_cropped = img_resized.crop((left, 0, left + target_width, target_height))
    else:
        # 이미지가 더 좁음 - 가로를 맞추고 세로 크롭
        new_width = target_width
        new_height = int(new_width / img_ratio)
        img_resized = img.resize((new_width, new_height), PILImage.Resampling.LANCZOS)
        
        # 중앙 크롭
        top = (new_height - target_height) // 2
        img_cropped = img_resized.crop((0, top, target_width, top + target_height))
    
    # 임시 저장
    import tempfile
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.png')
    img_cropped.save(temp_file.name, 'PNG')
    temp_file.close()
    
    # MoviePy 클립 생성 (부드러운 줌인 1.0 → 1.05)
    clip = ImageClip(temp_file.name)
    
    # MoviePy 2.0+ 호환성
    try:
        clip = clip.with_duration(duration)
    except AttributeError:
        clip = clip.set_duration(duration)
    
    # 동적 리사이즈 (줌인 효과)
    # MoviePy 2.0+에서는 fl 메서드 사용
    def zoom_in(get_frame, t):
        frame = get_frame(t)
        zoom_factor = 1.0 + 0.05 * (t / duration)
        h, w = frame.shape[:2]
        new_h, new_w = int(h * zoom_factor), int(w * zoom_factor)
        
        # PIL로 리사이즈
        from PIL import Image as PILImage
        img_pil = PILImage.fromarray(frame)
        img_resized = img_pil.resize((new_w, new_h), PILImage.Resampling.LANCZOS)
        
        # 중앙 크롭
        left = (new_w - w) // 2
        top = (new_h - h) // 2
        img_cropped = img_resized.crop((left, top, left + w, top + h))
        
        import numpy as np
        return np.array(img_cropped)
    
    try:
        # MoviePy 2.0+
        clip = clip.fl(zoom_in, apply_to=['mask'])
    except:
        try:
            # MoviePy 1.x
            clip = clip.resize(lambda t: 1.0 + 0.05 * (t / duration))
        except:
            # 최후의 폴백: 줌 효과 없이
            pass
    
    # 임시 파일 삭제
    try:
        os.remove(temp_file.name)
    except:
        pass
    
    return clip


def load_sfx(sfx_tag):
    """SFX 태그를 파일 경로로 변환"""
    if not sfx_tag or sfx_tag == "null":
        return None
    
    filename = SFX_MAPPING.get(sfx_tag)
    if not filename:
        return None
    
    base_dir = os.path.dirname(os.path.dirname(__file__))
    sfx_dir = os.path.join(base_dir, 'assets', 'sfx')
    sfx_path = os.path.join(sfx_dir, filename)
    
    if os.path.exists(sfx_path):
        return sfx_path
    else:
        return None

def create_video(output_filename="output.mp4", custom_bgm_path=None, bgm_volume=0.07, subtitle_style="default", use_word_subtitles=False):
    """
    최종 비디오 생성 - Ken Burns 효과 + 비트 동기화 + 단어별 자막
    
    Args:
        output_filename: 출력 파일명
        custom_bgm_path: BGM 파일 경로 (있으면 비트 동기화 활성화)
        bgm_volume: BGM 볼륨 (사용 안 함 - 유튜브/틱톡에서 추가)
        subtitle_style: 자막 스타일 프리셋
        use_word_subtitles: True면 단어별 자막, False면 문장별 자막
    """
    print("📦 MoviePy 라이브러리 로드 중...")
    try:
        from moviepy import ImageClip, AudioFileClip, concatenate_videoclips, CompositeVideoClip, CompositeAudioClip
    except ImportError:
        try:
            from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips, CompositeVideoClip, CompositeAudioClip
        except Exception as e:
            print(f"❌ MoviePy 로딩 실패: {e}")
            return None
    print("✅ MoviePy 로드 완료")
    
    try:
        import moviepy.video.fx.all as vfx
        import moviepy.audio.fx.all as afx
    except ImportError:
        try:
            from moviepy.editor import vfx, afx
        except:
            vfx, afx = None, None

    base_dir = os.path.dirname(os.path.dirname(__file__))
    image_dir = os.path.join(base_dir, 'image_files')
    audio_dir = os.path.join(base_dir, 'audio_files')
    
    # 폰트
    font_paths = [
        "C:\\Windows\\Fonts\\malgunbd.ttf",
        "C:\\Windows\\Fonts\\malgun.ttf",
    ]
    selected_font = "arial.ttf"
    for fp in font_paths:
        if os.path.exists(fp):
            selected_font = fp
            break

    print("\n🎬 비디오 렌더링 시작...")
    
    # ========== 비트 분석 (BGM이 있는 경우) ==========
    beat_data = None
    if custom_bgm_path and os.path.exists(custom_bgm_path):
        print("\n🎵 BGM 리듬 분석 활성화")
        beat_data = analyze_beats(custom_bgm_path)
    else:
        print("\n⚠️  BGM 없음 - 비트 동기화 비활성화 (기본 타이밍 사용)")
    
    beat_times = beat_data['beat_times'] if beat_data else []
    
    try:
        # 오디오 로드
        all_audio_files = sorted([f for f in os.listdir(audio_dir) if f.endswith('.mp3')])
        scene_audios_map = {}
        for f in all_audio_files:
            parts = f.split('_')
            if len(parts) >= 2:
                idx = int(parts[1])
                if idx not in scene_audios_map or f > scene_audios_map[idx]:
                    scene_audios_map[idx] = f
        
        final_audio_files = [scene_audios_map[i] for i in sorted(scene_audios_map.keys())]
        voice_clips = [AudioFileClip(os.path.join(audio_dir, f)) for f in final_audio_files]
        
        # concatenate_audioclips import
        try:
            from moviepy import concatenate_audioclips
        except:
            from moviepy.editor import concatenate_audioclips
            
        final_voiceover = concatenate_audioclips(voice_clips)
        total_duration = final_voiceover.duration
        
        # ========== 비트 동기화된 장면 길이 계산 ==========
        base_durations = [c.duration for c in voice_clips]
        
        if beat_times:
            print("\n🎵 비트 동기화 장면 길이 계산 중...")
            durations = []
            current_time = 0.0
            
            for i, tts_duration in enumerate(base_durations):
                # 비트에 맞춘 장면 길이 계산
                synced_duration = get_best_cut_point(current_time, tts_duration, beat_times)
                durations.append(synced_duration)
                
                wait_time = synced_duration - tts_duration
                print(f"  장면 {i+1}: TTS {tts_duration:.2f}초 → 비트 대기 +{wait_time:.2f}초 = {synced_duration:.2f}초")
                
                current_time += synced_duration
        else:
            print("\n⏱️  기본 타이밍 사용 (TTS 정확한 길이)")
            # 각 장면의 정확한 TTS 길이만 사용 (패딩 제거)
            durations = base_durations
        
        start_times = [sum(durations[:i]) for i in range(len(durations))]
        total_duration = sum(durations)
        
        print(f"\n🎙️ 총 영상 길이: {total_duration:.2f}초 (장면 {len(durations)}개)")
        print(f"   (TTS 총 길이: {sum(base_durations):.2f}초)")

        # 대본 로드
        with open(os.path.join(base_dir, "generated_script.json"), "r", encoding="utf-8") as f:
            script_data = json.load(f)
            scenes = script_data['scenes']

        # 이미지 파일
        image_files = sorted([f for f in os.listdir(image_dir) if f.endswith('.png') or f.endswith('.webp')], 
                             key=lambda x: int(x.split('_')[1].split('.')[0]) if '_' in x else 0)
        
        if not image_files:
            print("❌ 이미지 파일 없음")
            return None

        print(f"🎨 모든 장면에 Ken Burns 효과 적용 (9:16 쇼츠)...")

        # 모든 장면에 Ken Burns 효과 적용
        video_clips = []
        for i, img_name in enumerate(image_files):
            img_path = os.path.join(image_dir, img_name)
            scene_duration = durations[i] if i < len(durations) else 2.5
            
            print(f"  🎬 장면 {i+1}/{len(image_files)}: Ken Burns 효과 ({scene_duration:.2f}초)")
            
            # Ken Burns 클립 생성
            clip = create_zoom_clip(img_path, scene_duration)
            try:
                clip = clip.with_start(start_times[i] if i < len(start_times) else 0)
            except AttributeError:
                clip = clip.set_start(start_times[i] if i < len(start_times) else 0)
            video_clips.append(clip)
        
        # 비디오 합성
        bg_video = CompositeVideoClip(video_clips, size=(1080, 1920))

        # ========== 자막 생성 (단어별 or 문장별) ==========
        scenes_text = [scene['text'] for scene in scenes]
        style_config = get_subtitle_style_preset(subtitle_style)
        
        subtitle_clips = []
        
        if use_word_subtitles:
            # 단어별 자막 (faster-whisper 사용)
            print("\n📝 단어별 자막 생성 중 (Faster-Whisper)...")
            
            for i in range(min(len(scenes_text), len(final_audio_files))):
                audio_path = os.path.join(audio_dir, final_audio_files[i])
                scene_start = start_times[i]
                
                # 단어별 타임스탬프 추출
                words = generate_word_timestamps(audio_path, language="ko")
                
                if words:
                    # 각 단어에 대해 자막 생성
                    for word_data in words:
                        word_text = word_data['word']
                        word_start = scene_start + word_data['start']
                        word_end = scene_start + word_data['end']
                        word_duration = word_end - word_start
                        
                        # 단어 자막 이미지 생성 (작은 크기)
                        subtitle_array = create_subtitle_image(
                            word_text,
                            selected_font,
                            font_size=style_config["font_size"],
                            bg_color=style_config["bg_color"],
                            opacity=style_config["opacity"],
                            padding=style_config["padding"]
                        )
                        
                        txt_clip = ImageClip(subtitle_array)
                        try:
                            txt_clip = txt_clip.with_duration(word_duration).with_start(word_start)
                            pos = ('center', bg_video.h * style_config["position"] - (txt_clip.h / 2))
                            txt_clip = txt_clip.with_position(pos)
                        except AttributeError:
                            txt_clip = txt_clip.set_duration(word_duration).set_start(word_start)
                            pos = ('center', bg_video.h * style_config["position"] - (txt_clip.h / 2))
                            txt_clip = txt_clip.set_position(pos)
                        subtitle_clips.append(txt_clip)
                else:
                    # 폴백: 문장 전체
                    print(f"  ⚠️  장면 {i+1} 단어 추출 실패 - 문장 전체 사용")
                    subtitle_array = create_subtitle_image(
                        scenes_text[i],
                        selected_font,
                        font_size=style_config["font_size"],
                        bg_color=style_config["bg_color"],
                        opacity=style_config["opacity"],
                        padding=style_config["padding"]
                    )
                    txt_clip = ImageClip(subtitle_array)
                    try:
                        txt_clip = txt_clip.with_duration(durations[i]).with_start(start_times[i])
                        pos = ('center', bg_video.h * style_config["position"] - (txt_clip.h / 2))
                        txt_clip = txt_clip.with_position(pos)
                    except AttributeError:
                        txt_clip = txt_clip.set_duration(durations[i]).set_start(start_times[i])
                        pos = ('center', bg_video.h * style_config["position"] - (txt_clip.h / 2))
                        txt_clip = txt_clip.set_position(pos)
                    subtitle_clips.append(txt_clip)
            
            print(f"  ✅ 단어별 자막 {len(subtitle_clips)}개 생성 완료")
        else:
            # 문장별 자막 (기존 방식)
            print("\n📝 문장별 자막 생성 중...")
            for i in range(min(len(scenes_text), len(voice_clips))):
                subtitle_array = create_subtitle_image(
                    scenes_text[i], 
                    selected_font, 
                    font_size=style_config["font_size"],
                    bg_color=style_config["bg_color"],
                    opacity=style_config["opacity"],
                    padding=style_config["padding"]
                )
                txt_clip = ImageClip(subtitle_array)
                try:
                    txt_clip = txt_clip.with_duration(durations[i]).with_start(start_times[i])
                    pos = ('center', bg_video.h * style_config["position"] - (txt_clip.h / 2))
                    txt_clip = txt_clip.with_position(pos)
                except AttributeError:
                    txt_clip = txt_clip.set_duration(durations[i]).set_start(start_times[i])
                    pos = ('center', bg_video.h * style_config["position"] - (txt_clip.h / 2))
                    txt_clip = txt_clip.set_position(pos)
                subtitle_clips.append(txt_clip)

        final_video = CompositeVideoClip([bg_video] + subtitle_clips)
        
        # 오디오 믹싱 (Voice + SFX only, BGM 제거)
        audio_tracks = [final_voiceover]
        
        
        # 인트로 DING
        print(f"\n🔔 인트로 DING 추가...")
        intro_ding_path = load_sfx('success')
        if intro_ding_path:
            try:
                intro_ding = AudioFileClip(intro_ding_path)
                try:
                    intro_ding = intro_ding.with_start(0)
                except AttributeError:
                    intro_ding = intro_ding.set_start(0)
                try:
                    if hasattr(intro_ding, 'volumex'):
                        intro_ding = intro_ding.volumex(0.4)
                    else:
                        intro_ding = intro_ding.multiply_volume(0.4)
                except:
                    pass
                audio_tracks.append(intro_ding)
                print(f"  ✅ DING 완료")
            except:
                pass
        
        # SFX
        sfx_used = {}
        for i, scene in enumerate(scenes):
            if i < len(start_times):
                sfx_tag = scene.get('sfx_tag')
                
                if sfx_tag and sfx_tag != 'null' and sfx_tag not in sfx_used:
                    sfx_path = load_sfx(sfx_tag)
                    if sfx_path:
                        try:
                            sfx_clip = AudioFileClip(sfx_path)
                            try:
                                sfx_clip = sfx_clip.with_start(start_times[i])
                            except AttributeError:
                                sfx_clip = sfx_clip.set_start(start_times[i])
                            # SFX별 개별 볼륨 적용
                            volume = SFX_VOLUMES.get(sfx_tag, 0.15)
                            try:
                                if hasattr(sfx_clip, 'volumex'):
                                    sfx_clip = sfx_clip.volumex(volume)
                                else:
                                    sfx_clip = sfx_clip.multiply_volume(volume)
                            except:
                                pass
                            audio_tracks.append(sfx_clip)
                            sfx_used[sfx_tag] = True
                        except:
                            pass
        
        final_audio = CompositeAudioClip(audio_tracks)
        
        try:
            if hasattr(final_audio, 'audio_fadeout'):
                final_audio = final_audio.audio_fadeout(2)
        except:
            pass
            
        try:
            final_video = final_video.with_audio(final_audio)
        except AttributeError:
            final_video = final_video.set_audio(final_audio)

    except Exception as e:
        print(f"❌ 비디오 구성 오류: {e}")
        import traceback
        traceback.print_exc()
        return None

    # 저장
    output_path = os.path.join(base_dir, output_filename)
    
    print(f"\n💾 영상 저장 중...")
    
    try:
        final_video.write_videofile(
            output_path, 
            fps=24, 
            codec="libx264", 
            audio_codec="libmp3lame",
            temp_audiofile='temp-audio.mp3',
            remove_temp=True,
            logger="bar"
        )
    except Exception as e:
        print(f"❌ 저장 실패: {e}")
        return None
    
    # 정리
    final_video.close()
    for clip in video_clips: clip.close()
    for clip in subtitle_clips: clip.close()
    for clip in voice_clips: clip.close()
    
    print(f"✅ 완성: {output_path}")
    print(f"\n💡 업로드 팁: 유튜브/틱톡 업로드 시 '인기 급상승 음원'을 배경음악으로 추가하세요 (볼륨 5~10% 추천)")
    return output_path

if __name__ == "__main__":
    create_video()
