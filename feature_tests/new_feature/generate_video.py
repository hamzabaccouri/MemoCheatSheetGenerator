"""
Decomposition Video Generator - Dynamic Title Placement
Each image has custom (x, y) coordinates for title to avoid blocking content.
"""

import os
import subprocess
import glob
import shutil
from PIL import Image, ImageDraw, ImageFont

# Configuration
WORK_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(WORK_DIR, "extracted_content", "word", "media")
TEMP_DIR = os.path.join(WORK_DIR, "_temp_frames")
MUSIC_DIR = os.path.join(os.path.dirname(WORK_DIR), "manager_video")

DURATION_PER_SLIDE = 4
TARGET_WIDTH = 1280
TARGET_HEIGHT = 720

# EXACT frame sequence with DYNAMIC positioning
# Format: (image_name, title, x_position, y_position)
# Coordinates are for 1280x720 output
FRAME_SEQUENCE = [
    # Graph 1 — Phase 1 : Décomposition
    ("TITLE", "Phase 1 : Décomposition", 0, 0),
    ("image1.png", "Ce qu'on reçoit : un sujet, un profil", 30, 80),  # TOP LEFT (per user annotation)
    ("image2.png", "L'IA structure le concept", 480, 80),  # TOP LEFT, same x, lower y
    ("image3.png", "Résultat : des briques prêtes à apprendre", 500, 80),  # BOTTOM RIGHT near Brique 7 (per user "HERE")
    
    # Graph 2 — Stratégie A : Expert humain (circular flow)
    ("TITLE", "Stratégie A : Expert humain dans la boucle", 0, 0),
    ("image4.png", "L'IA propose une décomposition", 240, 50),  # TOP (near step 1)
    ("image5.png", "Résultat : briques générées", 900, 180),  # RIGHT SIDE (near step 2)
    ("image6.png", "L'expert évalue (score 1–5)", 900, 470),  # BOTTOM RIGHT (near step 3)
    ("image7.png", "On identifie les erreurs", 80, 450),  # BOTTOM LEFT (near step 4)
    ("image8.png", "On ajuste, on recommence → meilleur résultat", 0, 180),  # TOP LEFT (near step 5)
    
    # Graph 3 — Stratégie B : LLM juge (circular flow)
    ("TITLE", "Stratégie B : LLM juge (boucle automatique)", 0, 0),
    ("image9.png", "L'IA génère", 420, 30),  # TOP LEFT (near LLM Générateur)
    ("image10.png", "Briques produites", 1010, 350),  # RIGHT SIDE (near Décomposition)
    ("image11.png", "Une autre IA évalue", 350, 550),  # BOTTOM CENTER (near LLM Juge)
    ("image12.png", "Score insuffisant → on régénère", 30, 30),  # LEFT SIDE (near Score<seuil loop)
    ("image13.png", "Score ok → validé (sans regard humain)", 900, 480),  # BOTTOM RIGHT (near validée)
    
    # Graph 4 — Stratégie C : Conseil multi-LLM (top-to-bottom tree)
    ("TITLE", "Stratégie C : Conseil multi-LLM", 0, 0),
    ("image14.png", "Un sujet, plusieurs IA", 220, 30),  # BOTTOM LEFT
    ("image15.png", "4 modèles travaillent en //", 5, 180),  # BOTTOM LEFT
    ("image16.png", "4 propositions différentes", 5, 320),  # BOTTOM LEFT
    ("image17.png", "Chacun juge les autres (à l'aveugle)", 450, 450),  # BOTTOM LEFT
    ("image18.png", "Un arbitre consolide", 300, 600),  # LEFT of Chairman
    ("image19.png", "Résultat final (complexe et coûteux)", 850, 480),  # LEFT SIDE
    
    # Graph 5 — Comparaison (cards appearing)
    ("TITLE", "Comparaison", 0, 0),
    ("image20.png", "L'expert guide — RECOMMANDÉ", 5, 70),  # TOP of Card A
    ("image21.png", "L'IA s'auto-évalue — SECOURS", 470, 70),  # TOP of Card B
    ("image22.png", "Plusieurs IA débattent — EXPÉRIMENTAL", 850, 70),  # TOP of Card C
    ("image23.png", "Notre priorité : A → B → C", 470, 620),  # BOTTOM CENTER
]


def get_font(size=32, bold=False):
    """Get a font."""
    try:
        font_name = "arialbd.ttf" if bold else "arial.ttf"
        return ImageFont.truetype(font_name, size)
    except:
        try:
            path = "C:/Windows/Fonts/"
            font_name = "arialbd.ttf" if bold else "arial.ttf"
            return ImageFont.truetype(path + font_name, size)
        except:
            return ImageFont.load_default()


def create_title_slide(title_text):
    """Create a premium title slide."""
    img = Image.new("RGB", (TARGET_WIDTH, TARGET_HEIGHT))
    draw = ImageDraw.Draw(img)
    
    # Rich dark gradient
    for y in range(TARGET_HEIGHT):
        ratio = y / TARGET_HEIGHT
        r = int(25 + ratio * 15)
        g = int(20 + ratio * 30)
        b = int(60 + ratio * 40)
        draw.line([(0, y), (TARGET_WIDTH, y)], fill=(r, g, b))
    
    # Glow effect
    glow_img = Image.new("RGBA", (TARGET_WIDTH, TARGET_HEIGHT), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow_img)
    
    cx, cy = TARGET_WIDTH // 2, TARGET_HEIGHT // 2
    for radius in range(300, 0, -10):
        alpha = int(30 * (1 - radius / 300))
        r = int(100 + 50 * (1 - radius / 300))
        g = int(120 + 60 * (1 - radius / 300))
        b = int(200 + 55 * (1 - radius / 300))
        glow_draw.ellipse(
            [cx - radius, cy - radius, cx + radius, cy + radius],
            fill=(r, g, b, alpha)
        )
    
    img = Image.alpha_composite(img.convert("RGBA"), glow_img).convert("RGB")
    draw = ImageDraw.Draw(img)
    
    # Draw title
    font = get_font(52, bold=True)
    bbox = draw.textbbox((0, 0), title_text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    x = (TARGET_WIDTH - text_width) // 2
    y = (TARGET_HEIGHT - text_height) // 2
    
    # Shadow
    draw.text((x + 2, y + 2), title_text, fill=(0, 0, 0), font=font)
    draw.text((x, y), title_text, fill=(255, 255, 255), font=font)
    
    # Accent line
    line_y = y + text_height + 25
    line_width = min(text_width, 400)
    line_x = (TARGET_WIDTH - line_width) // 2
    
    for i in range(line_width):
        ratio = i / line_width
        r = int(80 + ratio * 100)
        g = int(200 - ratio * 80)
        b = int(255 - ratio * 55)
        draw.line([(line_x + i, line_y), (line_x + i, line_y + 3)], fill=(r, g, b))
    
    return img


def create_image_slide(image_path, title_text, title_x, title_y):
    """
    Create image slide with title at SPECIFIC (x, y) position.
    Supports multi-line titles.
    """
    img = Image.open(image_path).convert("RGB")
    
    # Resize
    img_ratio = img.width / img.height
    target_ratio = TARGET_WIDTH / TARGET_HEIGHT
    
    if img_ratio > target_ratio:
        new_width = TARGET_WIDTH
        new_height = int(TARGET_WIDTH / img_ratio)
    else:
        new_height = TARGET_HEIGHT
        new_width = int(TARGET_HEIGHT * img_ratio)
    
    img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    background = Image.new("RGB", (TARGET_WIDTH, TARGET_HEIGHT), (250, 250, 252))
    
    x_offset = (TARGET_WIDTH - new_width) // 2
    y_offset = (TARGET_HEIGHT - new_height) // 2
    background.paste(img, (x_offset, y_offset))
    
    # Title at SPECIFIC position
    if title_text:
        overlay = Image.new("RGBA", (TARGET_WIDTH, TARGET_HEIGHT), (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        
        font = get_font(20, bold=True)
        lines = title_text.split("\n")
        
        # Calculate dimensions
        line_height = 26
        total_height = len(lines) * line_height
        
        max_width = 0
        for line in lines:
            bbox = overlay_draw.textbbox((0, 0), line, font=font)
            max_width = max(max_width, bbox[2] - bbox[0])
        
        # Badge
        padding_x = 12
        padding_y = 8
        badge_width = max_width + padding_x * 2
        badge_height = total_height + padding_y * 2
        
        # Ensure badge stays within frame
        badge_x = min(title_x, TARGET_WIDTH - badge_width - 10)
        badge_y = min(title_y, TARGET_HEIGHT - badge_height - 10)
        badge_x = max(10, badge_x)
        badge_y = max(10, badge_y)
        
        # Draw rounded badge
        overlay_draw.rounded_rectangle(
            [(badge_x, badge_y), (badge_x + badge_width, badge_y + badge_height)],
            radius=8,
            fill=(30, 45, 70, 220)
        )
        
        background = Image.alpha_composite(
            background.convert("RGBA"), overlay
        ).convert("RGB")
        
        # Draw text
        draw = ImageDraw.Draw(background)
        text_y = badge_y + padding_y
        for line in lines:
            draw.text((badge_x + padding_x, text_y), line, fill=(255, 255, 255), font=font)
            text_y += line_height
    
    return background


def generate_frames():
    """Generate all frames with dynamic positioning."""
    if os.path.exists(TEMP_DIR):
        shutil.rmtree(TEMP_DIR)
    os.makedirs(TEMP_DIR)
    
    frame_count = 0
    
    for item in FRAME_SEQUENCE:
        img_name, title, x, y = item
        
        if img_name == "TITLE":
            print(f"  [TITLE] {title}")
            frame = create_title_slide(title)
        else:
            img_path = os.path.join(IMAGES_DIR, img_name)
            if not os.path.exists(img_path):
                print(f"  ⚠️ Missing: {img_name}")
                continue
            title_short = title.replace("\n", " ")[:40]
            print(f"  [IMAGE] {img_name} @ ({x},{y}) → '{title_short}...'")
            frame = create_image_slide(img_path, title, x, y)
        
        frame_path = os.path.join(TEMP_DIR, f"frame_{frame_count:04d}.png")
        frame.save(frame_path, "PNG")
        frame_count += 1
    
    print(f"\n  ✅ Generated {frame_count} frames")
    return frame_count


def create_base_video(num_frames):
    """Create base video."""
    fps = 1 / DURATION_PER_SLIDE
    
    frames_pattern = os.path.join(TEMP_DIR, "frame_%04d.png")
    base_video = os.path.join(TEMP_DIR, "base_video.mp4")
    
    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(fps),
        "-i", frames_pattern,
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-vf", "fps=30",
        "-preset", "fast",
        base_video
    ]
    
    print("\n  Creating base video...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  ❌ FFmpeg error: {result.stderr[:300]}")
        return None
    
    return base_video


def add_music_to_video(base_video, music_path, output_path):
    """Add music, looping if needed."""
    print(f"  🎵 Adding: {os.path.basename(music_path)}")
    
    cmd = [
        "ffmpeg", "-y",
        "-i", base_video,
        "-stream_loop", "-1",
        "-i", music_path,
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        "-map", "0:v:0",
        "-map", "1:a:0",
        output_path
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0


def cleanup():
    if os.path.exists(TEMP_DIR):
        shutil.rmtree(TEMP_DIR)
    print("  🧹 Cleaned up")


# Define graph sections by their indices in FRAME_SEQUENCE
# Graph 1: 0-3 (4 items), Graph 2: 4-9 (6 items), Graph 3: 10-16 (7 items), Graph 4: 17-23 (7 items), Graph 5: 24-28 (5 items)
GRAPH_1 = FRAME_SEQUENCE[0:4]   # Phase 1 : Décomposition (title + 3 images)
GRAPH_2 = FRAME_SEQUENCE[4:10]  # Stratégie A : Expert humain (title + 5 images)
GRAPH_5 = FRAME_SEQUENCE[24:29] # Comparaison (title + 4 images) - FIXED!

# Video variants to generate
VIDEO_VARIANTS = [
    # (name_suffix, sequence)
    ("G1_G5", GRAPH_1 + GRAPH_5),                    # Graph 1 + Graph 5
    ("G1_G5_G2", GRAPH_1 + GRAPH_5 + GRAPH_2),       # Graph 1 + Graph 5 + Graph 2
]


def generate_frames_for_sequence(sequence):
    """Generate frames for a specific sequence."""
    if os.path.exists(TEMP_DIR):
        shutil.rmtree(TEMP_DIR)
    os.makedirs(TEMP_DIR)
    
    frame_count = 0
    
    for item in sequence:
        img_name, title, x, y = item
        
        if img_name == "TITLE":
            print(f"    [TITLE] {title}")
            frame = create_title_slide(title)
        else:
            img_path = os.path.join(IMAGES_DIR, img_name)
            if not os.path.exists(img_path):
                print(f"    ⚠️ Missing: {img_name}")
                continue
            title_short = title.replace("\n", " ")[:40]
            print(f"    [IMAGE] {img_name} @ ({x},{y}) → '{title_short}...'")
            frame = create_image_slide(img_path, title, x, y)
        
        frame_path = os.path.join(TEMP_DIR, f"frame_{frame_count:04d}.png")
        frame.save(frame_path, "PNG")
        frame_count += 1
    
    print(f"    ✅ Generated {frame_count} frames")
    return frame_count


def main():
    print("=" * 60)
    print("  DECOMPOSITION VIDEO - 4 VARIANTS")
    print("  • Version 1: Graph 1 + Graph 5 (2 music tracks)")
    print("  • Version 2: Graph 1 + Graph 5 + Graph 2 (2 music tracks)")
    print("=" * 60)
    
    if not os.path.exists(IMAGES_DIR):
        print(f"  ❌ Missing: {IMAGES_DIR}")
        return
    
    mp3_files = glob.glob(os.path.join(MUSIC_DIR, "*.mp3"))
    if not mp3_files:
        print("  ❌ No MP3 files found in manager_video folder")
        return
    
    print(f"\n  Found {len(mp3_files)} music tracks")
    
    for variant_name, sequence in VIDEO_VARIANTS:
        print(f"\n{'='*60}")
        print(f"  📽️ Creating variant: {variant_name}")
        print(f"  📊 Frames: {len(sequence)}")
        print(f"{'='*60}")
        
        # Generate frames for this variant
        print(f"\n  1️⃣ Generating frames...")
        num_frames = generate_frames_for_sequence(sequence)
        
        if num_frames == 0:
            print("  ❌ No frames generated")
            continue
        
        # Create base video
        print(f"\n  2️⃣ Creating base video...")
        base_video = create_base_video(num_frames)
        
        if not base_video:
            continue
        
        # Add each music track
        print(f"\n  3️⃣ Adding music...")
        for mp3_path in mp3_files:
            mp3_name = os.path.splitext(os.path.basename(mp3_path))[0]
            clean_name = "".join(c if c.isalnum() or c in "_ -" else "_" for c in mp3_name)[:20]
            output_path = os.path.join(WORK_DIR, f"{variant_name}_{clean_name}.mp4")
            
            if add_music_to_video(base_video, mp3_path, output_path):
                print(f"    ✅ Created: {os.path.basename(output_path)}")
        
        cleanup()
    
    print("\n" + "=" * 60)
    print("  ✅ ALL DONE!")
    print(f"  📁 {WORK_DIR}")
    print("  📽️ Created 4 videos:")
    print("     • G1_G5 + Music A")
    print("     • G1_G5 + Music B")
    print("     • G1_G5_G2 + Music A")
    print("     • G1_G5_G2 + Music B")
    print("=" * 60)


if __name__ == "__main__":
    main()

