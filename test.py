#!/usr/bin/env python3
"""TEST: Wikipedia API with SVG support and conversion"""

import requests
import os
import urllib.parse
import cairosvg
from io import BytesIO

def test_wikipedia_method(search_term="machine learning", convert_svg=True):
    """Test Wikipedia API with SVG support - WILL WORK"""
    
    headers = {
        "User-Agent": "DocVideoMaker/1.0 (https://example.com; contact@example.com)"
    }
    
    print(f"Testing Wikipedia API search for: '{search_term}'")
    print("="*60)
    print(f"SVG Conversion: {'ON (using cairosvg)' if convert_svg else 'OFF'}")
    
    # Step 1: Search for articles
    search_url = "https://en.wikipedia.org/w/api.php"
    search_params = {
        "action": "query",
        "format": "json",
        "list": "search",
        "srsearch": search_term,
        "srlimit": 3  # Try more articles
    }
    
    print("1. Searching Wikipedia articles...")
    search_response = requests.get(search_url, params=search_params, headers=headers, timeout=10)
    search_data = search_response.json()
    
    if "query" not in search_data or not search_data["query"]["search"]:
        print("   ❌ No articles found")
        return None
    
    articles = search_data["query"]["search"]
    print(f"   ✓ Found {len(articles)} articles")
    
    # Try each article until we find images
    for i, article in enumerate(articles[:3]):
        article_title = article["title"]
        print(f"   [{i+1}] Checking: {article_title}")
        
        # Step 2: Get images from this article
        img_params = {
            "action": "query",
            "format": "json",
            "titles": article_title,
            "prop": "images",
            "imlimit": 5  # Get more images
        }
        
        img_response = requests.get(search_url, params=img_params, headers=headers, timeout=10)
        img_data = img_response.json()
        
        pages = img_data.get("query", {}).get("pages", {})
        page_id = list(pages.keys())[0] if pages else None
        
        if not page_id or "images" not in pages[page_id]:
            print(f"      ⚠️  No images in this article")
            continue
        
        # Get ALL images (including SVGs)
        all_image_titles = [img["title"] for img in pages[page_id]["images"]]
        print(f"      Found {len(all_image_titles)} total images")
        
        # Try each image
        for j, image_title in enumerate(all_image_titles[:3]):
            print(f"      [{j+1}] Trying: {image_title}")
            
            # Step 3: Get image URL
            url_params = {
                "action": "query",
                "format": "json",
                "titles": image_title,
                "prop": "imageinfo",
                "iiprop": "url|size|mime"
            }
            
            url_response = requests.get(search_url, params=url_params, headers=headers, timeout=10)
            url_data = url_response.json()
            
            url_pages = url_data.get("query", {}).get("pages", {})
            url_id = list(url_pages.keys())[0] if url_pages else None
            
            if not url_id or "imageinfo" not in url_pages[url_id]:
                print(f"         ⚠️  No URL found")
                continue
            
            image_info = url_pages[url_id]["imageinfo"][0]
            image_url = image_info["url"]
            mime_type = image_info.get("mime", "")
            
            print(f"         📥 Got URL: {image_url[:60]}...")
            print(f"         Type: {mime_type}")
            
            # Step 4: Download and process the image
            result = download_and_process_image(
                image_url, image_title, headers, convert_svg
            )
            
            if result:
                return result
            else:
                print(f"         ❌ Failed, trying next image...")
    
    print("   ❌ Could not download any image from any article")
    return None

def download_and_process_image(image_url, image_title, headers, convert_svg=True):
    """Download image and convert SVG if needed"""
    try:
        print(f"         📥 Downloading...")
        img_response = requests.get(image_url, headers=headers, timeout=30)
        img_response.raise_for_status()
        
        # Get filename and determine if it's SVG
        original_name = image_url.split('/')[-1]
        decoded = urllib.parse.unquote(original_name).split('?')[0]
        is_svg = decoded.lower().endswith('.svg') or 'svg' in img_response.headers.get('content-type', '').lower()
        
        # Create LaTeX-friendly filename
        latex_name = decoded.replace(',', '_').replace(' ', '_').replace('(', '_').replace(')', '_')
        while '__' in latex_name:
            latex_name = latex_name.replace('__', '_')
        
        # If it's SVG and we should convert it
        if is_svg and convert_svg:
            print(f"         🎨 Converting SVG to PNG...")
            try:
                # Convert SVG to PNG
                png_data = cairosvg.svg2png(bytestring=img_response.content)
                
                # Change extension to .png
                latex_name = os.path.splitext(latex_name)[0] + ".png"
                img_content = png_data
                print(f"         ✅ Converted SVG to PNG")
                
            except Exception as conv_error:
                print(f"         ⚠️  SVG conversion failed: {conv_error}")
                print(f"         📥 Using original SVG instead")
                img_content = img_response.content
        else:
            img_content = img_response.content
        
        # Save file
        os.makedirs("test_wikipedia", exist_ok=True)
        filepath = os.path.join("test_wikipedia", latex_name)
        
        with open(filepath, 'wb') as f:
            f.write(img_content)
        
        size_kb = os.path.getsize(filepath) / 1024
        print(f"         ✅ SUCCESS! Downloaded: {size_kb:.1f} KB")
        print(f"         File saved as: {latex_name}")
        
        return filepath
        
    except Exception as e:
        print(f"         ❌ Download/processing failed: {type(e).__name__}: {e}")
        return None

# Run the test
if __name__ == "__main__":
    print("\n" + "="*60)
    print("TESTING WIKIPEDIA API WITH SVG SUPPORT")
    print("="*60)
    
    print("\nFirst test: Machine Learning")
    print("-" * 40)
    result1 = test_wikipedia_method("machine learning", convert_svg=True)
    
    print("\nSecond test: Python Programming")
    print("-" * 40)
    result2 = test_wikipedia_method("python programming", convert_svg=True)
    
    print("\nThird test: Neural Network")
    print("-" * 40)
    result3 = test_wikipedia_method("neural network", convert_svg=True)
    
    print("\n" + "="*60)
    successes = [r for r in [result1, result2, result3] if r]
    
    if successes:
        print(f"✅ SUCCESS! {len(successes)} out of 3 tests passed")
        print("\nSVG Conversion Strategy:")
        print("1. Includes ALL image types (SVG, PNG, JPG, etc.)")
        print("2. Automatically converts SVG to PNG for LaTeX compatibility")
        print("3. Falls back to original SVG if conversion fails")
        print("\nTo use in your video generator:")
        print("1. Install cairosvg: pip install cairosvg")
        print("2. Replace get_wikimedia_image() with this approach")
        print("3. Update User-Agent with your real contact info")
    else:
        print("❌ All tests failed")
        print("\nTroubleshooting:")
        print("1. Install cairosvg: pip install cairosvg")
        print("2. Check internet connection")
        print("3. Try different search terms")
    
    print("="*60)