import os
import base64
import time
from prompts_parser import load_prompt_battery
from image_gen_utils import generate_image_openai, generate_image_gemini

# Configuration
OUTPUT_DIR = "generated_images"
PROMPTS_FILE = "promptsbattery.json"

# Topics (7 topics to cover all 14 styles)
TOPICS = [
    "Les raccourcis Excel indispensables",
    "Accueil téléphonique : bonnes pratiques en 5 étapes",
    "Les 4 styles de management",
    "Règles de sécurité au poste de travail",
    "Procédure de traitement d'une réclamation client",
    "Évolution du digital en entreprise (2010-2025)",  # For timeline
    "Télétravail vs présentiel : avantages et inconvénients"  # For comparaison
]

# Simplify topic names for filenames
TOPIC_SLUGS = {
    "Les raccourcis Excel indispensables": "excel",
    "Accueil téléphonique : bonnes pratiques en 5 étapes": "accueil_tel",
    "Les 4 styles de management": "management",
    "Règles de sécurité au poste de travail": "securite",
    "Procédure de traitement d'une réclamation client": "reclamation",
    "Évolution du digital en entreprise (2010-2025)": "digital_timeline",
    "Télétravail vs présentiel : avantages et inconvénients": "teletravail_vs"
}

MODELS = ["Nano Banana Pro", "GPT Image 1.5"]

def save_image(b64_data, filename):
    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(base64.b64decode(b64_data))
    return filepath

def main():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    print(f"Loading prompts from {PROMPTS_FILE}...")
    prompts_data = load_prompt_battery(PROMPTS_FILE)
    
    if not prompts_data:
        print("No prompts found! Check promptsbattery.json")
        return

    print(f"Found {len(prompts_data)} prompts:")
    for pid, info in prompts_data.items():
        print(f"  - {pid}: {info['name']}")
    
    print(f"\nStarting systematic generation...")
    print(f"Topics: {len(TOPICS)} | Prompts: {len(prompts_data)} | Models: {len(MODELS)}")
    print(f"Total generations: {len(TOPICS) * len(prompts_data) * len(MODELS)}")
    print("-" * 50)
    
    total_cost = 0.0
    success_count = 0
    fail_count = 0
    
    for topic in TOPICS:
        topic_slug = TOPIC_SLUGS[topic]
        print(f"\n=== Topic: {topic} ===")
        
        for pid, p_info in prompts_data.items():
            prompt_template = p_info['template']
            
            # Substitute variables
            final_prompt = prompt_template.replace("[SUJET]", topic)
            final_prompt = final_prompt.replace("[FORMAT]", "A4 portrait")
            final_prompt = final_prompt.replace("[NIVEAU]", "Intermédiaire")
            final_prompt = final_prompt.replace("[POINTS_CLES]", "")
            
            print(f"\n  > {pid} - {p_info['name']}...")
            
            for model_name in MODELS:
                model_short = "Gemini" if "Nano" in model_name else "GPT"
                filename = f"{model_short}_{topic_slug}_{pid}.png"

                result = None
                if model_name == "GPT Image 1.5":
                    result = generate_image_openai(final_prompt)
                elif model_name == "Nano Banana Pro":
                    result = generate_image_gemini(final_prompt)
                
                if result:
                    save_image(result['image_b64'], filename)
                    total_cost += result['cost']
                    success_count += 1
                    print(f"    ✅ {model_name}: ${result['cost']:.3f} -> {filename}")
                else:
                    fail_count += 1
                    print(f"    ❌ {model_name}: FAILED")
                
                time.sleep(1)  # Rate limiting

    print("\n" + "=" * 50)
    print(f"COMPLETE!")
    print(f"  Success: {success_count}")
    print(f"  Failed: {fail_count}")
    print(f"  Total Estimated Cost: ${total_cost:.3f}")
    print(f"  Output: {OUTPUT_DIR}/")

if __name__ == "__main__":
    main()
