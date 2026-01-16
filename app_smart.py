"""
Smart Routing App — AI-powered style recommendation for memos & cheat sheets.
Uses LLM to analyze topic and recommend optimal type/style.
"""

import gradio as gr
import os
import base64
from style_router import analyze_topic_auto, validate_learner_choice, get_style_category
from prompts_parser import (
    get_master_styles, 
    get_style_label, 
    get_style_info,
    build_master_prompt,
    get_format_options
)
from image_gen_utils import generate_image_openai, generate_image_gemini

# Configuration
MASTER_FILE = "masterprompt.json"
OUTPUT_DIR = "smart_generated"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Get available options
all_styles = get_master_styles(MASTER_FILE)
format_options = get_format_options(MASTER_FILE)
image_models = ["Nano Banana Pro (gemini-3-pro-image-preview)", "GPT Image 1.5 (gpt-image-1.5)"]

# Style categories for dropdowns
MEMO_STYLES = ["manuscrit", "mind-map", "infographie", "processus", "comparaison", "timeline", "sketchnotes", "post-its"]
CHEATSHEET_STYLES = ["grille", "quick-ref", "visuel", "tableau", "one-pager", "poster"]


def analyze_topic(topic, has_preference, pref_type, pref_style):
    """
    Analyze the topic and return recommendation.
    If learner has preference, validate it.
    """
    if not topic or len(topic.strip()) < 3:
        return (
            gr.update(visible=False),  # recommendation_box
            "",  # recommendation_html
            gr.update(visible=False),  # alternative_box
            "",  # alternative_html
            gr.update(value=None),  # final_type
            gr.update(value=None),  # final_style
            "❌ Veuillez entrer un sujet valide."
        )
    
    try:
        if has_preference and pref_type and pref_style:
            # Validate mode
            result = validate_learner_choice(topic, pref_type, pref_style)
        else:
            # Auto mode
            result = analyze_topic_auto(topic)
        
        selected = result.get("selected", {})
        reasoning = result.get("reasoning", "")
        alternative = result.get("alternative")
        confidence = result.get("confidence", "medium")
        
        # Build recommendation HTML
        type_label = "📚 Fiche Mémo" if selected.get("type") == "memo" else "📋 Cheat Sheet"
        style_name = selected.get("style", "")
        style_info = get_style_info(style_name, MASTER_FILE)
        style_label = style_info.get("label", style_name) if style_info else style_name
        
        confidence_badge = {
            "high": "🟢 Confiance élevée",
            "medium": "🟡 Confiance moyenne", 
            "low": "🔴 Confiance faible"
        }.get(confidence, "")
        
        recommendation_html = f"""
### ✨ Recommandation

**Type:** {type_label}  
**Style:** {style_label} (`{style_name}`)  
**Confiance:** {confidence_badge}

> {reasoning}
"""
        
        # Alternative HTML
        alt_html = ""
        if alternative:
            alt_type = alternative.get("type", "")
            alt_style = alternative.get("style", "")
            alt_reason = alternative.get("reasoning", "")
            alt_type_label = "📚 Fiche Mémo" if alt_type == "memo" else "📋 Cheat Sheet"
            alt_style_info = get_style_info(alt_style, MASTER_FILE)
            alt_style_label = alt_style_info.get("label", alt_style) if alt_style_info else alt_style
            
            alt_html = f"""
### 💡 Alternative suggérée

**Type:** {alt_type_label}  
**Style:** {alt_style_label} (`{alt_style}`)

> {alt_reason}
"""
        
        return (
            gr.update(visible=True),  # recommendation_box
            recommendation_html,
            gr.update(visible=bool(alternative)),  # alternative_box
            alt_html,
            gr.update(value=selected.get("type")),  # final_type
            gr.update(value=selected.get("style")),  # final_style
            ""  # error message
        )
        
    except Exception as e:
        return (
            gr.update(visible=False),
            "",
            gr.update(visible=False),
            "",
            gr.update(value=None),
            gr.update(value=None),
            f"❌ Erreur d'analyse: {str(e)}"
        )


def update_style_options(type_choice):
    """Update style dropdown based on type selection."""
    if type_choice == "memo":
        return gr.update(choices=MEMO_STYLES, value=MEMO_STYLES[0])
    else:
        return gr.update(choices=CHEATSHEET_STYLES, value=CHEATSHEET_STYLES[0])


def generate_image(topic, final_type, final_style, format_val, langue, model_choice):
    """Generate the image with the selected/recommended style."""
    
    if not topic or not final_style:
        return None, "❌ Veuillez d'abord analyser un sujet."
    
    # Build the prompt
    final_prompt = build_master_prompt(
        sujet=topic,
        style=final_style,
        format_val=format_val,
        langue=langue,
        file_path=MASTER_FILE
    )
    
    style_label = get_style_label(final_style, MASTER_FILE)
    print(f"Generating: {topic} | {final_type} | {style_label} | {model_choice}")
    
    # Generate
    result = None
    if "GPT" in model_choice:
        result = generate_image_openai(final_prompt)
    else:
        result = generate_image_gemini(final_prompt)
    
    if not result:
        return None, "❌ Erreur de génération. Vérifiez les clés API."
    
    # Save
    model_short = "GPT" if "GPT" in model_choice else "Gemini"
    filename = f"SMART_{model_short}_{final_style}_{topic[:15].replace(' ', '_')}.png"
    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(base64.b64decode(result['image_b64']))
    
    info = f"""✅ **Génération réussie!**

**Sujet:** {topic}  
**Type:** {"Fiche Mémo" if final_type == "memo" else "Cheat Sheet"}  
**Style:** {style_label}  
**Coût estimé:** ${result['cost']:.3f}  
**Durée:** {result['duration']:.2f}s  
**Fichier:** `{filename}`
"""
    return filepath, info


def apply_alternative(alt_type, alt_style):
    """Apply the alternative suggestion."""
    return gr.update(value=alt_type), gr.update(value=alt_style)


# =============================================================================
# Gradio UI
# =============================================================================

with gr.Blocks(title="Smart Style Router", theme=gr.themes.Soft()) as demo:
    
    gr.Markdown("""
# 🧠 Smart Style Router

**Entrez un sujet** et laissez l'IA vous recommander le format optimal (Memo ou Cheat Sheet) et le style visuel le plus adapté.
""")
    
    with gr.Row():
        # Left Column - Input & Analysis
        with gr.Column(scale=1):
            gr.Markdown("### 📝 Votre Sujet")
            topic_input = gr.Textbox(
                label="Sujet",
                placeholder="Ex: Les raccourcis Excel indispensables",
                lines=2
            )
            
            gr.Markdown("### 🎯 Préférence (optionnel)")
            with gr.Group():
                has_preference = gr.Checkbox(
                    label="J'ai une préférence de style",
                    value=False
                )
                with gr.Row():
                    pref_type = gr.Dropdown(
                        choices=["memo", "cheatsheet"],
                        label="Type",
                        value="memo",
                        visible=False
                    )
                    pref_style = gr.Dropdown(
                        choices=MEMO_STYLES,
                        label="Style",
                        value="manuscrit",
                        visible=False
                    )
            
            analyze_btn = gr.Button("🔍 Analyser le sujet", variant="primary", size="lg")
            error_msg = gr.Markdown("")
            
            # Recommendation display
            recommendation_box = gr.Group(visible=False)
            with recommendation_box:
                recommendation_html = gr.Markdown("")
            
            alternative_box = gr.Group(visible=False)
            with alternative_box:
                alternative_html = gr.Markdown("")
                use_alt_btn = gr.Button("↩️ Utiliser cette alternative", size="sm")
        
        # Right Column - Generation
        with gr.Column(scale=1):
            gr.Markdown("### ⚙️ Configuration Finale")
            
            with gr.Row():
                final_type = gr.Dropdown(
                    choices=["memo", "cheatsheet"],
                    label="Type sélectionné",
                    interactive=True
                )
                final_style = gr.Dropdown(
                    choices=all_styles,
                    label="Style sélectionné",
                    interactive=True
                )
            
            with gr.Row():
                format_input = gr.Dropdown(
                    choices=format_options,
                    label="Format",
                    value="A4 portrait"
                )
                lang_input = gr.Dropdown(
                    choices=["français", "anglais", "espagnol"],
                    label="Langue",
                    value="français"
                )
            
            model_input = gr.Dropdown(
                choices=image_models,
                label="🤖 Modèle de génération",
                value=image_models[0]
            )
            
            generate_btn = gr.Button("🚀 Générer l'image", variant="primary", size="lg")
            
            gr.Markdown("### 🖼️ Résultat")
            output_image = gr.Image(label="Image générée", type="filepath", height=350)
            generation_info = gr.Markdown("")
    
    # Event handlers
    has_preference.change(
        fn=lambda x: (gr.update(visible=x), gr.update(visible=x)),
        inputs=[has_preference],
        outputs=[pref_type, pref_style]
    )
    
    pref_type.change(
        fn=update_style_options,
        inputs=[pref_type],
        outputs=[pref_style]
    )
    
    analyze_btn.click(
        fn=analyze_topic,
        inputs=[topic_input, has_preference, pref_type, pref_style],
        outputs=[recommendation_box, recommendation_html, alternative_box, alternative_html, final_type, final_style, error_msg]
    )
    
    generate_btn.click(
        fn=generate_image,
        inputs=[topic_input, final_type, final_style, format_input, lang_input, model_input],
        outputs=[output_image, generation_info]
    )


if __name__ == "__main__":
    demo.launch(server_port=7862)
