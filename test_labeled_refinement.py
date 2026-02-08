import sys
import os
import json

# Add ONLY the scenes directory to path
sys.path.insert(0, os.path.join(os.getcwd(), 'scenes'))

def test_labeled_diagram_refinement():
    try:
        import labeled_diagram_ai
        
        # Test data with different label formats
        test_slide = {
            'content': {
                'image': 'test_image.jpg',
                'labels': [
                    'Simple Label',
                    {'text': 'Dict Label', 'x': 0.2, 'y': 0.8, 'anchor': 'north'}
                ]
            }
        }
        
        # Create a mock image file
        with open('test_image.jpg', 'wb') as f:
            f.write(b'\x00' * 1024)
            
        # We need to mock analyze_image_with_gemini_3_and_labels to avoid network calls during basic test
        original_analyze = labeled_diagram_ai.analyze_image_with_gemini_3_and_labels
        labeled_diagram_ai.analyze_image_with_gemini_3_and_labels = lambda x, y: [
            {'x': 0.5, 'y': 0.5, 'anchor': 'south', 'original_label': 'Simple Label'}
        ]
        
        print("Testing generate_labeled_diagram_ai...")
        result = labeled_diagram_ai.generate_labeled_diagram_ai(test_slide)
        
        if any('blur shadow' in line for line in result):
            print("✅ Refined styling detected (blur shadow)")
        else:
            print("❌ Refined styling MISSING")
            
        if any('Simple Label' in line for line in result) and any('Dict Label' in line for line in result):
            print("✅ Label texts found in output")
        else:
            print("❌ Labels missing from output")
            
        # Restore mock
        labeled_diagram_ai.analyze_image_with_gemini_3_and_labels = original_analyze
        
        # Clean up
        if os.path.exists('test_image.jpg'):
            os.remove('test_image.jpg')
            
    except Exception as e:
        print(f"❌ Error during refinement test: {e}")

if __name__ == "__main__":
    test_labeled_diagram_refinement()
