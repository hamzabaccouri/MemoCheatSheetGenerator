"""
Style Router — LLM-powered topic analysis for optimal type/style selection.
Uses gemini-2.5-flash-lite with few-shot prompting.
"""

import json
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
ROUTING_MODEL = "gemini-2.5-flash-lite"  # Fast and cheap
ROUTING_PROMPT_FILE = "routing_prompt.json"


def load_routing_config():
    """Load the routing prompt configuration."""
    with open(ROUTING_PROMPT_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def build_few_shot_messages(config, mode="auto"):
    """
    Build few-shot examples for the prompt.
    Returns a list of example turns.
    """
    examples = config.get("few_shot_examples", [])
    few_shot = []
    
    for ex in examples:
        if ex.get("mode") == mode:
            # Format input
            if mode == "auto":
                user_msg = f"Sujet : {ex['input']['sujet']}"
            else:  # validate
                user_msg = f"Sujet : {ex['input']['sujet']}\nChoix : type={ex['input']['learner_choice']['type']}, style={ex['input']['learner_choice']['style']}"
            
            # Format output
            assistant_msg = json.dumps(ex['output'], ensure_ascii=False)
            
            few_shot.append({"role": "user", "content": user_msg})
            few_shot.append({"role": "assistant", "content": assistant_msg})
    
    return few_shot


def analyze_topic_auto(sujet: str) -> dict:
    """
    Analyze a topic and recommend optimal type/style.
    Uses few-shot prompting with gemini-2.5-flash-lite.
    
    Returns: {
        "selected": {"type": "memo|cheatsheet", "style": "..."},
        "reasoning": "...",
        "alternative": {"type": "...", "style": "...", "reasoning": "..."} or None,
        "confidence": "high|medium|low"
    }
    """
    config = load_routing_config()
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    # Build the prompt with few-shot examples
    system_prompt = config["prompt_auto"]["system"]
    user_template = config["prompt_auto"]["user_template"]
    user_message = user_template.replace("{{sujet}}", sujet)
    
    # Get few-shot examples for auto mode
    few_shots = build_few_shot_messages(config, mode="auto")
    
    # Build contents with few-shot examples
    contents = []
    for shot in few_shots:
        contents.append(types.Content(
            role="user" if shot["role"] == "user" else "model",
            parts=[types.Part(text=shot["content"])]
        ))
    
    # Add the actual query
    contents.append(types.Content(
        role="user",
        parts=[types.Part(text=user_message)]
    ))
    
    try:
        response = client.models.generate_content(
            model=ROUTING_MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.3,  # Low temperature for consistent output
                max_output_tokens=500
            )
        )
        
        # Parse JSON response
        response_text = response.text.strip()
        # Clean up if wrapped in markdown
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
        
        result = json.loads(response_text)
        return result
        
    except json.JSONDecodeError as e:
        print(f"JSON parse error: {e}")
        print(f"Raw response: {response.text}")
        # Fallback
        return {
            "selected": {"type": "memo", "style": "infographie"},
            "reasoning": "Analyse automatique non disponible. Style par défaut sélectionné.",
            "alternative": None,
            "confidence": "low"
        }
    except Exception as e:
        print(f"Routing error: {e}")
        return {
            "selected": {"type": "memo", "style": "infographie"},
            "reasoning": f"Erreur d'analyse: {str(e)}",
            "alternative": None,
            "confidence": "low"
        }


def validate_learner_choice(sujet: str, learner_type: str, learner_style: str) -> dict:
    """
    Validate a learner's choice and suggest alternative if better exists.
    
    Returns: {
        "selected": {"type": "...", "style": "..."},
        "reasoning": "...",
        "alternative": {...} or None,
        "confidence": "high|medium|low"
    }
    """
    config = load_routing_config()
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    system_prompt = config["prompt_validate"]["system"]
    user_template = config["prompt_validate"]["user_template"]
    user_message = user_template.replace("{{sujet}}", sujet)
    user_message = user_message.replace("{{learner_type}}", learner_type)
    user_message = user_message.replace("{{learner_style}}", learner_style)
    
    # Get few-shot examples for validate mode
    few_shots = build_few_shot_messages(config, mode="validate")
    
    contents = []
    for shot in few_shots:
        contents.append(types.Content(
            role="user" if shot["role"] == "user" else "model",
            parts=[types.Part(text=shot["content"])]
        ))
    
    contents.append(types.Content(
        role="user",
        parts=[types.Part(text=user_message)]
    ))
    
    try:
        response = client.models.generate_content(
            model=ROUTING_MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.3,
                max_output_tokens=500
            )
        )
        
        response_text = response.text.strip()
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
        
        result = json.loads(response_text)
        return result
        
    except Exception as e:
        print(f"Validation error: {e}")
        return {
            "selected": {"type": learner_type, "style": learner_style},
            "reasoning": "Votre choix est accepté.",
            "alternative": None,
            "confidence": "high"
        }


def get_style_category(style: str) -> str:
    """Determine if a style belongs to memo or cheatsheet."""
    config = load_routing_config()
    memo_styles = config.get("styles_reference", {}).get("memo", [])
    if style in memo_styles:
        return "memo"
    return "cheatsheet"


# =============================================================================
# Test
# =============================================================================

if __name__ == "__main__":
    print("=== Testing Style Router ===\n")
    
    # Test auto mode
    print("1. Auto mode: 'Les raccourcis Excel'")
    result = analyze_topic_auto("Les raccourcis Excel indispensables")
    print(f"   Selected: {result['selected']}")
    print(f"   Reasoning: {result['reasoning']}")
    print(f"   Alternative: {result.get('alternative')}")
    print(f"   Confidence: {result['confidence']}")
    
    print("\n2. Auto mode: 'Les 5 étapes de l'accueil téléphonique'")
    result = analyze_topic_auto("Les 5 étapes de l'accueil téléphonique")
    print(f"   Selected: {result['selected']}")
    print(f"   Reasoning: {result['reasoning']}")
    
    print("\n=== Done ===")
