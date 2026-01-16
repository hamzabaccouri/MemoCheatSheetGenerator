import gradio as gr
import os
import base64
from prompts_parser import (
    get_master_styles, 
    get_format_options, 
    build_master_prompt,
    get_style_label,
    get_style_instructions,
    get_style_choices
)
from image_gen_utils import generate_image_openai, generate_image_gemini

# Loading Data from JSON
MASTER_FILE = "masterprompt.json"
styles_list = get_master_styles(MASTER_FILE)
style_choices = get_style_choices(MASTER_FILE)
format_options = get_format_options(MASTER_FILE)

OUTPUT_DIR = "gradio_generated_master"
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

models = ["Nano Banana Pro (gemini-3-pro-image-preview)", "GPT Image 1.5 (gpt-image-1.5)"]
languages = ["français", "anglais", "espagnol", "allemand"]

def generate_master(model_choice, topic, style_key, format_val, lang):
    """Generate image using the Master Prompt engine."""
    
    # Build the complete prompt
    final_prompt = build_master_prompt(
        sujet=topic,
        style=style_key,
        format_val=format_val,
        langue=lang,
        file_path=MASTER_FILE
    )
    
    style_label = get_style_label(style_key, MASTER_FILE)
    print(f"Generating: {topic} / {style_label} / {format_val}...")
    
    result = None
    if "GPT" in model_choice:
        result = generate_image_openai(final_prompt)
    else:
        result = generate_image_gemini(final_prompt)
        
    if not result:
        return None, "❌ Error generating image. Check API keys."
    
    # Save with descriptive filename
    model_short = "GPT" if "GPT" in model_choice else "Gemini"
    filename = f"MASTER_{model_short}_{style_key}_{topic[:15].replace(' ', '_')}.png"
    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(base64.b64decode(result['image_b64']))
        
    cost_info = f"""✅ **Success!**

**Estimated Cost:** ${result['cost']:.3f}
**Duration:** {result['duration']:.2f}s
**Model:** {result['model']}
**Style:** {style_label}
**Saved:** `{filename}`"""
    return filepath, cost_info

def update_style_info(style_label_with_key):
    """Update the style description when selection changes."""
    # Extract key from "key - Label" format
    style_key = style_label_with_key.split(" - ")[0] if " - " in style_label_with_key else style_label_with_key
    instructions = get_style_instructions(style_key, MASTER_FILE)
    label = get_style_label(style_key, MASTER_FILE)
    return f"**{label}:** {instructions}"

# Build Gradio UI
with gr.Blocks(title="Master Prompt Builder", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🎨 Master Prompt Builder")
    gr.Markdown("Build dynamic prompts using the **Master Prompt Engine** with customizable Style, Format, and Language.")
    
    with gr.Row():
        with gr.Column(scale=1):
            topic_input = gr.Textbox(
                label="📝 Sujet / Topic", 
                value="La gestion du temps",
                placeholder="Enter your topic..."
            )
            model_input = gr.Dropdown(
                choices=models, 
                label="🤖 Model", 
                value=models[0]
            )
            
            gr.Markdown("### ⚙️ Configuration")
            with gr.Group():
                # Show "key - Label" format in dropdown
                style_input = gr.Dropdown(
                    choices=[c[0] for c in style_choices],  # Show labels
                    label="🎨 Style", 
                    value=style_choices[0][0] if style_choices else None
                )
                style_desc = gr.Markdown(
                    f"**{get_style_label(styles_list[0], MASTER_FILE)}:** {get_style_instructions(styles_list[0], MASTER_FILE)}" 
                    if styles_list else ""
                )
                
                format_input = gr.Dropdown(
                    choices=format_options, 
                    label="📐 Format", 
                    value=format_options[0] if format_options else "A4 portrait"
                )
                lang_input = gr.Dropdown(
                    choices=languages, 
                    label="🌍 Langue", 
                    value="français"
                )
            
            submit_btn = gr.Button("🚀 Generate with Master Prompt", variant="primary", size="lg")
            
        with gr.Column(scale=1):
            output_img = gr.Image(label="Generated Result", type="filepath", height=400)
            cost_output = gr.Markdown("*Generation info will appear here.*")

    # Update style description on change
    style_input.change(fn=update_style_info, inputs=[style_input], outputs=[style_desc])
    
    # Wrapper to extract style key from label
    def generate_wrapper(model, topic, style_label, format_val, lang):
        style_key = style_label.split(" - ")[0] if " - " in style_label else style_label
        return generate_master(model, topic, style_key, format_val, lang)
    
    submit_btn.click(
        fn=generate_wrapper, 
        inputs=[model_input, topic_input, style_input, format_input, lang_input], 
        outputs=[output_img, cost_output]
    )

if __name__ == "__main__":
    demo.launch(server_port=7861)
