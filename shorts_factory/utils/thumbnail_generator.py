import os
import json
from PIL import Image, ImageDraw, ImageFont

def generate_thumbnail(video_path=None):
    """
    유튜브 쇼츠 스타일 고퀄리티 썸네일 생성
    - 그라데이션 오버레이
    - 자동 줄바꿈 텍스트
    - 깔끔한 디자인 (빨간 원 제거)
    """
    try:
        base_dir = os.path.dirname(os.path.dirname(__file__))
        
        # 대본 로드
        script_path = os.path.join(base_dir, "generated_script.json")
        if not os.path.exists(script_path):
            print("❌ generated_script.json 파일이 없습니다.")
            return None
        
        with open(script_path, "r", encoding="utf-8") as f:
            script_data = json.load(f)
        
        scenes = script_data.get('scenes', [])
        if not scenes:
            print("❌ 장면 데이터가 없습니다.")
            return None
        
        # 가장 임팩트 있는 자막 찾기 (중간부 선택)
        impact_index = len(scenes) // 2
        impact_text = scenes[impact_index]['text']
        
        # 해당 이미지 로드
        image_dir = os.path.join(base_dir, 'image_files')
        image_files = sorted([f for f in os.listdir(image_dir) if f.endswith('.png') or f.endswith('.webp')],
                             key=lambda x: int(x.split('_')[1].split('.')[0]) if '_' in x else 0)
        
        if impact_index >= len(image_files):
            impact_index = len(image_files) - 1
        
        base_image_path = os.path.join(image_dir, image_files[impact_index])
        base_img = Image.open(base_image_path).convert("RGBA")
        
        # 1080x1920 크기로 조정 (9:16)
        if base_img.size != (1080, 1920):
            base_img = base_img.resize((1080, 1920), Image.Resampling.LANCZOS)
        
        # RGB로 변환 (그라데이션용)
        base_img = base_img.convert("RGB")
        
        # 오버레이 레이어 생성
        overlay = Image.new('RGBA', base_img.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        
        # 상단 그라데이션 (검은색 반투명)
        for y in range(700):
            alpha = int(200 * (700 - y) / 700)  # 위로 갈수록 진해짐
            draw.rectangle([(0, y), (1080, y+1)], fill=(0, 0, 0, alpha))
        
        # 폰트 설정 (여러 옵션 시도)
        font_paths = [
            "C:\\Windows\\Fonts\\malgunbd.ttf",  # 맑은 고딕 볼드
            "C:\\Windows\\Fonts\\NanumGothicBold.ttf",
            "C:\\Windows\\Fonts\\ariblk.ttf",  # Arial Black
            "C:\\Windows\\Fonts\\impact.ttf"
        ]
        
        font = None
        font_size = 90
        for fp in font_paths:
            if os.path.exists(fp):
                try:
                    font = ImageFont.truetype(fp, font_size)
                    break
                except:
                    pass
        
        if not font:
            font = ImageFont.load_default()
        
        # 텍스트 자동 줄바꿈 (최대 너비 950px)
        max_width = 950
        lines = []
        words = impact_text.split()
        current_line = ""
        
        for word in words:
            test_line = current_line + word + " "
            bbox = draw.textbbox((0, 0), test_line, font=font)
            line_width = bbox[2] - bbox[0]
            
            if line_width <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line.strip())
                current_line = word + " "
        
        if current_line:
            lines.append(current_line.strip())
        
        # 텍스트 그리기 (상단 중앙, 드롭 섀도우)
        y_offset = 180
        line_height = font_size + 30
        
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font)
            text_width = bbox[2] - bbox[0]
            text_x = (1080 - text_width) // 2
            
            # 드롭 섀도우 (검은색, 굵게)
            shadow_offsets = [(4, 4), (-4, 4), (4, -4), (-4, -4), (4, 0), (-4, 0), (0, 4), (0, -4)]
            for offset in shadow_offsets:
                draw.text((text_x + offset[0], y_offset + offset[1]), line, font=font, fill=(0, 0, 0, 255))
            
            # 메인 텍스트 (노란색)
            draw.text((text_x, y_offset), line, font=font, fill=(255, 255, 0, 255))
            
            y_offset += line_height
        
        # 합성
        base_img = base_img.convert("RGBA")
        final_img = Image.alpha_composite(base_img, overlay)
        
        # RGB로 변환하여 저장
        final_img = final_img.convert("RGB")
        thumbnail_path = os.path.join(base_dir, "thumbnail.jpg")
        final_img.save(thumbnail_path, "JPEG", quality=95)
        
        print(f"✅ 고퀄리티 썸네일 생성 완료: {thumbnail_path}")
        return thumbnail_path
        
    except Exception as e:
        print(f"❌ 썸네일 생성 중 오류: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    generate_thumbnail()
