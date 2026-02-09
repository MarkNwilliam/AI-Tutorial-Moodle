"""
AI POSTER & VIDEO GENERATOR - STREAMLIT UI
Complete app with document upload, RAG retrieval, poster and video generation
"""
import streamlit as st
import json
import time
import base64
import os
import sys
import tempfile
import asyncio
import shutil
import hashlib

# 🚀 SILENCE BROKEN PIPE ERRORS (for | head -100 etc.)
# This ensures that even if stdout/stderr is closed, the app doesn't crash.
class SilentStream:
    def __init__(self, stream):
        self.stream = stream
    def write(self, data):
        try: self.stream.write(data)
        except BrokenPipeError: pass
    def flush(self):
        try: self.stream.flush()
        except BrokenPipeError: pass
    def __getattr__(self, name): return getattr(self.stream, name)

sys.stdout = SilentStream(sys.stdout)
sys.stderr = SilentStream(sys.stderr)

# 🚀 DISABLE PROGRESS BARS
os.environ["TQDM_DISABLE"] = "1"
try:
    import transformers.utils.logging as tf_logging
    tf_logging.disable_progress_bar()
except:
    pass

# Page config
st.set_page_config(
    page_title="AI Poster & Video Generator",
    page_icon="📊",
    layout="wide"
)

def is_gemini_overloaded(e: Exception) -> bool:
    """Check if the error is a Gemini 503/overload error"""
    err_str = str(e).lower()
    return "503" in err_str or "overloaded" in err_str or "unavailable" in err_str

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        text-align: center;
        color: #666;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<h1 class="main-header">📊 AI Poster & Video Generator</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Generate research posters and videos with Gemini 3</p>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### 🎬 Generation Options")
    generation_mode = st.radio(
        "What do you want to generate?",
        ["Poster Only", "Video Only", "Both Poster & Video"],
        key="generation_mode_selector"
    )
    
    st.markdown("---")
    st.markdown("**Powered by Gemini 3**")
    st.caption("Built for Gemini Hackathon 2026")

# Main content
st.markdown("## 📤 Upload Research Documents (Optional)")

uploaded_files = st.file_uploader(
    "Upload your research documents",
    type=["pdf", "docx", "txt"],
    accept_multiple_files=True,
    help="Upload PDF, DOCX, or TXT files",
    key="document_uploader"
)

if uploaded_files:
    st.success(f"✅ {len(uploaded_files)} file(s) uploaded")
    
    # File preview
    st.markdown("### 📄 Document Viewer")
    
    # File selector if multiple files
    if len(uploaded_files) > 1:
        selected_file = st.selectbox(
            "Select file to preview:",
            uploaded_files,
            format_func=lambda x: x.name,
            key="file_selector"
        )
    else:
        selected_file = uploaded_files[0]
    
    # Display file info
    col1, col2 = st.columns([3, 1])
    with col1:
        st.write(f"**📄 {selected_file.name}**")
    with col2:
        file_size = len(selected_file.getvalue()) / 1024
        st.caption(f"{file_size:.1f} KB")
    
    st.markdown("---")
    
    # Preview content based on file type
    if selected_file.name.endswith('.txt'):
        content = selected_file.getvalue().decode('utf-8')
        st.markdown("#### 📝 Text Content")
        st.text_area("", content, height=600, disabled=True, label_visibility="collapsed")
    
    elif selected_file.name.endswith('.pdf'):
        # Display PDF in iframe
        base64_pdf = base64.b64encode(selected_file.getvalue()).decode('utf-8')
        pdf_display = f'''
            <iframe 
                src="data:application/pdf;base64,{base64_pdf}" 
                width="100%" 
                height="800px" 
                type="application/pdf"
                style="border: 1px solid #ddd; border-radius: 8px;">
            </iframe>
        '''
        st.markdown("#### 📄 PDF Viewer")
        st.markdown(pdf_display, unsafe_allow_html=True)
    
    elif selected_file.name.endswith('.docx'):
        try:
            import docx
            doc = docx.Document(selected_file)
            content = "\n\n".join([para.text for para in doc.paragraphs if para.text.strip()])
            st.markdown("#### 📝 DOCX Content")
            st.text_area("", content, height=600, disabled=True, label_visibility="collapsed")
        except ImportError:
            st.warning("⚠️ Install python-docx to preview DOCX files: `pip install python-docx`")
        except Exception as e:
            st.error(f"Error reading DOCX: {e}")
    
    st.markdown("---")
    
    # --- AUTO RAG LOGIC ---
    # Create a hash of currently uploaded files to detect changes
    file_info = []
    for f in uploaded_files:
        file_info.append(f"{f.name}_{f.size}")
    current_files_hash = hashlib.md5("".join(file_info).encode()).hexdigest()
    
    # Initialize session state if not present
    if 'last_files_hash' not in st.session_state:
        st.session_state['last_files_hash'] = None
    if 'rag_success' not in st.session_state:
        st.session_state['rag_success'] = False
        
    # If hash changed, trigger RAG automatically
    if current_files_hash != st.session_state['last_files_hash']:
        st.session_state['rag_success'] = False # Reset status
        st.session_state['extracted_content'] = None # Clear old content
        
        with st.spinner("🧠 Automatically extracting key information from documents..."):
            try:
                from rag_system import DocumentRAG
                
                # Save uploaded files temporarily
                temp_files = []
                for uploaded_file in uploaded_files:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp:
                        tmp.write(uploaded_file.getvalue())
                        temp_files.append(tmp.name)
                
                # Initialize RAG
                rag = DocumentRAG()
                
                # Load and process
                documents = rag.load_documents(temp_files)
                
                # Create index
                rag.create_index(documents)
                
                # Query for relevant chunks
                queries = {
                    'Title': "What is the main title or topic of this research?",
                    'Introduction': "What is the introduction or overview?",
                    'Methodology': "What are the main methods or approaches?",
                    'Results': "What are the main results or findings?",
                    'Conclusion': "What is the conclusion and future work?"
                }
                
                extracted = {}
                for section, question in queries.items():
                    results = rag.query(question, top_k=3)
                    if results:
                        extracted[section.lower()] = results[0]['text']
                
                # Store in session state
                st.session_state['extracted_content'] = extracted
                st.session_state['last_files_hash'] = current_files_hash
                st.session_state['rag_success'] = True
                st.success("✅ Context extracted automatically!")
                
                # Clean up temp files
                for tmp_file in temp_files:
                    try: os.remove(tmp_file)
                    except: pass
                        
            except Exception as e:
                st.error(f"❌ Auto-RAG Error: {e}")
                st.session_state['last_files_hash'] = current_files_hash # Prevent infinite loop on failure
                st.session_state['rag_success'] = False
    
    elif st.session_state['rag_success']:
        st.info("💡 Document context is ready for generation.")
    
    st.markdown("---")
else:
    # Clear state if no files
    if 'last_files_hash' in st.session_state:
        st.session_state['last_files_hash'] = None
    if 'rag_success' in st.session_state:
        st.session_state['rag_success'] = False
    if 'extracted_content' in st.session_state:
        st.session_state['extracted_content'] = None

st.markdown("## 📝 Enter Your Research Topic or Question")

topic = st.text_area(
    "Research Topic / Video Question",
    placeholder="Example: Create a video about Machine Learning in Healthcare\n\nOr: Explain photosynthesis step by step",
    height=150,
    help="Enter the main topic for your poster/video",
    key="topic_input"
)

# Logic for enabling generate button:
# 1. Topic must be entered
# 2. If documents uploaded, RAG must be successful
can_generate = bool(topic)
if uploaded_files and not st.session_state.get('rag_success', False):
    can_generate = False

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    generate_btn = st.button(
        "🚀 Generate Content",
        type="primary",
        disabled=not can_generate,
        use_container_width=True,
        key="generate_btn"
    )

# Generate content
if generate_btn:
    # Build context from extracted content if available
    context = ""
    if 'extracted_content' in st.session_state:
        ext = st.session_state['extracted_content']
        context = f"""Based on the uploaded documents:
Title: {ext.get('title', '')}
Introduction: {ext.get('introduction', '')}
Methodology: {ext.get('methodology', '')}
Results: {ext.get('results', '')}
Conclusion: {ext.get('conclusion', '')}

Now, using this context: {topic}"""
    else:
        context = topic
    
    # Progress
    progress_bar = st.progress(0)
    status = st.empty()
    
    # GENERATE POSTER if selected
    if generation_mode in ["Poster Only", "Both Poster & Video"]:
        status.text("📊 Generating poster with Gemini 3...")
        progress_bar.progress(10)
        
        try:
            from poster_generator import generate_poster_json_with_context, create_poster_tex, download_images, compile_to_pdf
            
            # Generate poster JSON with context
            poster_data = generate_poster_json_with_context(topic, context)
            progress_bar.progress(30)
            
            # Save JSON
            json_file = "poster_data.json"
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(poster_data, f, indent=2, ensure_ascii=False)
            
            # Download images
            keywords = poster_data.get("image_keywords", [])
            images = download_images(keywords[:2])
            progress_bar.progress(50)
            
            # Create LaTeX
            tex = create_poster_tex(poster_data, images)
            tex_file = "poster.tex"
            with open(tex_file, 'w', encoding='utf-8') as f:
                f.write(tex)
            
            progress_bar.progress(60)
            status.text("🔨 Compiling LaTeX to PDF...")
            
            # Compile to PDF
            pdf_file = compile_to_pdf(tex_file)
            
            if pdf_file and os.path.exists(pdf_file):
                progress_bar.progress(70)
                status.text("✅ Poster generated!")
                
                st.success("🎉 Poster generated successfully!")
                st.markdown("### 📊 Generated Poster")
                
                # Display PDF
                with open(pdf_file, 'rb') as f:
                    pdf_bytes = f.read()
                    base64_pdf = base64.b64encode(pdf_bytes).decode('utf-8')
                    pdf_display = f'''
                        <iframe 
                            src="data:application/pdf;base64,{base64_pdf}" 
                            width="100%" 
                            height="800px" 
                            type="application/pdf"
                            style="border: 1px solid #ddd; border-radius: 8px;">
                        </iframe>
                    '''
                    st.markdown(pdf_display, unsafe_allow_html=True)
                
                # Download buttons
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.download_button(
                        label="📥 Download PDF",
                        data=pdf_bytes,
                        file_name="research_poster.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                with col2:
                    with open(json_file, 'r') as f:
                        json_data = f.read()
                    st.download_button(
                        label="📥 Download JSON",
                        data=json_data,
                        file_name="poster_data.json",
                        mime="application/json",
                        use_container_width=True
                    )
                with col3:
                    with open(tex_file, 'r') as f:
                        tex_data = f.read()
                    st.download_button(
                        label="📥 Download LaTeX",
                        data=tex_data,
                        file_name="poster.tex",
                        mime="text/plain",
                        use_container_width=True
                    )
            else:
                st.warning("⚠️ PDF compilation failed. LaTeX file generated.")
                with open(tex_file, 'r') as f:
                    tex_data = f.read()
                st.download_button(
                    label="📥 Download LaTeX",
                    data=tex_data,
                    file_name="poster.tex",
                    mime="text/plain"
                )
                    
        except ImportError as e:
            st.error(f"❌ Poster generation not available: {e}")
            st.info("Make sure context_poster.py is in the same directory")
        except Exception as e:
            if is_gemini_overloaded(e):
                st.error("🚀 Gemini is currently overloaded with requests. Please wait a few seconds and try clicking 'Generate' again!")
            else:
                st.error(f"❌ Poster generation failed: {e}")
            import traceback
            st.code(traceback.format_exc())
    
    # GENERATE VIDEO if selected
    if generation_mode in ["Video Only", "Both Poster & Video"]:
        status.text("🎬 Generating video with Gemini 3...")
        progress_bar.progress(80)
        
        try:
            from simple_video_generator_ai import generate_video_from_prompt
            
            # Generate video
            output_video = "generated_video.mp4"
            
            # Run async function
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(generate_video_from_prompt(context, output_video, save_json=True))
            loop.close()
            
            progress_bar.progress(90)
            status.text("✅ Video generated!")
            
            # Display video
            st.success("🎉 Video generated successfully!")
            st.markdown("### 🎬 Generated Video")
            
            if os.path.exists(output_video):
                # Read video file
                with open(output_video, 'rb') as video_file:
                    video_bytes = video_file.read()
                
                # Display video
                st.video(video_bytes)
                
                # Download button
                st.download_button(
                    label="📥 Download Video",
                    data=video_bytes,
                    file_name=output_video,
                    mime="video/mp4",
                    use_container_width=True
                )
                
        except ImportError as e:
            st.error(f"❌ Video generation not available: {e}")
            st.info("Make sure simple_video_generator_ai.py is in the same directory")
        except Exception as e:
            if is_gemini_overloaded(e):
                st.error("🚀 Gemini is currently overloaded with requests. Please wait a few seconds and try clicking 'Generate' again!")
            else:
                st.error(f"❌ Video generation failed: {e}")
            import traceback
            st.code(traceback.format_exc())
    
    progress_bar.progress(100)
    status.text("✅ Done!")
    time.sleep(0.3)
    progress_bar.empty()
    status.empty()

# Footer
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.caption("📊 Powered by Gemini 3")
with col2:
    st.caption("🚀 Gemini Hackathon 2026")
with col3:
    st.caption("💻 TU Dublin")