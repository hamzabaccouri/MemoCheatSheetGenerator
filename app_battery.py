import gradio as gr
import os
import base64
from prompts_parser import load_prompt_battery, get_prompt_choices
from image_gen_utils import generate_image_openai, generate_image_gemini

# Loading Data from JSON
PROMPTS_FILE = "promptsbattery.json"
prompts_data = load_prompt_battery(PROMPTS_FILE)
prompt_choices = get_prompt_choices(PROMPTS_FILE)

OUTPUT_DIR = "gradio_generated_battery"
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

models = ["Nano Banana Pro (gemini-3-pro-image-preview)", "GPT Image 1.5 (gpt-image-1.5)"]

def generate_fn(model_choice, topic, prompt_id, format_val):
    """Generate image using selected prompt from battery."""
    selected_prompt_info = prompts_data[prompt_id]
    template = selected_prompt_info['template']
    
    # Substitution
    final_prompt = template.replace("[SUJET]", topic)
    final_prompt = final_prompt.replace("[FORMAT]", format_val)
    final_prompt = final_prompt.replace("[NIVEAU]", "Intermédiaire")
    final_prompt = final_prompt.replace("[POINTS_CLES]", "")
    
    print(f"Generating for '{topic}' with {prompt_id} ({selected_prompt_info['name']}) on {model_choice}...")
    
    result = None
    if "GPT" in model_choice:
        result = generate_image_openai(final_prompt)
    else:
        result = generate_image_gemini(final_prompt)
        
    if not result:
        return None, "❌ Error generating image. Check logs and API keys."
    
    # Save with descriptive filename
    model_short = "GPT" if "GPT" in model_choice else "Gemini"
    filename = f"{model_short}_{prompt_id}_{topic[:20].replace(' ', '_')}.png"
    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(base64.b64decode(result['image_b64']))
        
    cost_info = f"✅ **Success!**\n\n**Estimated Cost:** ${result['cost']:.3f}\n\n**Duration:** {result['duration']:.2f}s\n\n**Model:** {result['model']}\n\n**Saved:** `{filename}`"
    
    return filepath, cost_info

# Build Gradio UI
with gr.Blocks(title="Prompt Battery Tester", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 📚 Prompt Battery Tester")
    gr.Markdown("Test prompts from the **Prompt Battery** (JSON) with Nano Banana Pro or GPT Image 1.5")
    
    with gr.Row():
        with gr.Column(scale=1):
            topic_input = gr.Textbox(
                label="📝 Sujet / Topic", 
                value="Les raccourcis Excel indispensables",
                placeholder="Enter your topic here..."
            )
            model_input = gr.Dropdown(
                choices=models, 
                label="🤖 Model", 
                value=models[0]
            )
            # Show full name in dropdown: "M01 - Notes Manuscrites"
            prompt_input = gr.Dropdown(
                choices=[p[0] for p in prompt_choices],  # Show labels
                label="📋 Prompt (ID - Name)", 
                value=prompt_choices[0][0] if prompt_choices else None
            )
            format_input = gr.Dropdown(
                choices=["A4 portrait", "A4 paysage", "carré"], 
                label="📐 Format", 
                value="A4 portrait"
            )
            submit_btn = gr.Button("🚀 Generate Image", variant="primary", size="lg")
            
        with gr.Column(scale=1):
            output_img = gr.Image(label="Generated Image", type="filepath", height=400)
            cost_output = gr.Markdown("*Cost info will appear here after generation.*")

    # Map label back to ID for the function
    def generate_wrapper(model, topic, prompt_label, format_val):
        # Find the ID from the label
        prompt_id = None
        for label, pid in prompt_choices:
            if label == prompt_label:
                prompt_id = pid
                break
        if not prompt_id:
            return None, "❌ Invalid prompt selection"
        return generate_fn(model, topic, prompt_id, format_val)
    
    submit_btn.click(
        fn=generate_wrapper, 
        inputs=[model_input, topic_input, prompt_input, format_input], 
        outputs=[output_img, cost_output]
    )

if __name__ == "__main__":
    demo.launch(server_port=7860)
