# 🎓 AI Tutorial Generator for Moodle

[![Moodle Plugin](https://img.shields.io/badge/Moodle-4.0%2B-orange)](https://moodle.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-v0.100%2B-blue)](https://fastapi.tiangolo.com)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)

**AI Tutorial Generator** is a powerful Moodle activity module that transforms educational PDFs into engaging narrated video tutorials and professional research posters using Gemini AI and Edge TTS.

![UI Preview](https://raw.githubusercontent.com/your-username/your-repo/main/docs/preview.png) *(Placeholder for your screenshot)*

## ✨ Key Features

- 📹 **AI Video Narration**: Converts PDF pages into high-quality video slides with AI-generated voiceovers.
- 📊 **Research Poster Generation**: Summarizes complex documents into beautiful LaTeX-based posters.
- 🎨 **Modern Indigo/Cyan UI**: A premium, card-based interface with live progress tracking.
- ⚡ **Asynchronous Backend**: Powered by FastAPI for high-speed, parallel processing.
- 🔒 **Secure Integration**: Built-in Moodle capability checks and session security.

## 🛠️ Project Structure

- `/moodle`: The Moodle Activity Plugin (`mod_aitutorial`).
- `/backend`: The FastAPI Python service that powers the AI generation.
- `/main.py`: The core video generation engine.
- `/poster_generator.py`: The LaTeX poster generation engine.

---
📘 **New:** View the [System Architecture](ARCHITECTURE.md) and [Local Development Guide](LOCAL_DEVELOPMENT.md).

## 🚀 Getting Started

### 1. Deploy the AI Backend
The backend requires Python 3.10+, FFmpeg, and a LaTeX distribution (like TeXLive).

```bash
# Clone the repository
git clone https://github.com/your-username/ai-tutorial-moodle.git
cd ai-tutorial-moodle

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
echo "GEMINI_API_KEY=your_key_here" > .env

# Start the service
export PYTHONPATH=$PYTHONPATH:$(pwd)
python3 backend/backend_service.py
```

### 2. Install the Moodle Plugin
1. Download the `mod_aitutorial.zip` from the Releases page.
2. In Moodle, go to **Site Administration > Plugins > Install Plugins**.
3. Upload the ZIP and follow the installation prompts.
4. In the settings, provide your **Backend API URL** (e.g., `https://api.yourdomain.com`).

## 📖 How to Use
1. Add an **AI Tutorial** activity to any Moodle course.
2. Students upload a PDF (lecture notes, research papers, etc.).
3. Choose **Video**, **Poster**, or **Both**.
4. Watch the live progress bar as the AI works its magic!
5. Download or view the results directly in Moodle.

## 📄 License
This project is licensed under the GPL-3.0 License - see the [LICENSE](LICENSE) file for details.

---
**Built with ❤️ for Educators and Students.**
