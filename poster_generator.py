"""
AI POSTER GENERATOR - CONTEXT VERSION
Same fucking JSON structure, just with context
"""
import json
import os
import re
import sys
import subprocess
import platform
import shutil
import traceback
from typing import Dict, Any, Optional, List
from dotenv import load_dotenv
from google import genai

print("="*80)
print("🤖 AI POSTER GENERATOR")
print("="*80)

# Load environment variables
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    print("✗ CRITICAL ERROR: GEMINI_API_KEY not found in .env file")
    sys.exit(1)

# Configure Gemini
client = genai.Client(api_key=GEMINI_API_KEY)
print("✓ Gemini client initialized")

# Image support
try:
    from image_scenes_v2 import get_wikimedia_images_parallel, IMAGE_DIR
    IMAGE_SUPPORT = True
    print("✓ Image downloader found")
except ImportError:
    IMAGE_SUPPORT = False
    print("✗ Warning: No image support")

# ============================================================================
# JSON FIXER - SAME AS BEFORE
# ============================================================================

def fix_json_shit(raw_text: str) -> str:
    """Fix broken JSON from AI"""
    # Remove markdown
    text = raw_text.replace('```json', '').replace('```', '')
    
    # Fix the \"title": bullshit
    text = re.sub(r'\\"(\w+)"\s*:', r'"\1":', text)
    
    # Fix Python bools
    text = re.sub(r'\bTrue\b', 'true', text)
    text = re.sub(r'\bFalse\b', 'false', text)
    
    # Extract JSON
    start = text.find('{')
    end = text.rfind('}')
    
    if start != -1 and end != -1:
        return text[start:end+1]
    
    return text

# ============================================================================
# THE FUCKING CONTEXT FUNCTION
# ============================================================================

def generate_poster_json_with_context(topic: str, context_string: str) -> Dict[str, Any]:
    """
    Generate poster JSON using topic and context.
    SAME JSON STRUCTURE, just better content.
    
    Args:
        topic: The main topic
        context_string: ANY fucking context string
        
    Returns:
        JSON data for the poster
    """
    print(f"\n📝 TOPIC: {topic}")
    if context_string:
        print(f"📄 CONTEXT: {context_string[:100]}..." if len(context_string) > 100 else f"📄 CONTEXT: {context_string}")
    
    # SAME FUCKING PROMPT STRUCTURE
    prompt = f"""Generate academic poster content in JSON format.

TOPIC: {topic}

ADDITIONAL CONTEXT (USE THIS TO MAKE IT BETTER):
{context_string}

CRITICAL: Return ONLY valid JSON. No markdown, no explanations, no extra text.
Use the context to make the content specific and relevant, but KEEP THE SAME JSON STRUCTURE.

EXACT JSON STRUCTURE REQUIRED:
{{
    "title": "Research Title Here",
    "author": "Author Name",
    "email": "email@example.com",
    "supervisor": "Supervisor Name",
    "institution": "Institution Name",
    "image_keywords": ["keyword1", "keyword2"],
    "sections": {{
        "introduction": {{
            "title": "Introduction",
            "content": "2-3 sentences about the topic"
        }},
        "methodology": {{
            "title": "Methodology",
            "heading": "Approach:",
            "items": ["Item 1", "Item 2", "Item 3", "Item 4"]
        }},
        "features": {{
            "title": "Key Features",
            "heading": "Features:",
            "items": ["Feature 1", "Feature 2", "Feature 3", "Feature 4"]
        }},
        "architecture": {{
            "title": "System Architecture",
            "subsections": [
                {{
                    "heading": "Architecture Overview:",
                    "content": "Brief description",
                    "items": ["Component 1", "Component 2", "Component 3", "Component 4"]
                }},
                {{
                    "heading": "Processing Steps:",
                    "numbered": true,
                    "items": ["Step 1", "Step 2", "Step 3", "Step 4", "Step 5"]
                }}
            ]
        }},
        "results": {{
            "title": "Results",
            "performance": {{
                "heading": "Performance:",
                "items": ["Metric 1", "Metric 2", "Metric 3"]
            }},
            "capabilities": {{
                "heading": "Capabilities:",
                "items": ["Capability 1", "Capability 2", "Capability 3", "Capability 4", "Capability 5"]
            }},
            "formula": {{
                "heading": "Formula Breakdown:",
                "equation": "E = mc^2",
                "variables": [
                    {{"symbol": "E", "description": "Energy"}},
                    {{"symbol": "m", "description": "Mass"}},
                    {{"symbol": "c", "description": "Speed of light"}}
                ],
                "explanation": "Formula explanation in one sentence"
            }}
        }},
        "conclusion": {{
            "title": "Conclusions",
            "content": "One sentence conclusion with future work"
        }},
        "summary": {{
            "title": "Summary Formula",
            "formula": "E = mc^2"
        }}
    }}
}}

IMPORTANT:
- Use double quotes ONLY
- Use true/false (lowercase) for booleans
- Use null (lowercase) for null values
- NO trailing commas
- NO comments
- Make content relevant to the topic AND context
- SAME STRUCTURE, JUST BETTER CONTENT
"""
    
    try:
        print("🤖 Calling AI...")
        response = client.models.generate_content(
            model='gemini-3-flash-preview',
            contents=prompt
        )
        
        if not response.text:
            print("✗ Empty response")
            return create_fallback(topic)
        
        # Fix the JSON
        fixed = fix_json_shit(response.text)
        
        try:
            data = json.loads(fixed)
            print("✓ JSON generated")
            return data
        except:
            print("✗ JSON parse failed, using fallback")
            return create_fallback(topic)
            
    except Exception as e:
        print(f"✗ API error: {e}")
        # RE-RAISE so the UI can catch it and show a proper message
        raise e

def create_fallback(topic: str) -> Dict[str, Any]:
    """Fallback when shit fails"""
    return {
        "title": f"Research on {topic}",
        "author": "Researcher",
        "email": "research@uni.edu",
        "supervisor": "Prof. Supervisor",
        "institution": "University",
        "image_keywords": [topic.split()[0]] if topic.split() else ["research"],
        "sections": {
            "introduction": {"title": "Introduction", "content": f"This research explores {topic}."},
            "methodology": {"title": "Methodology", "heading": "Methods:", "items": ["Method 1", "Method 2"]},
            "features": {"title": "Features", "heading": "Features:", "items": ["Feature 1", "Feature 2"]},
            "architecture": {
                "title": "Architecture",
                "subsections": [
                    {
                        "heading": "Architecture Overview:",
                        "content": "System architecture description",
                        "items": ["Component 1", "Component 2", "Component 3"]
                    },
                    {
                        "heading": "Processing Steps:",
                        "numbered": True,
                        "items": ["Step 1", "Step 2", "Step 3", "Step 4"]
                    }
                ]
            },
            "results": {
                "title": "Results",
                "performance": {"heading": "Performance:", "items": ["Result 1", "Result 2"]},
                "capabilities": {"heading": "Capabilities:", "items": ["Cap 1", "Cap 2"]},
                "formula": {
                    "heading": "Formula Breakdown:",
                    "equation": "A = B + C",
                    "variables": [
                        {"symbol": "A", "description": "Result"},
                        {"symbol": "B", "description": "Input"},
                        {"symbol": "C", "description": "Adjustment"}
                    ],
                    "explanation": "Basic formula for results"
                }
            },
            "conclusion": {"title": "Conclusion", "content": "Research completed successfully."},
            "summary": {"title": "Summary Formula", "formula": "X = Y"}
        }
    }

# ============================================================================
# REST OF THE CODE - SAME AS BEFORE
# ============================================================================

def download_images(keywords):
    """Download images"""
    if not IMAGE_SUPPORT or not keywords:
        print("\n⚠️  No images will be included")
        return []
    
    print(f"\n📥 Downloading images...")
    
    try:
        image_cache = get_wikimedia_images_parallel(keywords, max_workers=2)
        images = []
        
        for i, (keyword, path) in enumerate(image_cache.items(), 1):
            if path and os.path.exists(path):
                safe_name = f"img{i}.png"
                try:
                    shutil.copy2(path, safe_name)
                    size_kb = os.path.getsize(safe_name) / 1024
                    print(f"  ✓ {keyword} → {safe_name} ({size_kb:.0f}KB)")
                    images.append(safe_name)
                    if len(images) >= 2:
                        break
                except Exception as e:
                    print(f"  ✗ Failed: {e}")
            else:
                print(f"  ✗ No image for: {keyword}")
        
        print(f"✓ Downloaded {len(images)} images")
        return images
    except Exception as e:
        print(f"✗ Image error: {e}")
        return []

def create_poster_tex(data: Dict[str, Any], images: List[str]) -> str:
    """Generate LaTeX from JSON data"""
    
    title = data.get("title", "Research Poster")
    author = data.get("author", "Author")
    email = data.get("email", "email@example.com")
    supervisor = data.get("supervisor", "Supervisor")
    institution = data.get("institution", "Institution")
    sections = data.get("sections", {})
    
    tex = r"""\documentclass[a0paper,portrait]{baposter}

\usepackage{wrapfig}
\usepackage{lmodern}
\usepackage{graphicx}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}

\selectcolormodel{cmyk}

\newcommand{\compresslist}{%
\setlength{\itemsep}{0pt}%
\setlength{\parskip}{1pt}%
\setlength{\parsep}{0pt}%
}

\begin{document}

\definecolor{Mycolor1}{HTML}{00FFFF}
\definecolor{Mycolor2}{HTML}{008080}

\begin{poster}
{
grid=false,
headerborder=open,
colspacing=1em,
bgColorOne=white,
bgColorTwo=white,
borderColor=Mycolor1,
headerColorOne=Mycolor2,
headerColorTwo=Mycolor2,
headerFontColor=white,
boxColorOne=white,
textborder=rounded,
eyecatcher=false,
headerheight=0.11\textheight,
headershape=rounded,
headershade=plain,
headerfont=\Large\textsf,
linewidth=2pt
}
{}
{\textsf{""" + title + r"""}}
{\sf\vspace{0.2em}\\
""" + author + r"""
\vspace{0.2em}\\
\small{""" + institution + r"""
\vspace{0.2em}\\
""" + email + r"""}
\vspace{0.2em}\\
Supervisor: """ + supervisor + r"""
}
{}

"""
    
    # INTRODUCTION
    if "introduction" in sections:
        intro = sections["introduction"]
        tex += r"\headerbox{" + intro.get("title", "Introduction") + r"}{name=intro,column=0,row=0,span=3}{" + "\n"
        tex += intro.get("content", "Introduction content here.") + "\n"
        tex += r"\vspace{0.5cm}" + "\n"
        tex += "}\n\n"
    
    # METHODOLOGY
    if "methodology" in sections:
        method = sections["methodology"]
        tex += r"\headerbox{" + method.get("title", "Methodology") + r"}{name=methodology,column=0,below=intro,span=1}{" + "\n"
        if method.get("heading"):
            tex += r"\textbf{" + method["heading"] + r"}" + "\n"
        tex += r"\begin{itemize}" + "\n"
        tex += r"\compresslist" + "\n"
        for item in method.get("items", []):
            tex += f"\\item {item}\n"
        tex += r"\end{itemize}" + "\n"
        tex += r"\vspace{0.5cm}" + "\n"
        tex += "}\n\n"
    
    # FEATURES
    if "features" in sections:
        feat = sections["features"]
        tex += r"\headerbox{" + feat.get("title", "Key Features") + r"}{name=features,column=0,below=methodology,span=1}{" + "\n"
        if feat.get("heading"):
            tex += r"\textbf{" + feat["heading"] + r"}" + "\n"
        tex += r"\begin{itemize}" + "\n"
        tex += r"\compresslist" + "\n"
        for item in feat.get("items", []):
            tex += f"\\item {item}\n"
        tex += r"\end{itemize}" + "\n"
        tex += r"\vspace{0.5cm}" + "\n"
        tex += "}\n\n"
    
    # ARCHITECTURE
    if "architecture" in sections:
        arch = sections["architecture"]
        tex += r"\headerbox{" + arch.get("title", "System Architecture") + r"}{name=architecture,column=1,below=intro,span=2}{" + "\n"
        tex += r"\vspace{0.3cm}" + "\n"
        
        for subsection in arch.get("subsections", []):
            if subsection.get("heading"):
                tex += r"\textbf{" + subsection["heading"] + r"}" + "\n"
            if subsection.get("content"):
                tex += subsection["content"] + "\n"
            
            if subsection.get("numbered"):
                tex += r"\begin{enumerate}" + "\n"
            else:
                tex += r"\begin{itemize}" + "\n"
                tex += r"\compresslist" + "\n"
            
            for item in subsection.get("items", []):
                tex += f"\\item {item}\n"
            
            if subsection.get("numbered"):
                tex += r"\end{enumerate}" + "\n"
            else:
                tex += r"\end{itemize}" + "\n"
            
            tex += r"\vspace{0.5cm}" + "\n"
        
        tex += "}\n\n"
    
    # IMAGES SECTION
    tex += r"\headerbox{Visual Overview}{name=images,column=0,below=features,span=3}{" + "\n"
    
    if images:
        if len(images) >= 2:
            tex += r"""
\centering
\includegraphics[height=5cm]{""" + images[0] + r"""}
\hspace{2cm}
\includegraphics[height=5cm]{""" + images[1] + r"""}
"""
        else:
            tex += r"""
\centering
\includegraphics[height=6cm]{""" + images[0] + r"""}
"""
    else:
        tex += r"""
\centering
\textbf{Visual representations would appear here.}
\vspace{2cm}
"""
    
    tex += "}\n\n"
    
    # RESULTS
    if "results" in sections:
        results = sections["results"]
        tex += r"\headerbox{" + results.get("title", "Results") + r"}{name=results,column=0,below=images,span=3}{" + "\n"
        tex += r"\vspace{0.5cm}" + "\n"
        tex += r"\begin{minipage}[t]{0.48\textwidth}" + "\n"
        
        # Left column
        if "performance" in results:
            perf = results["performance"]
            tex += r"\textbf{" + perf.get("heading", "Performance:") + r"}" + "\n"
            tex += r"\begin{itemize}" + "\n"
            tex += r"\compresslist" + "\n"
            for item in perf.get("items", []):
                tex += f"\\item {item}\n"
            tex += r"\end{itemize}" + "\n"
            tex += r"\vspace{0.5cm}" + "\n"
        
        if "capabilities" in results:
            cap = results["capabilities"]
            tex += r"\textbf{" + cap.get("heading", "Capabilities:") + r"}" + "\n"
            tex += r"\begin{itemize}" + "\n"
            tex += r"\compresslist" + "\n"
            for item in cap.get("items", []):
                tex += f"\\item {item}\n"
            tex += r"\end{itemize}" + "\n"
        
        tex += r"\end{minipage}" + "\n"
        tex += r"\hfill" + "\n"
        tex += r"\begin{minipage}[t]{0.48\textwidth}" + "\n"
        
        # Right column - Formula
        if "formula" in results:
            form = results["formula"]
            tex += r"\textbf{" + form.get("heading", "Formula Breakdown:") + r"}" + "\n"
            tex += r"\vspace{0.3cm}" + "\n"
            tex += r"\begin{center}" + "\n"
            tex += r"\Large" + "\n"
            tex += "$" + form.get("equation", "E = mc^2") + "$\n"
            tex += r"\end{center}" + "\n"
            tex += r"\vspace{0.3cm}" + "\n"
            
            if "variables" in form:
                tex += "Where:\n"
                tex += r"\begin{itemize}" + "\n"
                tex += r"\compresslist" + "\n"
                for var in form["variables"]:
                    tex += f"\\item ${var['symbol']}$ = {var['description']}\n"
                tex += r"\end{itemize}" + "\n"
                tex += r"\vspace{0.3cm}" + "\n"
            
            if form.get("explanation"):
                tex += form["explanation"] + "\n"
        
        tex += r"\end{minipage}" + "\n"
        tex += r"\vspace{0.5cm}" + "\n"
        tex += "}\n\n"
    
    # CONCLUSION
    if "conclusion" in sections:
        conc = sections["conclusion"]
        tex += r"\headerbox{" + conc.get("title", "Conclusions") + r"}{name=conclusion,column=0,below=results,span=2,above=bottom}{" + "\n"
        tex += conc.get("content", "Conclusions here.") + "\n"
        tex += r"\vspace{0.5cm}" + "\n"
        tex += "}\n\n"
    
    # SUMMARY
    if "summary" in sections:
        summ = sections["summary"]
        tex += r"\headerbox{" + summ.get("title", "Summary Formula") + r"}{name=summary,column=2,below=results,span=1,above=bottom}{" + "\n"
        tex += r"\vspace{1cm}" + "\n"
        tex += r"\begin{center}" + "\n"
        tex += r"\Large" + "\n"
        tex += "$" + summ.get("formula", "E = mc^2") + "$\n"
        tex += r"\end{center}" + "\n"
        tex += r"\vspace{1cm}" + "\n"
        tex += "}\n\n"
    
    # End document
    tex += r"""\end{poster}
\end{document}
"""
    
    return tex

def compile_to_pdf(tex_file: str) -> Optional[str]:
    """Compile LaTeX to PDF"""
    print("\n🔨 Compiling LaTeX to PDF...")
    
    try:
        # Run twice
        for i in range(2):
            result = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", tex_file],
                capture_output=True,
                text=True
            )
        
        pdf_file = tex_file.replace('.tex', '.pdf')
        
        if os.path.exists(pdf_file):
            # Clean up
            for ext in ['.aux', '.log', '.out']:
                aux_file = tex_file.replace('.tex', ext)
                if os.path.exists(aux_file):
                    os.remove(aux_file)
            
            print(f"✓ PDF created: {pdf_file}")
            return pdf_file
        else:
            print("✗ PDF creation failed")
            return None
            
    except FileNotFoundError:
        print("✗ pdflatex not found")
        return None
    except Exception as e:
        print(f"✗ Compilation error: {e}")
        return None

def open_pdf_file(pdf_file: str):
    """Open the PDF file"""
    try:
        if platform.system() == "Darwin":
            subprocess.run(["open", pdf_file])
        elif platform.system() == "Windows":
            os.startfile(pdf_file)
        else:
            subprocess.run(["xdg-open", pdf_file])
        print("📂 Opening PDF...")
    except:
        print(f"📄 PDF saved: {pdf_file}")

# ============================================================================
# MAIN FUNCTION
# ============================================================================

def main():
    print("\n" + "="*80)
    print("🚀 POSTER GENERATOR WITH CONTEXT")
    print("="*80)
    
    # Get topic and context from command line
    if len(sys.argv) < 2:
        print("\nUsage:")
        print('  python context_poster.py "Topic"')
        print('  python context_poster.py "Topic" "Context string"')
        print('  python context_poster.py "Topic" -f context_file.txt')
        print('\nExample:')
        print('  python context_poster.py "Machine Learning" "Focus: healthcare, Methods: neural networks"')
        return
    
    topic = sys.argv[1]
    context = ""
    
    # Get context
    if len(sys.argv) > 2:
        if sys.argv[2] == "-f" and len(sys.argv) > 3:
            # Read from file
            try:
                with open(sys.argv[3], 'r', encoding='utf-8') as f:
                    context = f.read()
            except:
                print(f"✗ Could not read file: {sys.argv[3]}")
        else:
            # Context as string
            context = sys.argv[2]
    
    print(f"\n🎯 TOPIC: {topic}")
    if context:
        print(f"📄 CONTENT: Using {len(context)} chars of context")
    
    # Generate poster with context
    poster_data = generate_poster_json_with_context(topic, context)
    
    # Save JSON
    json_file = "poster_data.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(poster_data, f, indent=2, ensure_ascii=False)
    print(f"\n💾 JSON saved: {json_file}")
    
    # Download images
    keywords = poster_data.get("image_keywords", [])
    images = download_images(keywords[:2])
    
    # Create LaTeX
    tex = create_poster_tex(poster_data, images)
    tex_file = "poster.tex"
    
    with open(tex_file, 'w', encoding='utf-8') as f:
        f.write(tex)
    print(f"📝 LaTeX saved: {tex_file}")
    
    # Compile to PDF
    pdf_file = compile_to_pdf(tex_file)
    
    # Open if successful
    if pdf_file:
        open_pdf_file(pdf_file)
        
        print("\n" + "="*80)
        print("✅ POSTER GENERATED!")
        print(f"   JSON: {json_file}")
        print(f"   LaTeX: {tex_file}")
        print(f"   PDF: {pdf_file}")
        print("="*80)
    else:
        print("\n⚠️  PDF compilation failed")
        print(f"   LaTeX file: {tex_file}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n✗ Interrupted")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 ERROR: {e}")
        traceback.print_exc()
        sys.exit(1)