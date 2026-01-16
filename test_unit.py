"""
Unit Tests for Memo & Cheat Sheet Generator (JSON-based)

Run with: .venv\\Scripts\\python -m pytest test_unit.py -v
"""

import pytest
import os
import base64
from unittest.mock import Mock, patch

# Import modules to test
from prompts_parser import (
    load_prompt_battery,
    get_prompt_choices,
    load_master_prompt,
    get_master_styles,
    get_style_info,
    get_style_label,
    get_style_instructions,
    get_master_template,
    get_format_options,
    build_master_prompt,
    get_style_choices
)


# =============================================================================
# TESTS FOR prompts_parser.py - Prompt Battery
# =============================================================================

class TestPromptBatteryParser:
    """Tests for the prompt battery JSON parser."""
    
    def test_load_prompt_battery_returns_dict(self):
        """Test that load_prompt_battery returns a dictionary."""
        result = load_prompt_battery("promptsbattery.json")
        assert isinstance(result, dict), "Should return a dictionary"
    
    def test_load_prompt_battery_has_all_prompts(self):
        """Test that ALL prompts are loaded (not just some like with regex)."""
        result = load_prompt_battery("promptsbattery.json")
        # We should have M01-M08, C01-C06, D01-D04 = 18 prompts
        assert len(result) >= 18, f"Should have at least 18 prompts, got {len(result)}"
        print(f"Found {len(result)} prompts: {list(result.keys())}")
    
    def test_load_prompt_battery_structure(self):
        """Test that each prompt has the expected structure."""
        result = load_prompt_battery("promptsbattery.json")
        for pid, data in result.items():
            assert "id" in data, f"Prompt {pid} missing 'id'"
            assert "name" in data, f"Prompt {pid} missing 'name'"
            assert "category" in data, f"Prompt {pid} missing 'category'"
            assert "template" in data, f"Prompt {pid} missing 'template'"
            assert len(data["template"]) > 50, f"Prompt {pid} has suspiciously short template"
    
    def test_get_prompt_choices_returns_list(self):
        """Test that get_prompt_choices returns a list of tuples."""
        result = get_prompt_choices("promptsbattery.json")
        assert isinstance(result, list), "Should return a list"
        assert len(result) > 0, "Should have choices"
        assert isinstance(result[0], tuple), "Each choice should be a tuple"
    
    def test_get_prompt_choices_format(self):
        """Test that choices have the format 'ID - Name'."""
        result = get_prompt_choices("promptsbattery.json")
        for label, pid in result:
            assert " - " in label, f"Label should contain ' - ': {label}"
            assert pid in label, f"Label should contain the ID: {label}"


# =============================================================================
# TESTS FOR prompts_parser.py - Master Prompt (NEW JSON FORMAT)
# =============================================================================

class TestMasterPromptParser:
    """Tests for the master prompt JSON parser with new format."""
    
    def test_load_master_prompt_returns_dict(self):
        """Test that load_master_prompt returns a dictionary."""
        result = load_master_prompt("masterprompt.json")
        assert isinstance(result, dict), "Should return a dictionary"
    
    def test_load_master_prompt_has_required_keys(self):
        """Test that master prompt has required top-level keys (NEW FORMAT)."""
        result = load_master_prompt("masterprompt.json")
        # New format uses: meta, variables, styles, prompt_template
        required_keys = ["meta", "styles", "prompt_template"]
        for key in required_keys:
            assert key in result, f"Missing required key: {key}"
    
    def test_get_master_styles_returns_list(self):
        """Test that get_master_styles returns a list."""
        result = get_master_styles("masterprompt.json")
        assert isinstance(result, list), "Should return a list"
        assert len(result) == 14, f"Should find 14 styles, got {len(result)}"
    
    def test_get_master_styles_has_expected_styles(self):
        """Test that expected style names are present."""
        result = get_master_styles("masterprompt.json")
        expected_styles = ["manuscrit", "mind-map", "infographie", "grille", "poster"]
        for style in expected_styles:
            assert style in result, f"Expected style '{style}' not found"
        print(f"Found {len(result)} styles: {result}")
    
    def test_get_style_info_returns_dict(self):
        """Test that get_style_info returns style details."""
        result = get_style_info("manuscrit", "masterprompt.json")
        assert isinstance(result, dict), "Should return a dict"
        assert "category" in result, "Should have category"
        assert "label" in result, "Should have label"
        assert "instructions" in result, "Should have instructions"
    
    def test_get_style_label_returns_string(self):
        """Test that get_style_label returns the human-readable label."""
        result = get_style_label("manuscrit", "masterprompt.json")
        assert result == "Notes manuscrites", f"Expected 'Notes manuscrites', got '{result}'"
    
    def test_get_style_instructions_returns_string(self):
        """Test that get_style_instructions returns a non-empty string."""
        result = get_style_instructions("manuscrit", "masterprompt.json")
        assert isinstance(result, str), "Should return a string"
        assert len(result) > 20, "Instructions should be substantial"
        assert "papier ligné" in result, "Should contain expected instruction text"
    
    def test_get_master_template_returns_string(self):
        """Test that get_master_template returns the template structure (NEW FORMAT)."""
        result = get_master_template("masterprompt.json")
        assert isinstance(result, str), "Should return a string"
        # New format uses {{variable}} syntax
        assert "{{sujet}}" in result, "Template should contain {{sujet}}"
        assert "{{style_label}}" in result, "Template should contain {{style_label}}"
    
    def test_get_format_options_returns_list(self):
        """Test that get_format_options returns available formats."""
        result = get_format_options("masterprompt.json")
        assert isinstance(result, list), "Should return a list"
        assert "A4 portrait" in result, "Should include A4 portrait"
        assert len(result) == 3, "Should have 3 format options"
    
    def test_get_style_choices_for_gradio(self):
        """Test that get_style_choices returns proper format for Gradio."""
        result = get_style_choices("masterprompt.json")
        assert isinstance(result, list), "Should return a list"
        assert len(result) == 14, "Should have 14 style choices"
        # Each choice should be (label, key) tuple
        label, key = result[0]
        assert " - " in label, "Label should contain ' - '"
        assert key in label, "Label should start with key"


class TestPromptBuilding:
    """Tests for building complete prompts."""
    
    def test_build_master_prompt_substitutes_all_variables(self):
        """Test that all variables are substituted (NEW FORMAT)."""
        result = build_master_prompt(
            sujet="Test Topic",
            style="grille",
            format_val="A4 portrait",
            langue="français"
        )
        
        # New format uses {{variable}} syntax
        assert "{{sujet}}" not in result, "sujet should be replaced"
        assert "{{style_label}}" not in result, "style_label should be replaced"
        assert "{{format}}" not in result, "format should be replaced"
        assert "{{langue}}" not in result, "langue should be replaced"
        assert "{{style_instructions}}" not in result, "style_instructions should be replaced"
        assert "Test Topic" in result, "Subject should appear in prompt"
    
    def test_build_master_prompt_includes_style_label(self):
        """Test that the style label (not key) appears in prompt."""
        result = build_master_prompt(
            sujet="Excel",
            style="grille",
            format_val="A4 portrait",
            langue="français"
        )
        
        # Should include the label "Cheat sheet grille" not just "grille"
        assert "Cheat sheet grille" in result, "Should include style label"
    
    def test_build_master_prompt_includes_instructions(self):
        """Test that style instructions are included."""
        result = build_master_prompt(
            sujet="Excel",
            style="grille",
            format_val="A4 portrait",
            langue="français"
        )
        
        # Grille instructions mention "sections thématiques"
        assert "sections thématiques" in result, "Should include style instructions"


# =============================================================================
# TESTS FOR image_gen_utils.py (with mocked API calls)
# =============================================================================

class TestImageGenUtils:
    """Tests for the image_gen_utils module with mocked API calls."""
    
    @patch('image_gen_utils.OpenAI')
    def test_generate_image_openai_success(self, mock_openai_class):
        """Test OpenAI image generation with mocked response."""
        from image_gen_utils import generate_image_openai
        
        mock_client = Mock()
        mock_openai_class.return_value = mock_client
        
        sample_b64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
        
        mock_response = Mock()
        mock_response.data = [Mock(b64_json=sample_b64)]
        mock_client.images.generate.return_value = mock_response
        
        result = generate_image_openai("Test prompt")
        
        assert result is not None
        assert "image_b64" in result
        assert "cost" in result
        assert "duration" in result
        assert "model" in result
        assert result["model"] == "gpt-image-1.5"
    
    @patch('image_gen_utils.genai')
    def test_generate_image_gemini_success(self, mock_genai):
        """Test Gemini image generation with mocked response."""
        from image_gen_utils import generate_image_gemini
        
        mock_client = Mock()
        mock_genai.Client.return_value = mock_client
        
        sample_bytes = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")
        
        # Create proper mock structure
        mock_inline_data = Mock()
        mock_inline_data.data = sample_bytes
        
        mock_part = Mock()
        mock_part.inline_data = mock_inline_data
        
        mock_response = Mock()
        mock_response.parts = [mock_part]
        mock_response.candidates = []  # Empty to skip candidate check
        mock_client.models.generate_content.return_value = mock_response
        
        result = generate_image_gemini("Test prompt")
        
        assert result is not None
        assert "image_b64" in result
        assert result["model"] == "gemini-3-pro-image-preview"


# =============================================================================
# TESTS FOR File Operations
# =============================================================================

class TestFileOperations:
    """Tests for file and directory operations."""
    
    def test_output_directories_can_be_created(self):
        """Test that output directories can be created."""
        dirs = ["generated_images", "gradio_generated_battery", "gradio_generated_master"]
        for d in dirs:
            os.makedirs(d, exist_ok=True)
            assert os.path.isdir(d)
    
    def test_save_base64_image(self):
        """Test saving a base64 encoded image."""
        sample_b64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
        
        test_dir = "test_output"
        os.makedirs(test_dir, exist_ok=True)
        filepath = os.path.join(test_dir, "test_image.png")
        
        with open(filepath, "wb") as f:
            f.write(base64.b64decode(sample_b64))
        
        assert os.path.exists(filepath)
        assert os.path.getsize(filepath) > 0
        
        os.remove(filepath)
        os.rmdir(test_dir)


# =============================================================================
# TESTS FOR style_router.py (Smart Routing)
# =============================================================================

class TestRoutingConfig:
    """Tests for routing_prompt.json configuration."""
    
    def test_routing_config_loads(self):
        """Test that routing config loads correctly."""
        from style_router import load_routing_config
        config = load_routing_config()
        assert isinstance(config, dict)
        assert "meta" in config
        assert "few_shot_examples" in config
    
    def test_routing_config_has_required_keys(self):
        """Test that routing config has all required keys."""
        from style_router import load_routing_config
        config = load_routing_config()
        required = ["meta", "modes", "styles_reference", "prompt_auto", "prompt_validate", "few_shot_examples"]
        for key in required:
            assert key in config, f"Missing required key: {key}"
    
    def test_routing_config_has_few_shot_examples(self):
        """Test that few-shot examples are present."""
        from style_router import load_routing_config
        config = load_routing_config()
        examples = config.get("few_shot_examples", [])
        assert len(examples) >= 10, f"Should have at least 10 few-shot examples, got {len(examples)}"
    
    def test_few_shot_examples_structure(self):
        """Test that few-shot examples have correct structure."""
        from style_router import load_routing_config
        config = load_routing_config()
        for ex in config.get("few_shot_examples", []):
            assert "mode" in ex, "Example missing 'mode'"
            assert "input" in ex, "Example missing 'input'"
            assert "output" in ex, "Example missing 'output'"
            assert "sujet" in ex["input"], "Example input missing 'sujet'"
            assert "selected" in ex["output"], "Example output missing 'selected'"
            assert "reasoning" in ex["output"], "Example output missing 'reasoning'"


class TestStyleRouter:
    """Tests for style_router.py functions."""
    
    def test_build_few_shot_messages_auto(self):
        """Test building few-shot messages for auto mode."""
        from style_router import load_routing_config, build_few_shot_messages
        config = load_routing_config()
        messages = build_few_shot_messages(config, mode="auto")
        assert len(messages) > 0, "Should have few-shot messages"
        # Should be pairs of user/assistant
        assert len(messages) % 2 == 0, "Should have even number of messages (user/assistant pairs)"
    
    def test_build_few_shot_messages_validate(self):
        """Test building few-shot messages for validate mode."""
        from style_router import load_routing_config, build_few_shot_messages
        config = load_routing_config()
        messages = build_few_shot_messages(config, mode="validate")
        assert len(messages) >= 2, "Should have at least one validate example"
    
    def test_get_style_category(self):
        """Test style category detection."""
        from style_router import get_style_category
        assert get_style_category("manuscrit") == "memo"
        assert get_style_category("mind-map") == "memo"
        assert get_style_category("grille") == "cheatsheet"
        assert get_style_category("tableau") == "cheatsheet"
    
    @patch('style_router.genai')
    def test_analyze_topic_auto_success(self, mock_genai):
        """Test auto analysis with mocked LLM response."""
        from style_router import analyze_topic_auto
        
        mock_client = Mock()
        mock_genai.Client.return_value = mock_client
        
        # Mock LLM response
        mock_response = Mock()
        mock_response.text = '{"selected": {"type": "memo", "style": "processus"}, "reasoning": "Test", "alternative": null, "confidence": "high"}'
        mock_client.models.generate_content.return_value = mock_response
        
        result = analyze_topic_auto("Les 5 étapes")
        
        assert result is not None
        assert "selected" in result
        assert "reasoning" in result
        assert result["selected"]["type"] in ["memo", "cheatsheet"]
    
    @patch('style_router.genai')
    def test_validate_learner_choice_success(self, mock_genai):
        """Test validation with mocked LLM response."""
        from style_router import validate_learner_choice
        
        mock_client = Mock()
        mock_genai.Client.return_value = mock_client
        
        mock_response = Mock()
        mock_response.text = '{"selected": {"type": "memo", "style": "manuscrit"}, "reasoning": "Accepté", "alternative": null, "confidence": "high"}'
        mock_client.models.generate_content.return_value = mock_response
        
        result = validate_learner_choice("Excel", "memo", "manuscrit")
        
        assert result is not None
        assert result["selected"]["type"] == "memo"
        assert result["selected"]["style"] == "manuscrit"


# =============================================================================
# RUN TESTS
# =============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
