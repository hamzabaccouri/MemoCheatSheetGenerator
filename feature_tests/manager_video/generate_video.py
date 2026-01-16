"""
Manager Video Generator
Creates videos from phase images with labels, ending with GIF animation.
Generates TWO versions - one with each music track.

FEATURES:
- Labels at TOP with dark blue background (high visibility)
- GIF labeled as Phase 6 : Expansion
- Generates video for each MP3 file found
"""

import os
import subprocess
import glob
from PIL import Image, ImageDraw, ImageFont

# Configuration
WORK_DIR = os.path.dirname(os.path.abspath(__file__))
TEMP_DIR = os.path.join(WORK_DIR, "_temp_frames")
DURATION_PER_IMAGE = 4  # seconds
TARGET_WIDTH = 1280
TARGET_HEIGHT = 720

# File ordering and labels
FILE_ORDER = [
    ("overview.jpg", "Assistant d'apprentissage IA côté apprenant"),
    ("phase0_profilage.png", "Phase 0 : Profilage"),
    ("phase1_decomposition_1.jpg", "Phase 1 : Décomposition"),
    ("phase2_graphe_1.jpg", "Phase 2 : Graphe"),
    ("phase3_planification.jpg", "Phase 3 : Planification"),
    ("phase3_planification_1.jpg", "Phase 3 : Planification"),
    ("phase3_planification_3.jpg", "Phase 3 : Planification"),
    ("phase3_plannification_4.jpg", "Phase 3 : Planification"),
    ("phase4_apprentissage_1.jpg", "Phase 4 : Apprentissage"),
    ("phase4_apprentissage_2.jpg", "Phase 4 : Apprentissage"),
    ("phase4_apprentissage_3.jpg", "Phase 4 : Apprentissage"),
    ("phase4_apprentissage_4.jpg", "Phase 4 : Apprentissage"),
    ("phase4_apprentissage_5.jpg", "Phase 4 : Apprentissage"),
    ("phase4_apprentissage_6.jpg", "Phase 4 : Apprentissage"),
    ("phase5_validation_1.jpg", "Phase 5 : Validation"),
    ("phase5_validation_2.jpg", "Phase 5 : Validation"),
    ("phase5_validation_3.jpg", "Phase 5 : Validation"),
    ("phase6_expansion_1.jpg", "Phase 6 : Expansion"),
]

GIF_FILE = "animation.gif"
GIF_LABEL = "Phase 6 : Expansion"


def get_font(size=32):
    """Get a font for labels."""
    try:
        return ImageFont.truetype("arial.ttf", size)
    except:
        try:
            return ImageFont.truetype("C:/Windows/Fonts/arial.ttf", size)
        except:
            return ImageFont.load_default()


def add_label_to_image(img, label, target_size=(TARGET_WIDTH, TARGET_HEIGHT)):
    """
    Resize image to target size and add label at TOP with eye-catching dark blue background.
    """
    # Resize to fit target while maintaining aspect ratio
    img = img.convert("RGB")
    img.thumbnail(target_size, Image.Resampling.LANCZOS)
    
    # Create new image with target size (center the resized image)
    new_img = Image.new("RGB", target_size, (245, 247, 250))
    x_offset = (target_size[0] - img.width) // 2
    y_offset = (target_size[1] - img.height) // 2
    new_img.paste(img, (x_offset, y_offset))
    
    # Add label at TOP with DARK BLUE background for visibility
    if label:
        font = get_font(38)  # Slightly larger font
        
        # Calculate text position
        bbox = ImageDraw.Draw(new_img).textbbox((0, 0), label, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Position at TOP center
        text_x = (target_size[0] - text_width) // 2
        text_y = 18
        
        # Draw DARK BLUE background bar at TOP (high contrast)
        bar_height = text_y + text_height + 28
        
        # Create overlay
        overlay = Image.new("RGBA", target_size, (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        
        # Dark blue bar - very visible
        bar_color = (20, 50, 100, 235)  # Dark blue, high opacity
        overlay_draw.rectangle(
            [(0, 0), (target_size[0], bar_height)],
            fill=bar_color
        )
        new_img = Image.alpha_composite(new_img.convert("RGBA"), overlay).convert("RGB")
        
        # Draw WHITE text on dark background
        draw = ImageDraw.Draw(new_img)
        draw.text((text_x, text_y), label, fill=(255, 255, 255), font=font)
    
    return new_img


def add_label_to_gif_frames(gif_path, label, target_size=(TARGET_WIDTH, TARGET_HEIGHT)):
    """Process GIF and add label to each frame."""
    frames = []
    gif = Image.open(gif_path)
    
    try:
        while True:
            frame = gif.copy().convert("RGB")
            labeled_frame = add_label_to_image(frame, label, target_size)
            frames.append(labeled_frame)
            gif.seek(gif.tell() + 1)
    except EOFError:
        pass
    
    return frames


def prepare_frames():
    """Create labeled frames from source images."""
    os.makedirs(TEMP_DIR, exist_ok=True)
    
    # Clean temp directory
    for f in os.listdir(TEMP_DIR):
        fpath = os.path.join(TEMP_DIR, f)
        if os.path.isfile(fpath):
            os.remove(fpath)
    
    frame_count = 0
    
    # Process each image
    for filename, label in FILE_ORDER:
        filepath = os.path.join(WORK_DIR, filename)
        if not os.path.exists(filepath):
            print(f"  ⚠️ Missing: {filename}")
            continue
        
        print(f"  Processing: {filename}")
        img = Image.open(filepath)
        labeled_img = add_label_to_image(img, label)
        
        # Save frame
        frame_path = os.path.join(TEMP_DIR, f"frame_{frame_count:04d}.png")
        labeled_img.save(frame_path, "PNG")
        frame_count += 1
    
    print(f"\n  ✅ Created {frame_count} labeled frames")
    return frame_count


def create_base_video(num_frames):
    """Create base video without music."""
    
    fps = 1 / DURATION_PER_IMAGE
    
    # Part 1: Video from static frames
    frames_pattern = os.path.join(TEMP_DIR, "frame_%04d.png")
    part1_video = os.path.join(TEMP_DIR, "part1.mp4")
    
    cmd1 = [
        "ffmpeg", "-y",
        "-framerate", str(fps),
        "-i", frames_pattern,
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-vf", f"fps=30",
        "-preset", "fast",
        part1_video
    ]
    
    print("\n  Creating video from images...")
    result = subprocess.run(cmd1, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  ❌ FFmpeg error: {result.stderr[:500]}")
        return None
    
    # Part 2: Process GIF with label
    gif_path = os.path.join(WORK_DIR, GIF_FILE)
    part2_video = os.path.join(TEMP_DIR, "part2.mp4")
    
    if os.path.exists(gif_path):
        print("  Processing GIF with Phase 6 label...")
        
        gif_frames = add_label_to_gif_frames(gif_path, GIF_LABEL)
        for i, frame in enumerate(gif_frames):
            frame_path = os.path.join(TEMP_DIR, f"gif_frame_{i:04d}.png")
            frame.save(frame_path, "PNG")
        
        gif_frames_pattern = os.path.join(TEMP_DIR, "gif_frame_%04d.png")
        cmd2 = [
            "ffmpeg", "-y",
            "-framerate", "10",
            "-i", gif_frames_pattern,
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-vf", "fps=30",
            "-preset", "fast",
            part2_video
        ]
        result = subprocess.run(cmd2, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"  ⚠️ GIF processing failed")
            return part1_video
    else:
        return part1_video
    
    # Part 3: Concatenate
    print("  Concatenating parts...")
    concat_list = os.path.join(TEMP_DIR, "concat.txt")
    with open(concat_list, "w") as f:
        f.write(f"file '{part1_video}'\n")
        f.write(f"file '{part2_video}'\n")
    
    base_video = os.path.join(TEMP_DIR, "base_video.mp4")
    cmd3 = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", concat_list,
        "-c", "copy",
        base_video
    ]
    result = subprocess.run(cmd3, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  ❌ Concat error")
        return part1_video
    
    return base_video


def add_music_to_video(base_video, music_path, output_path):
    """Add music to video, looping audio if shorter than video."""
    print(f"  🎵 Adding music: {os.path.basename(music_path)}")
    
    # Use -stream_loop -1 to loop audio indefinitely, then -shortest to cut at video end
    cmd = [
        "ffmpeg", "-y",
        "-i", base_video,
        "-stream_loop", "-1",  # Loop audio infinitely
        "-i", music_path,
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",  # Stop when video ends
        "-map", "0:v:0",
        "-map", "1:a:0",
        output_path
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  ⚠️ Music add failed: {result.stderr[:200]}")
        return False
    return True


def cleanup():
    """Remove temporary files."""
    import shutil
    if os.path.exists(TEMP_DIR):
        shutil.rmtree(TEMP_DIR)
    print("  🧹 Cleaned up temp files")


def main():
    print("=" * 60)
    print("  MANAGER VIDEO GENERATOR")
    print("  Labels: TOP position, Dark Blue background")
    print("  GIF: Labeled as Phase 6 : Expansion")
    print("=" * 60)
    
    print("\n1️⃣ Preparing labeled frames...")
    num_frames = prepare_frames()
    
    if num_frames == 0:
        print("  ❌ No frames created. Check your images.")
        return
    
    print("\n2️⃣ Creating base video...")
    base_video = create_base_video(num_frames)
    
    if not base_video:
        print("  ❌ Base video creation failed")
        return
    
    # Find all MP3 files
    mp3_files = glob.glob(os.path.join(WORK_DIR, "*.mp3"))
    
    print(f"\n3️⃣ Found {len(mp3_files)} music file(s)")
    
    if len(mp3_files) == 0:
        # No music - just save base video
        output_path = os.path.join(WORK_DIR, "palais_mental_demo.mp4")
        os.rename(base_video, output_path)
        print(f"  ✅ Created: {os.path.basename(output_path)} (no music)")
    else:
        # Create version for each music file
        for i, mp3_path in enumerate(mp3_files):
            mp3_name = os.path.splitext(os.path.basename(mp3_path))[0]
            # Clean filename
            clean_name = "".join(c if c.isalnum() or c in "_ -" else "_" for c in mp3_name)[:30]
            output_path = os.path.join(WORK_DIR, f"palais_mental_{clean_name}.mp4")
            
            success = add_music_to_video(base_video, mp3_path, output_path)
            if success:
                print(f"  ✅ Created: {os.path.basename(output_path)}")
    
    cleanup()
    
    print("\n" + "=" * 60)
    print("  ✅ VIDEO GENERATION COMPLETE!")
    print(f"  📁 Location: {WORK_DIR}")
    print(f"  ⏱️ Duration: ~{num_frames * DURATION_PER_IMAGE + 12}s per video")
    print("=" * 60)


if __name__ == "__main__":
    main()
