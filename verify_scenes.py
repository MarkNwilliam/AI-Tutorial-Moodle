import sys
import os

# Add ONLY the scenes directory to path
sys.path.insert(0, os.path.join(os.getcwd(), 'scenes'))

def test_generators():
    test_data = {
        'comparison': {'headers': ['A', 'B'], 'rows': [['1', '2']]},
        'selection_flowchart': {'root': 'Start', 'rows': [{'question': 'Q1', 'answer': 'A1'}]},
        'process_gallery': {'image1': 'img1.png', 'caption1': 'Cap1'},
        'pera_diagram': {'levels': [{'label': 'L1', 'description': {'text': 'D1'}}]},
        'abstraction_levels': {'gradient_top': 'High', 'gradient_bottom': 'Low'},
        'process_flow': {'nodes': ['N1', 'N2'], 'labels': ['L1']},
        'flowchart': {'nodes': [{'label': 'Start'}, {'label': 'End'}], 'arrows': [{'from': 0, 'to': 1}]},
        'code_annotation': {'rows': [{'code': 'print(1)', 'explain': 'desc'}]},
        'financial_markets': {'lender': 'L', 'borrower': 'B'},
        'labeled_diagram_ai': {'image': 'dummy.jpg', 'labels': ['label1']}
    }

    scene_names = [
        'comparison', 'selection_flowchart', 'process_gallery', 
        'pera_diagram', 'abstraction_levels', 'process_flow', 
        'flowchart', 'code_annotation', 'financial_markets', 
        'labeled_diagram_ai'
    ]

    for name in scene_names:
        try:
            mod = __import__(name)
            gen_func_name = f"generate_{name}"
            if name == 'comparison': gen_func_name = "generate_comparison"
            elif name == 'selection_flowchart': gen_func_name = "generate_selection_flowchart"
            elif name == 'process_gallery': gen_func_name = "generate_process_gallery"
            elif name == 'pera_diagram': gen_func_name = "generate_pera_diagram"
            elif name == 'abstraction_levels': gen_func_name = "generate_abstraction_levels"
            elif name == 'process_flow': gen_func_name = "generate_process_flow"
            elif name == 'flowchart': gen_func_name = "generate_flowchart"
            elif name == 'code_annotation': gen_func_name = "generate_code_annotation"
            elif name == 'financial_markets': gen_func_name = "generate_financial_markets"
            elif name == 'labeled_diagram_ai': gen_func_name = "generate_labeled_diagram_ai"
            
            gen = getattr(mod, gen_func_name)
            slide = {'content': test_data[name]}
            result = gen(slide)
            if isinstance(result, list) and len(result) > 0:
                print(f"✅ {name}: Success ({len(result)} lines)")
            else:
                print(f"❌ {name}: Failed (Invalid result type or empty)")
        except ImportError as e:
            print(f"⚠️  {name}: Skipped due to import error - {e}")
        except Exception as e:
            print(f"❌ {name}: Error - {e}")

if __name__ == "__main__":
    if not os.path.exists('dummy.jpg'):
        with open('dummy.jpg', 'wb') as f:
            f.write(b'\x00' * 1024)
            
    test_generators()
    
    if os.path.exists('dummy.jpg'):
        os.remove('dummy.jpg')
