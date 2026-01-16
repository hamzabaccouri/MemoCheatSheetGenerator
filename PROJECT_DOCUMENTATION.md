# Project Documentation — Memo & Cheat Sheet Generator

## 1. Objective

Build a **systematic demo** to test and compare two cutting-edge image generation models for creating educational content (memos and cheat sheets):

| Model | Provider | Model ID |
|-------|----------|----------|
| **Nano Banana Pro** | Google (Gemini 3 Pro Image) | `gemini-3-pro-image-preview` |
| **GPT Image 1.5** | OpenAI | `gpt-image-1.5` |

### Goals
1. **Systematic Testing**: Generate images for a matrix of **3 topics × multiple prompts × 2 models**.
2. **Interactive App 1** (`app_battery.py`): Allow users to select a prompt from the existing "Prompt Battery" (`promptsbattery.md`) and generate images.
3. **Interactive App 2** (`app_master.py`): Allow users to dynamically construct prompts using the "Master Prompt" template (`masterprompt.md`) with selectable Style, Format, and Language.
4. **Pricing Display**: Show estimated cost per generation in the UI.

---

## 2. Research & Information Gathering

### Sources Consulted
- **OpenAI Official Docs**:
  - [Cookbook Prompting Guide](https://cookbook.openai.com/examples/multimodal/image-gen-1.5-prompting_guide)
  - Platform docs for `gpt-image-1.5`.
- **Google Official Docs**:
  - [Image Generation with Gemini](https://ai.google.dev/gemini-api/docs/image-generation)
  - [Gemini 3 Developer Guide](https://ai.google.dev/gemini-api/docs/gemini-3)

### Key Findings

| Aspect | Nano Banana Pro | GPT Image 1.5 |
|--------|-----------------|---------------|
| **Model ID** | `gemini-3-pro-image-preview` | `gpt-image-1.5` |
| **Python Library** | `google-genai` | `openai>=2.13.0` |
| **Resolution** | Up to 4K | Up to 1792x1024 |
| **Pricing (Est.)** | ~$0.14 (2K) / ~$0.24 (4K) | ~$0.04 (Low) / ~$0.13 (High) |
| **Text Rendering** | Excellent (advanced reasoning) | Excellent (improved in 1.5) |
| **Key Feature** | Google Search grounding, 14 ref images | Fast, precise editing |

---

## 3. Architecture & Design Choices

### 3.1 File Structure
```
MemoCheatSheet/
├── .venv/                      # Virtual environment (uv)
├── promptsbattery.md           # 33 pre-defined prompts (M01-M08, C01-C06, D01-D04)
├── masterprompt.md             # Dynamic template with Style/Format/Langue variables
├── requirements.txt            # Dependencies
├── prompts_parser.py           # Regex-based parser for .md files
├── image_gen_utils.py          # API wrappers for both models
├── test_generation.py          # Batch systematic testing script
├── app_battery.py              # Gradio App 1 (Prompt Battery)
├── app_master.py               # Gradio App 2 (Master Prompt)
├── generated_images/           # Output from systematic test
├── gradio_generated_battery/   # Output from App 1
└── gradio_generated_master/    # Output from App 2
```

### 3.2 Why These Choices

#### **Parsing Strategy (`prompts_parser.py`)**
- The prompt files are structured Markdown with code blocks.
- Used **regex** to extract:
  - Individual prompts from `promptsbattery.md` (pattern: `### ID — Title ... \`\`\`Prompt\`\`\``).
  - Styles list from `masterprompt.md` (pattern: `- \`style-name\` —`).
  - The Master Template code block.
- This allows dynamic loading without hardcoding prompts.

#### **API Wrapper (`image_gen_utils.py`)**
- Created a unified interface returning `{image_b64, cost, duration, model}`.
- **OpenAI**: Uses `client.images.generate()` with `response_format="b64_json"`.
- **Google**: Uses `client.models.generate_content()` with `image_config` for aspect ratio and resolution.
- Cost estimation is based on publicly available pricing tiers.

#### **Systematic Testing (`test_generation.py`)**
- Loops through all combinations: Topics × Prompts × Models.
- Saves images with informative filenames: `[Model]_[TopicSlug]_[PromptID].png`.
- Includes a 1-second sleep between calls for rate limiting politeness.

#### **Gradio Apps**
- **App 1 (Battery)**: Dropdown of prompt IDs from the battery. User enters topic and selects format.
- **App 2 (Master)**: Dropdowns for Style, Format, Language populated from `masterprompt.md`. The template is dynamically filled.
- Both display the generated image and estimated cost.

### 3.3 Virtual Environment
- Used **`uv`** per user request for fast, modern dependency management.
- Command: `uv venv` then `uv pip install -r requirements.txt`.

---

## 4. Topics for Testing

| # | Topic (French) |
|---|----------------|
| 1 | Les raccourcis Excel indispensables |
| 2 | Accueil téléphonique : bonnes pratiques en 5 étapes |
| 3 | Les 4 styles de management |

These were specified by the user for the systematic test.

---

## 5. How to Run

### Activate Environment
```powershell
cd c:\Users\h.elbaccouri\Desktop\MemoCheatSheet
.venv\Scripts\activate
```

### Run Systematic Test
```powershell
python test_generation.py
```
> **Note**: Requires valid `OPENAI_API_KEY` and `GEMINI_API_KEY` in `.env`.

### Run Gradio App 1 (Battery)
```powershell
python app_battery.py
```

### Run Gradio App 2 (Master)
```powershell
python app_master.py
```

---

## 6. Summary of Deliverables

| Deliverable | Description |
|-------------|-------------|
| `prompts_parser.py` | Parses both `.md` files to extract prompts and styles. |
| `image_gen_utils.py` | Unified API calls for OpenAI and Google with pricing. |
| `test_generation.py` | Batch script for systematic model comparison. |
| `app_battery.py` | Gradio UI for testing specific prompts from the battery. |
| `app_master.py` | Gradio UI for dynamic Master Prompt construction. |
| `requirements.txt` | Dependency list for `uv` installation. |
| `PROJECT_DOCUMENTATION.md` | This file. |

---

*Document created: 2026-01-05*
