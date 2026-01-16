# MemoCheatSheet Generator 🎓

AI-powered educational content generator that creates visually stunning memos, cheatsheets, and learning materials using Gemini and OpenAI image generation.

## ✨ Features

- **Smart Routing** - Automatically analyzes topics and selects optimal visual styles (infographie, processus, timeline, etc.)
- **Multiple Output Types** - Generate memos, cheatsheets, comparisons, and more
- **Dual AI Support** - Works with both OpenAI DALL-E and Google Gemini image generation
- **Gallery Composite** - Combine multiple images into professional layouts
- **Video Generation** - Create animated slideshows from DOCX decomposition documents
- **Gradio Web Interface** - User-friendly web apps for all generation modes

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- OpenAI API key
- Google Gemini API key

### Installation

```bash
# Clone the repository
git clone https://github.com/hamzabaccouri/MemoCheatSheetGenerator.git
cd MemoCheatSheetGenerator

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

### Configuration

Create a `.env` file with your API keys:

```env
OPENAI_API_KEY=your_openai_key_here
GEMINI_API_KEY=your_gemini_key_here
```

### Running the Apps

```bash
# Smart Routing App (recommended)
python app_smart.py

# Gallery App
python app_gallery.py

# Master Prompt App
python app_master.py

# Battery Test App
python app_battery.py
```

## 📁 Project Structure

```
MemoCheatSheet/
├── app_smart.py          # Main app with smart style routing
├── app_gallery.py        # Gallery and composite image generation
├── app_master.py         # Master prompt-based generation
├── app_battery.py        # Prompt battery testing
├── image_gen_utils.py    # OpenAI & Gemini image generation utilities
├── prompts_parser.py     # Prompt parsing and variable substitution
├── style_router.py       # AI-powered style analysis and routing
├── routing_prompt.json   # Few-shot examples for style routing
├── masterprompt.json     # Master prompt templates
├── promptsbattery.json   # Prompt battery for testing
├── feature_tests/        # Feature-specific experiments
│   ├── new_feature/      # DOCX to video generator
│   ├── manager_video/    # Manager video generation
│   └── ...
└── test_unit.py          # Unit tests
```

## 🎨 Supported Visual Styles

| Style | Description |
|-------|-------------|
| `infographie` | Information graphics with icons and data |
| `processus` | Step-by-step process flows |
| `timeline` | Chronological timelines |
| `mindmap` | Mind maps with branching concepts |
| `comparison` | Side-by-side comparisons |
| `checklist` | Actionable checklists |
| `schema` | Technical diagrams |
| `flashcards` | Memory cards for learning |

## 🎬 Video Generation

Generate animated videos from DOCX documents with dynamic title placement:

```bash
cd feature_tests/new_feature
python parse_docx.py      # Extract images from DOCX
python generate_video.py  # Generate video with music
```

## 🧪 Testing

```bash
# Run unit tests
python -m pytest test_unit.py -v

# Run generation tests
python test_generation.py
```

## 📝 License

MIT License

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
