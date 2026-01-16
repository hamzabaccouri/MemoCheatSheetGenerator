"""
Gallery App — Side-by-side comparison of generated images by topic and type.
Creates composite images and slideshow videos showing all styles for a given topic.
"""

import gradio as gr
import os
import subprocess
import shutil
from PIL import Image, ImageDraw, ImageFont
from prompts_parser import load_prompt_battery

# Configuration
IMAGES_DIR = "generated_images"
OUTPUT_DIR = "gallery_output"
FRAMES_DIR = os.path.join(OUTPUT_DIR, "frames")
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(FRAMES_DIR, exist_ok=True)

# Load prompt info for style names
PROMPTS_FILE = "promptsbattery.json"
prompts_data = load_prompt_battery(PROMPTS_FILE)

# Topics mapping (slug -> display name)
TOPICS = {
    "excel": "Les raccourcis Excel indispensables",
    "accueil_tel": "Accueil téléphonique : bonnes pratiques",
    "management": "Les 4 styles de management",
    "securite": "Règles de sécurité au poste de travail",
    "reclamation": "Procédure de traitement d'une réclamation client",
    "digital_timeline": "Évolution du digital en entreprise (2010-2025)",
    "teletravail_vs": "Télétravail vs présentiel"
}

# Prompt categories
MEMO_IDS = ["M01", "M02", "M03", "M04", "M05", "M06", "M07", "M08"]
CHEATSHEET_IDS = ["C01", "C02", "C03", "C04", "C05", "C06"]
SPECIALIZED_IDS = ["D01", "D02", "D03", "D04"]


def get_style_name(prompt_id):
    """Get the style name for a prompt ID."""
    if prompt_id in prompts_data:
        return prompts_data[prompt_id].get("name", prompt_id)
    return prompt_id


def find_images_for_topic(topic_slug, prompt_ids, model_filter=None):
    """
    Find all images matching the topic and prompt IDs.
    Returns list of (filepath, prompt_id, model) tuples.
    """
    images = []
    
    for filename in os.listdir(IMAGES_DIR):
        if not filename.endswith(".png"):
            continue
            
        # Parse filename: {Model}_{topic}_{ID}.png
        parts = filename.replace(".png", "").split("_")
        if len(parts) >= 3:
            model = parts[0]  # GPT or Gemini
            # Topic might have underscores, so join middle parts
            file_topic = "_".join(parts[1:-1])
            prompt_id = parts[-1]
            
            if file_topic == topic_slug and prompt_id in prompt_ids:
                if model_filter is None or model == model_filter:
                    filepath = os.path.join(IMAGES_DIR, filename)
                    images.append((filepath, prompt_id, model))
    
    # Sort by prompt ID
    images.sort(key=lambda x: (x[1], x[2]))
    return images


def create_labeled_frame(filepath, prompt_id, model, frame_width=1280, frame_height=720):
    """
    Create a single frame with the image centered and style label at the top.
    Returns PIL Image.
    """
    # Create frame background
    frame = Image.new("RGB", (frame_width, frame_height), color=(30, 30, 40))
    draw = ImageDraw.Draw(frame)
    
    # Load font
    try:
        font_title = ImageFont.truetype("arial.ttf", 36)
        font_subtitle = ImageFont.truetype("arial.ttf", 24)
    except:
        font_title = ImageFont.load_default()
        font_subtitle = font_title
    
    # Get style info
    style_name = get_style_name(prompt_id)
    
    # Draw title at top
    title = f"{prompt_id} — {style_name}"
    subtitle = f"Modèle: {model}"
    
    # Center title
    bbox = draw.textbbox((0, 0), title, font=font_title)
    title_width = bbox[2] - bbox[0]
    title_x = (frame_width - title_width) // 2
    draw.text((title_x, 20), title, fill=(255, 255, 255), font=font_title)
    
    # Center subtitle
    bbox = draw.textbbox((0, 0), subtitle, font=font_subtitle)
    sub_width = bbox[2] - bbox[0]
    sub_x = (frame_width - sub_width) // 2
    draw.text((sub_x, 65), subtitle, fill=(180, 180, 180), font=font_subtitle)
    
    # Load and resize image to fit in remaining space
    try:
        img = Image.open(filepath)
        
        # Calculate available space for image
        img_area_top = 110
        img_area_height = frame_height - img_area_top - 20
        img_area_width = frame_width - 40
        
        # Scale image to fit
        ratio = min(img_area_width / img.width, img_area_height / img.height)
        new_width = int(img.width * ratio)
        new_height = int(img.height * ratio)
        img_resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Center image in frame
        img_x = (frame_width - new_width) // 2
        img_y = img_area_top + (img_area_height - new_height) // 2
        
        frame.paste(img_resized, (img_x, img_y))
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
        draw.text((frame_width//2 - 50, frame_height//2), "Image Error", fill=(255, 0, 0), font=font_subtitle)
    
    return frame


def create_composite_image(images, thumbnail_height=400, add_labels=True):
    """
    Create a horizontal composite of images with style labels above each.
    """
    if not images:
        return None
    
    thumbnails = []
    labels = []
    
    for filepath, prompt_id, model in images:
        try:
            img = Image.open(filepath)
            ratio = thumbnail_height / img.height
            new_width = int(img.width * ratio)
            img_resized = img.resize((new_width, thumbnail_height), Image.Resampling.LANCZOS)
            thumbnails.append(img_resized)
            
            style_name = get_style_name(prompt_id)
            label = f"{prompt_id}\n{style_name}"
            labels.append(label)
        except Exception as e:
            print(f"Error loading {filepath}: {e}")
    
    if not thumbnails:
        return None
    
    label_height = 60 if add_labels else 0
    padding = 10
    total_width = sum(t.width for t in thumbnails) + (len(thumbnails) - 1) * padding
    total_height = thumbnail_height + label_height + padding
    
    composite = Image.new("RGB", (total_width, total_height), color=(255, 255, 255))
    draw = ImageDraw.Draw(composite)
    
    try:
        font_small = ImageFont.truetype("arial.ttf", 11)
    except:
        font_small = ImageFont.load_default()
    
    x_offset = 0
    for i, (thumb, label) in enumerate(zip(thumbnails, labels)):
        if add_labels:
            lines = label.split("\n")
            y_text = padding // 2
            for line in lines:
                bbox = draw.textbbox((0, 0), line, font=font_small)
                text_width = bbox[2] - bbox[0]
                text_x = x_offset + (thumb.width - text_width) // 2
                draw.text((text_x, y_text), line, fill=(0, 0, 0), font=font_small)
                y_text += 18
        
        composite.paste(thumb, (x_offset, label_height + padding // 2))
        x_offset += thumb.width + padding
    
    return composite


def generate_comparison(topic_slug, category, model_choice):
    """Generate comparison image for selected topic and category."""
    
    if category == "Fiches Mémo (M01-M08)":
        prompt_ids = MEMO_IDS
    elif category == "Cheat Sheets (C01-C06)":
        prompt_ids = CHEATSHEET_IDS
    elif category == "Spécialisés (D01-D04)":
        prompt_ids = SPECIALIZED_IDS
    else:
        prompt_ids = MEMO_IDS + CHEATSHEET_IDS + SPECIALIZED_IDS
    
    model_filter = None
    if model_choice == "GPT Image 1.5 only":
        model_filter = "GPT"
    elif model_choice == "Gemini only":
        model_filter = "Gemini"
    
    images = find_images_for_topic(topic_slug, prompt_ids, model_filter)
    
    if not images:
        return None, f"❌ Aucune image trouvée pour {TOPICS.get(topic_slug, topic_slug)} / {category}"
    
    composite = create_composite_image(images, thumbnail_height=350)
    
    if composite is None:
        return None, "❌ Erreur lors de la création de l'image composite"
    
    output_filename = f"comparison_{topic_slug}_{category.split()[0]}_{model_choice.split()[0]}.png"
    output_path = os.path.join(OUTPUT_DIR, output_filename)
    composite.save(output_path, "PNG")
    
    info = f"""✅ **Comparaison créée!**

**Sujet:** {TOPICS.get(topic_slug, topic_slug)}
**Catégorie:** {category}
**Modèle:** {model_choice}
**Images:** {len(images)}
**Fichier:** `{output_filename}`
**Dimensions:** {composite.width} x {composite.height} px"""
    
    return output_path, info


def generate_slideshow(topic_slug, category, model_choice, duration_per_slide):
    """
    Generate a video slideshow using FFmpeg.
    Each frame shows one image with its style label.
    """
    
    if category == "Fiches Mémo (M01-M08)":
        prompt_ids = MEMO_IDS
    elif category == "Cheat Sheets (C01-C06)":
        prompt_ids = CHEATSHEET_IDS
    elif category == "Spécialisés (D01-D04)":
        prompt_ids = SPECIALIZED_IDS
    else:
        prompt_ids = MEMO_IDS + CHEATSHEET_IDS + SPECIALIZED_IDS
    
    model_filter = None
    if model_choice == "GPT Image 1.5 only":
        model_filter = "GPT"
    elif model_choice == "Gemini only":
        model_filter = "Gemini"
    
    images = find_images_for_topic(topic_slug, prompt_ids, model_filter)
    
    if not images:
        return None, f"❌ Aucune image trouvée pour {TOPICS.get(topic_slug, topic_slug)} / {category}"
    
    # Clean frames directory
    for f in os.listdir(FRAMES_DIR):
        os.remove(os.path.join(FRAMES_DIR, f))
    
    # Generate labeled frames
    print(f"Generating {len(images)} frames...")
    for i, (filepath, prompt_id, model) in enumerate(images):
        frame = create_labeled_frame(filepath, prompt_id, model)
        frame_path = os.path.join(FRAMES_DIR, f"frame_{i:04d}.png")
        frame.save(frame_path, "PNG")
        print(f"  Frame {i+1}/{len(images)}: {prompt_id} ({model})")
    
    # Generate video with FFmpeg
    output_filename = f"slideshow_{topic_slug}_{category.split()[0]}_{model_choice.split()[0]}.mp4"
    output_path = os.path.join(OUTPUT_DIR, output_filename)
    
    # FFmpeg command: input frames at 1/duration fps, output at 30fps for smooth transitions
    fps = 1 / duration_per_slide
    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-framerate", str(fps),
        "-i", os.path.join(FRAMES_DIR, "frame_%04d.png"),
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-vf", "fps=30",
        "-preset", "fast",
        output_path
    ]
    
    print(f"Running FFmpeg: {' '.join(ffmpeg_cmd)}")
    
    try:
        result = subprocess.run(ffmpeg_cmd, capture_output=True, text=True, timeout=120)
        if result.returncode != 0:
            print(f"FFmpeg error: {result.stderr}")
            return None, f"❌ FFmpeg error: {result.stderr[:200]}"
    except FileNotFoundError:
        return None, "❌ FFmpeg not found. Please install FFmpeg and add it to PATH."
    except subprocess.TimeoutExpired:
        return None, "❌ FFmpeg timeout (>120s)"
    
    total_duration = len(images) * duration_per_slide
    
    info = f"""🎬 **Slideshow créé!**

**Sujet:** {TOPICS.get(topic_slug, topic_slug)}
**Catégorie:** {category}
**Modèle:** {model_choice}
**Slides:** {len(images)}
**Durée par slide:** {duration_per_slide}s
**Durée totale:** {total_duration:.1f}s
**Fichier:** `{output_filename}`"""
    
    return output_path, info


# =============================================================================
# Gradio UI
# =============================================================================

with gr.Blocks(title="Image Gallery & Slideshow", theme=gr.themes.Soft()) as demo:
    
    gr.Markdown("""
# 🖼️ Galerie de Comparaison & Slideshow

Créez une image composite ou une vidéo slideshow regroupant tous les styles générés pour un sujet donné.
""")
    
    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("### ⚙️ Configuration")
            
            topic_input = gr.Dropdown(
                choices=list(TOPICS.keys()),
                label="📝 Sujet",
                value="excel"
            )
            
            topic_display = gr.Markdown(f"**{TOPICS['excel']}**")
            
            category_input = gr.Dropdown(
                choices=[
                    "Fiches Mémo (M01-M08)",
                    "Cheat Sheets (C01-C06)",
                    "Spécialisés (D01-D04)",
                    "Tous"
                ],
                label="📂 Catégorie",
                value="Fiches Mémo (M01-M08)"
            )
            
            model_input = gr.Dropdown(
                choices=["Tous les modèles", "GPT Image 1.5 only", "Gemini only"],
                label="🤖 Modèle",
                value="Tous les modèles"
            )
            
            gr.Markdown("---")
            generate_btn = gr.Button("🎨 Créer Image Composite", variant="primary", size="lg")
            
            gr.Markdown("### 🎬 Slideshow Video")
            duration_input = gr.Slider(
                minimum=1, maximum=5, value=2, step=0.5,
                label="⏱️ Durée par slide (secondes)"
            )
            slideshow_btn = gr.Button("🎬 Créer Slideshow Vidéo", variant="secondary", size="lg")
            
        with gr.Column(scale=2):
            gr.Markdown("### 🖼️ Image Composite")
            output_image = gr.Image(label="Image Composite", type="filepath")
            image_info = gr.Markdown("")
            
            gr.Markdown("### 🎬 Slideshow Vidéo")
            output_video = gr.Video(label="Slideshow")
            video_info = gr.Markdown("")
    
    # Event handlers
    topic_input.change(
        fn=lambda x: f"**{TOPICS.get(x, x)}**",
        inputs=[topic_input],
        outputs=[topic_display]
    )
    
    generate_btn.click(
        fn=generate_comparison,
        inputs=[topic_input, category_input, model_input],
        outputs=[output_image, image_info]
    )
    
    slideshow_btn.click(
        fn=generate_slideshow,
        inputs=[topic_input, category_input, model_input, duration_input],
        outputs=[output_video, video_info]
    )

if __name__ == "__main__":
    demo.launch(server_port=7863)
