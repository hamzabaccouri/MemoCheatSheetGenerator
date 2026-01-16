"""
JSON-based Parser for Prompt Battery and Master Prompt files.
Clean JSON parsing - no regex!
"""

import json


# =============================================================================
# PROMPT BATTERY FUNCTIONS
# =============================================================================

def load_prompt_battery(file_path="promptsbattery.json"):
    """
    Loads the prompt battery from JSON file.
    Returns a dictionary with all prompts organized by category.
    
    Structure: {
        'M01': {'id': 'M01', 'name': 'Notes Manuscrites', 'category': 'Fiches Mémo', 'template': '...'},
        ...
    }
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    prompts = {}
    for category in data.get("categories", []):
        category_name = category.get("category_name", "")
        for prompt in category.get("prompts", []):
            pid = prompt.get("id")
            prompts[pid] = {
                "id": pid,
                "name": prompt.get("name", ""),
                "category": category_name,
                "template": prompt.get("template", "")
            }
    
    return prompts


def get_prompt_choices(file_path="promptsbattery.json"):
    """
    Returns a list of tuples for Gradio dropdown: [(display_label, id), ...]
    Display format: "M01 - Notes Manuscrites"
    """
    prompts = load_prompt_battery(file_path)
    choices = []
    for pid, info in prompts.items():
        label = f"{pid} - {info['name']}"
        choices.append((label, pid))
    return choices


# =============================================================================
# MASTER PROMPT FUNCTIONS (Updated for new JSON structure)
# =============================================================================

def load_master_prompt(file_path="masterprompt.json"):
    """
    Loads the master prompt configuration from JSON.
    Returns the full data structure.
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data


def get_master_styles(file_path="masterprompt.json"):
    """
    Extracts all available style keys from the master prompt.
    Returns a list of style names (keys).
    """
    data = load_master_prompt(file_path)
    styles = data.get("styles", {})
    return list(styles.keys())


def get_style_info(style_name, file_path="masterprompt.json"):
    """
    Gets the full info for a specific style.
    Returns: {'category': '...', 'label': '...', 'instructions': '...'}
    """
    data = load_master_prompt(file_path)
    styles = data.get("styles", {})
    return styles.get(style_name, {})


def get_style_label(style_name, file_path="masterprompt.json"):
    """Gets the human-readable label for a style."""
    info = get_style_info(style_name, file_path)
    return info.get("label", style_name)


def get_style_instructions(style_name, file_path="masterprompt.json"):
    """Gets the instructions for a style."""
    info = get_style_info(style_name, file_path)
    return info.get("instructions", "")


def get_style_choices(file_path="masterprompt.json"):
    """
    Returns a list of tuples for Gradio dropdown: [(display_label, style_key), ...]
    Display format: "manuscrit - Notes manuscrites"
    """
    data = load_master_prompt(file_path)
    styles = data.get("styles", {})
    choices = []
    for key, info in styles.items():
        label = f"{key} - {info.get('label', key)}"
        choices.append((label, key))
    return choices


def get_format_options(file_path="masterprompt.json"):
    """Gets the available format options."""
    data = load_master_prompt(file_path)
    variables = data.get("variables", {})
    format_var = variables.get("format", {})
    return format_var.get("values", ["A4 portrait", "A4 paysage", "carré"])


def get_master_template(file_path="masterprompt.json"):
    """Gets the prompt template string."""
    data = load_master_prompt(file_path)
    return data.get("prompt_template", "")


def build_master_prompt(sujet, style, format_val, langue, file_path="masterprompt.json"):
    """
    Builds a complete prompt from the master template by substituting variables.
    Uses the new {{variable}} syntax.
    """
    template = get_master_template(file_path)
    style_label = get_style_label(style, file_path)
    style_instructions = get_style_instructions(style, file_path)
    
    # Substitute using {{variable}} syntax
    prompt = template.replace("{{sujet}}", sujet)
    prompt = prompt.replace("{{style_label}}", style_label)
    prompt = prompt.replace("{{format}}", format_val)
    prompt = prompt.replace("{{langue}}", langue)
    prompt = prompt.replace("{{style_instructions}}", style_instructions)
    
    return prompt


def get_test_subjects(file_path="masterprompt.json"):
    """Gets the test subjects from the master prompt file."""
    data = load_master_prompt(file_path)
    return data.get("test_subjects", [])


# =============================================================================
# Backward compatibility aliases
# =============================================================================

def parse_prompt_battery(file_path):
    """Backward compatible wrapper."""
    if file_path.endswith('.json'):
        return load_prompt_battery(file_path)
    return load_prompt_battery(file_path.replace('.md', '.json'))


def parse_master_styles(file_path):
    """Backward compatible wrapper."""
    if file_path.endswith('.json'):
        return get_master_styles(file_path)
    return get_master_styles(file_path.replace('.md', '.json'))


# For old code that used get_style_description
def get_style_description(style_name, file_path="masterprompt.json"):
    """Alias for get_style_instructions."""
    return get_style_instructions(style_name, file_path)


# =============================================================================
# Test the parser
# =============================================================================

if __name__ == "__main__":
    print("=== Testing JSON Parser ===\n")
    
    # Test prompt battery
    print("1. Loading Prompt Battery...")
    prompts = load_prompt_battery("promptsbattery.json")
    print(f"   Found {len(prompts)} prompts:")
    for pid, info in list(prompts.items())[:3]:
        print(f"   - {pid}: {info['name']} ({info['category']})")
    
    print("\n2. Getting Prompt Choices for Gradio...")
    choices = get_prompt_choices("promptsbattery.json")
    print(f"   Total: {len(choices)} choices")
    print(f"   First 3: {choices[:3]}")
    
    # Test master prompt
    print("\n3. Loading Master Prompt Styles...")
    styles = get_master_styles("masterprompt.json")
    print(f"   Found {len(styles)} styles: {styles}")
    
    print("\n4. Getting Style Choices for Gradio...")
    style_choices = get_style_choices("masterprompt.json")
    print(f"   First 3: {style_choices[:3]}")
    
    print("\n5. Getting Format Options...")
    formats = get_format_options("masterprompt.json")
    print(f"   Formats: {formats}")
    
    print("\n6. Building a test prompt...")
    test_prompt = build_master_prompt(
        sujet="Les raccourcis Excel",
        style="grille",
        format_val="A4 portrait",
        langue="français"
    )
    print(f"   Prompt length: {len(test_prompt)} chars")
    print(f"   Preview:\n{test_prompt[:300]}...")
    
    print("\n7. Test Subjects...")
    subjects = get_test_subjects("masterprompt.json")
    print(f"   Found {len(subjects)} test subjects")
    
    print("\n=== All Tests Passed ===")
