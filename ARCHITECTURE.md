# 🏗️ System Architecture & Logic

This document explains the internal mechanics of the AI Tutorial Generator.

## 📡 The Big Picture
The system is a **Decoupled Hybrid Architecture** consisting of two main parts:
1. **Moodle (PHP/JS)**: Manages users, files, and the learning experience.
2. **FastAPI (Python)**: Handles CPU-intensive AI generation tasks.

## 🔄 Life of a Generation Job

### 1. Trigger (Moodle)
When a student clicks "Generate", Moodle:
- Stores the PDF in the `mod_aitutorial` file area.
- Creates a row in `mdl_aitutorial_jobs` with status `pending`.
- Calls `aitutorial_trigger_generation()` which sends an asynchronous POST request to the Python Backend.

### 2. Processing (FastAPI)
The backend receives the request and immediately returns a `200 OK` (Accepted) so Moodle doesn't hang. It then starts a **Background Task**:
- **Video Path**: 
  - `pdf2image` converts pages to PNGs.
  - `edge-tts` generates high-quality audio files from extracted text.
  - `ffmpeg` concatenates images and audio into synchronized MP4 segments.
- **Poster Path**:
  - `Gemini 3` processes the full text to create a structured JSON summary.
  - A Python template engine converts the JSON into a `baposter` LaTeX file.
  - `pdflatex` compiles the final high-resolution PDF.

### 3. Synchronization
While the backend works, the student's browser uses **AMD (Asynchronous Module Definition)** JavaScript to poll Moodle's `api/status.php`. Moodle, in turn, asks the Backend for progress and updates the database.

## 🛠️ Technology Stack
- **LMS**: Moodle 4.0+ (PHP, MariaDB, jQuery/AMD).
- **Web API**: FastAPI (Python 3.10+).
- **AI Models**: Google Gemini (Content) & Microsoft Edge TTS (Voice).
- **Media Engines**: FFmpeg (Video) & pdfLaTeX (Poster).

## 🚀 Why it was made this way
- **Offloading**: AI generation is heavy. Running it on a separate server (like Azure) keeps the Moodle site fast and responsive.
- **Portability**: By separating the "Engine" (Python) from the "Interface" (Moodle), we can update the AI models without breaking the LMS plugin.
