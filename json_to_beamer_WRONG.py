# main_simple.py - ALTERNATIVE SIMPLE VERSION
"""Simple pipeline runner"""

import os
import subprocess

def run_pipeline():
    """Run the complete pipeline manually"""
    print("🚀 Starting tutorial generation pipeline...")
    
    # Step 1: Generate LaTeX from JSON
    print("\n1️⃣  Generating LaTeX...")
    result1 = subprocess.run(
        ["python", "json_to_beamer.py", "tutorial.json", "tutorial.tex"],
        capture_output=True,
        text=True
    )
    
    if result1.returncode != 0:
        print(f"❌ LaTeX generation failed: {result1.stderr[:200]}")
        return False
    
    # Step 2: Convert PDF to video
    print("\n2️⃣  Creating video...")
    result2 = subprocess.run(
        ["python", "pdf_to_video.py", "--pdf", "tutorial.pdf", "--json", "tutorial.json"],
        capture_output=True,
        text=True
    )
    
    if result2.returncode != 0:
        print(f"❌ Video creation failed: {result2.stderr[:200]}")
        return False
    
    print("\n✅ Pipeline completed!")
    print("📁 Generated files:")
    for f in ["tutorial.tex", "tutorial.pdf", "presentation.mp4"]:
        if os.path.exists(f):
            size = os.path.getsize(f)
            unit = "KB" if size < 1024*1024 else "MB"
            size_val = size/1024 if unit == "KB" else size/(1024*1024)
            print(f"  • {f} ({size_val:.1f} {unit})")
    
    return True

if __name__ == "__main__":
    run_pipeline()