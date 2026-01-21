# -*- coding: utf-8 -*-
import sys
import io

# Windows 콘솔 인코딩 수정
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

print("🚀 라이브러리 로딩 중...")
import os
import json
import shutil
import glob
from datetime import datetime
from dotenv import load_dotenv

from utils.script_generator import generate_script
from utils.audio_generator import generate_audio
from utils.image_generator import generate_image
from utils.music_generator import generate_music
from utils.video_generator import create_video
from utils.thumbnail_generator import generate_thumbnail
# BGM 자동 생성 제거 - 유튜브/틱톡에서 직접 추가

print("✅ 기본 모듈 로딩 완료!")

def init_directories():
    """작업 디렉토리를 초기화합니다."""
    base_dir = os.path.dirname(__file__)
    dirs = [
        os.path.join(base_dir, 'audio_files'),
        os.path.join(base_dir, 'image_files')
    ]
    
    for d in dirs:
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(d)
    print("✅ 디렉토리 초기화 완료.")

def manage_output_files():
    """결과 영상 폴더를 관리합니다. (최대 10개 유지, 초과 시 사용자 선택 삭제)"""
    base_dir = os.path.dirname(__file__)
    mp4_files = glob.glob(os.path.join(base_dir, "output_*.mp4"))
    
    # 생성 시간 순으로 정렬 (오래된 것부터)
    mp4_files.sort(key=os.path.getctime)
    
    # 10개 초과 시 사용자 선택
    if len(mp4_files) > 10:
        print(f"\n⚠️ 영상 파일이 {len(mp4_files)}개로 10개를 초과했습니다.")
        print("삭제할 영상을 선택하세요:\n")
        
        for idx, file_path in enumerate(mp4_files, 1):
            file_name = os.path.basename(file_path)
            file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB
            created_time = datetime.fromtimestamp(os.path.getctime(file_path)).strftime("%Y-%m-%d %H:%M")
            print(f"{idx}. {file_name} ({file_size:.1f}MB, {created_time})")
        
        print(f"\n💡 삭제할 영상 번호를 입력하세요 (쉼표로 구분, 예: 1,2,3):")
        delete_choice = input("번호 선택: ").strip()
        
        try:
            delete_indices = [int(x.strip()) - 1 for x in delete_choice.split(',')]
            deleted_count = 0
            
            for idx in sorted(delete_indices, reverse=True):
                if 0 <= idx < len(mp4_files):
                    file_to_delete = mp4_files[idx]
                    try:
                        os.remove(file_to_delete)
                        print(f"🗑️ 삭제 완료: {os.path.basename(file_to_delete)}")
                        deleted_count += 1
                    except Exception as e:
                        print(f"⚠️ 삭제 실패 ({os.path.basename(file_to_delete)}): {e}")
            
            print(f"\n✅ 총 {deleted_count}개 파일 삭제 완료")
        except Exception as e:
            print(f"⚠️ 입력 오류: {e}")
            print("삭제를 건너뜁니다.")

def show_edit_menu(video_data):
    """단일 영상에 대한 수정 메뉴를 표시하고 처리합니다."""
    base_dir = os.path.dirname(__file__)
    
    # 데이터 언팩 (BGM 제거됨)
    video_path = video_data['video_path']
    scenes = video_data['scenes']
    character_desc = video_data['character_desc']
    selected_voice_id = video_data['voice_id']
    
    while True:
        print("\n" + "="*50)
        print("🎨 영상 수정 메뉴")
        print("="*50)
        print("1. 🖼️  영상 변경 (이미지 재생성)")
        print("2. 🎤 목소리 변경 (오디오 재생성)")
        print("3. 🔊 BGM 볼륨 조절")
        print("4. 💬 자막 스타일 변경")
        print("5. 📸 썸네일 추출")
        print("6. 🔙 메인 메뉴로")
        print("="*50)
        
        choice = input("\n원하는 옵션 번호를 선택하세요: ").strip()
        
        if choice == "1":
            # 영상 변경 (이미지 재생성)
            print("\n🖼️  이미지 재생성 중...")
            image_dir = os.path.join(base_dir, 'image_files')
            if os.path.exists(image_dir):
                shutil.rmtree(image_dir)
            os.makedirs(image_dir)
            
            for i, scene in enumerate(scenes):
                print(f"🎨 이미지 생성 중 ({i+1}/{len(scenes)})")
                generate_image(scene['image_prompt'], i, character_desc=character_desc, shot_type=scene.get('shot_type', 'character'))
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"output_{timestamp}.mp4"
            video_path = create_video(output_filename)
            manage_output_files()
            print(f"✅ 새 영상 생성 완료: {video_path}")
            video_data['video_path'] = video_path
        
        elif choice == "2":
            # 목소리 변경
            print("\n🎤 목소리 선택...")
            print("1. 귓속말 (여자)")
            print("2. 장난스러운 (남자)")
            print("3. 진중한 (남자)")
            voice_choice = input("목소리 번호: ").strip()
            
            if voice_choice == "1":
                selected_voice_id = os.getenv("VOICE_ID_WOMAN_WHISPER")
            elif voice_choice == "2":
                selected_voice_id = os.getenv("VOICE_ID_MAN_PLAYFUL")
            else:
                selected_voice_id = os.getenv("VOICE_ID_MAN_SERIOUS")
            
            print("🎙️ 오디오 재생성 중...")
            audio_dir = os.path.join(base_dir, 'audio_files')
            if os.path.exists(audio_dir):
                shutil.rmtree(audio_dir)
            os.makedirs(audio_dir)
            
            for i, scene in enumerate(scenes):
                print(f"🎤 오디오 생성 중 ({i+1}/{len(scenes)})")
                generate_audio(scene['text'], i, voice_id=selected_voice_id)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"output_{timestamp}.mp4"
            video_path = create_video(output_filename, custom_bgm_path=active_bgm_path)
            manage_output_files()
            print(f"✅ 새 영상 생성 완료: {video_path}")
            video_data['video_path'] = video_path
            video_data['voice_id'] = selected_voice_id
        
        elif choice == "3":
            # 자막 스타일 변경
            print("\n💬 자막 스타일 선택")
            print("1. 기본 (38px, 회색 배경)")
            print("2. 크고 진한 (48px, 진한 배경)")
            print("3. 작고 미니멀 (32px, 밝은 배경)")
            print("4. 상단 배치")
            print("5. 투명 배경")
            style_choice = input("스타일 번호: ").strip()
            
            style_map = {"1": "default", "2": "large", "3": "minimal", "4": "top", "5": "transparent"}
            selected_style = style_map.get(style_choice, "default")
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"output_{timestamp}.mp4"
            video_path = create_video(output_filename, custom_bgm_path=active_bgm_path, subtitle_style=selected_style)
            manage_output_files()
            print(f"✅ 새 영상 생성 완료: {video_path}")
            video_data['video_path'] = video_path
        
        elif choice == "5":
            # 썸네일 추출
            print("\n📸 썸네일 생성 중...")
            thumbnail_path = generate_thumbnail(video_path)
            if thumbnail_path:
                print(f"✅ 썸네일 저장 완료: {thumbnail_path}")
            else:
                print("⚠️ 썸네일 생성에 실패했습니다.")
        
        elif choice == "6":
            # 메인 메뉴로
            return
        
        else:
            print("⚠️ 잘못된 선택입니다. 1-7 중 하나를 선택하세요.")

def main():
    print("🔍 시스템 환경 설정 중...")
    
    # Pillow 패치
    print("  - Pillow 패치 적용 중...")
    try:
        import PIL.Image
        if not hasattr(PIL.Image, 'ANTIALIAS'):
            PIL.Image.ANTIALIAS = PIL.Image.LANCZOS
        print("  ✅ Pillow 패치 완료.")
    except Exception as e:
        print(f"  ⚠️ Pillow 패치 중 오류: {e}")

    # ImageMagick 설정
    print("  - ImageMagick 설정 중...")
    os.environ["IMAGEMAGICK_BINARY"] = r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe"
    print("  ✅ ImageMagick 설정 완료.")

    load_dotenv()

    print("\n=== High-End AI 쇼츠 자동 생성 시스템 ===")
    
    # 생성 모드 선택
    print("\n--- 📹 생성 모드 선택 ---")
    print("1. 단일 생성 (1개)")
    print("2. 배치 생성 (2-10개)")
    mode_choice = input("\n생성 모드를 선택하세요 (기본 1): ").strip()
    
    batch_count = 1
    topics = []
    
    if mode_choice == "2":
        while True:
            try:
                batch_count = int(input("\n생성할 영상 개수를 입력하세요 (2-10): ").strip())
                if 2 <= batch_count <= 10:
                    break
                else:
                    print("⚠️ 2~10 사이의 숫자를 입력하세요.")
            except:
                print("⚠️ 올바른 숫자를 입력하세요.")
        
        print(f"\n{batch_count}개의 주제를 입력하세요:")
        for i in range(batch_count):
            topic = input(f"주제 {i+1}: ").strip()
            if topic:
                topics.append(topic)
        
        if not topics:
            print("⚠️ 주제가 입력되지 않았습니다. 단일 생성 모드로 전환합니다.")
            batch_count = 1
    
    # 목소리 선택 (배치 전체에 적용)
    print("\n--- 🎤 목소리 선택 ---")
    print("1. 귓속말 (여자)")
    print("2. 장난스러운 (남자)")
    print("3. 진중한 (남자 - 기본)")
    voice_choice = input("원하는 목소리 번호를 선택하세요 (기본 3): ")
    
    if voice_choice == "1":
        selected_voice_id = os.getenv("VOICE_ID_WOMAN_WHISPER")
        voice_desc = "여자 귓속말"
    elif voice_choice == "2":
        selected_voice_id = os.getenv("VOICE_ID_MAN_PLAYFUL")
        voice_desc = "남자 장난스러운"
    else:
        selected_voice_id = os.getenv("VOICE_ID_MAN_SERIOUS")
        voice_desc = "남자 진중한"
    
    if not selected_voice_id:
        print("⚠️ 선택한 목소리 ID가 .env에 없습니다. 기본값을 사용합니다.")
        selected_voice_id = os.getenv("VOICE_ID_MAN_SERIOUS")
        voice_desc = "남자 진중한"
    
    print(f"✅ 선택된 목소리: {voice_desc}")
    
    # 이미지 퀄리티 선택
    print("\n--- 🎨 이미지 퀄리티 선택 ---")
    print("1. ⚡ 빠른 모드 (가성비, 장당 $0.003, 추천)")
    print("2. 🔥 극강 실사 (그록 수준, 장당 $0.04, 10배 비쌈)")
    quality_choice = input("원하는 퀄리티 번호를 선택하세요 (기본 1): ").strip()
    
    if quality_choice == "2":
        os.environ["FLUX_MODEL"] = "flux-1.1-pro"
        print("✅ 선택된 모드: 🔥 극강 실사 모드 (Flux-1.1-Pro)")
        print("   ⚠️  비용 주의: 13장 기준 약 $0.52")
    else:
        os.environ["FLUX_MODEL"] = "flux-schnell"
        print("✅ 선택된 모드: ⚡ 빠른 모드 (Flux-Schnell)")
    
    # 배치 생성 루프
    batch_videos = []  # 배치 모드에서 생성된 영상 데이터 저장
    
    for batch_index in range(batch_count):
        if batch_count > 1:
            print(f"\n{'='*60}")
            print(f"🎬 영상 {batch_index + 1}/{batch_count} 생성 중...")
            print(f"{'='*60}")
        
        # 디렉토리 초기화
        init_directories()
        base_dir = os.path.dirname(__file__)
        
        # BGM 청소
        old_bgm = os.path.join(base_dir, 'bgm.mp3')
        if os.path.exists(old_bgm):
            try:
                os.remove(old_bgm)
            except:
                pass
        
        # 주제 입력
        if batch_count > 1 and topics:
            topic = topics[batch_index]
            print(f"\n📝 주제: {topic}")
        else:
            topic = input("\n주제 입력 (예: 우주 여행의 신비) : ")
            if not topic:
                print("주제가 입력되지 않았습니다.")
                return
        
        # 대본 생성
        print("\n대본 및 고품질 이미지 프롬프트 생성 중...")
        
        # 영상 길이 입력
        duration_input = input("원하는 영상 길이 (15-60초, 기본 20초): ").strip()
        target_duration = 20
        if duration_input:
            try:
                target_duration = int(duration_input)
                if target_duration < 15 or target_duration > 60:
                    print("⚠️ 범위를 벗어납니다. 20초로 설정합니다.")
                    target_duration = 20
            except:
                print("⚠️ 잘못된 입력입니다. 20초로 설정합니다.")
                target_duration = 20
        print(f"✅ 설정: {target_duration}초")
        
        script_data = generate_script(topic, target_duration)
        
        if not script_data or 'scenes' not in script_data:
            print("❌ 대본 생성에 실패했습니다.")
            continue
        
        print("  ✅ 대본 생성 완료.")
        
        
        # BGM 제거 - 유튜브/틱톡에서 직접 추가
        active_bgm_path = None # BGM 생성 로직 제거로 인해 None으로 설정
        
        # 대본 저장
        with open(os.path.join(base_dir, "generated_script.json"), "w", encoding="utf-8") as f:
            json.dump(script_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n🎬 영상 제목: {script_data.get('title', '제목 없음')}")
        print(f"📄 총 {len(script_data['scenes'])}개의 장면")
        
        # 이미지 및 오디오 생성
        scenes = script_data['scenes']
        character_desc = script_data.get('character_description', None)
        
        for i, scene in enumerate(scenes):
            print(f"\n--- [장면 {i+1}] 진행 중 ---")
            generate_audio(scene['text'], i, voice_id=selected_voice_id)
            generate_image(scene['image_prompt'], i, character_desc=character_desc, shot_type=scene.get('shot_type', 'character'))
        
        # 영상 합성
        print("\n🎞️ 최종 영상 합성 중...")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"output_{timestamp}.mp4"
        
        video_path = create_video(output_filename)
        
        if video_path:
            manage_output_files()
            print(f"\n✨ 영상 {batch_index + 1}/{batch_count} 완료! ✨")
            print(f"🎁 최종 영상: {video_path}")
            
            # 배치 데이터 저장
            batch_videos.append({
                'video_path': video_path,
                'topic': topic,
                'scenes': scenes,
                'character_desc': character_desc,
                'voice_id': selected_voice_id,
                'title': script_data.get('title', '제목 없음')
            })
        else:
            print(f"\n❌ 영상 {batch_index + 1} 생성 실패")
    
    # 배치 완료 후 처리
    if batch_count == 1 and len(batch_videos) == 1:
        # 단일 모드: 수정 메뉴
        show_edit_menu(batch_videos[0])
        print("\n👋 프로그램을 종료합니다. 수고하셨습니다!")
    
    elif batch_count > 1 and len(batch_videos) > 0:
        # 배치 모드: 영상 선택 후 수정
        while True:
            print(f"\n{'='*60}")
            print(f"🎉 배치 생성 완료! 총 {len(batch_videos)}개의 영상")
            print(f"{'='*60}")
            print("\n📹 생성된 영상 목록:")
            
            for idx, video_data in enumerate(batch_videos, 1):
                print(f"{idx}. {video_data['title']} ({os.path.basename(video_data['video_path'])})")
            
            print("\n💡 수정할 영상 번호를 입력하세요 (종료하려면 'q'):")
            edit_choice = input("번호 선택: ").strip()
            
            if edit_choice.lower() == 'q':
                print("\n👋 프로그램을 종료합니다. 수고하셨습니다!")
                break
            
            try:
                edit_idx = int(edit_choice) - 1
                if 0 <= edit_idx < len(batch_videos):
                    print(f"\n🎬 '{batch_videos[edit_idx]['title']}' 수정 모드")
                    show_edit_menu(batch_videos[edit_idx])
                else:
                    print("⚠️ 올바른 번호를 입력하세요.")
            except:
                print("⚠️ 올바른 번호를 입력하세요.")

if __name__ == "__main__":
    main()
