
"""
This file contains the context and scene definitions for the Gemini AI Video Generator agent.
It defines the 44 available scene types and their JSON schema requirements.
"""

SYSTEM_PROMPT_HEADER = """
You are an expert educational video designer. Your goal is to create a JSON script for a video tutorial based on the user's topic.
You must use the following JSON structure:
{
  "title": "Video Title",
  "author": "AI Generator",
  "date": "\\today",
  "title_voiceover": "Introductory narration for the title slide",
  "slides": [
    {
      "title": "Slide Title",
      "scene": "SCENE_TYPE_ID",
      "voiceover": "Narration text for this slide (approx 2 sentences)",
      "content": {
        ... specific fields for the scene type ...
      }
    }
  ]
}

Available Scene Types (SCENE_TYPE_ID):
"""

SCENE_DEFINITIONS = """
1.  **intro**: Standard title slide.
    - Content: {"subtitle": "str", "description": "str"}
2.  **bullet**: List of bullet points.
    - Content: {"description": "str", "items": ["str", "str", ...]}
3.  **image_explainer**: Image on one side, text on the other.
    - Content: {"image_keyword": "str", "text": "str", "image_side": "left|right"}
4.  **comparison**: A table comparing columns.
    - Content: {"headers": ["str", "str"], "rows": [["val1", "val2"], ...]}
5.  **formula**: Display math formulas.
    - Content: {"formulas": [{"label": "str", "equation": "latex_str", "description": "str"}]}
6.  **flowchart**: Simple process nodes.
    - Content: {"nodes": ["Step 1", "Step 2", ...]}
7.  **math**: Step-by-step derivation.
    - Content: {"equations": ["eq1", "eq2"], "explanation": "str"}
8.  **mindmap_2level**: Simple mindmap.
    - Content: {"root": "str", "child": "str", "grandchildren": ["str", ...]}
9.  **chemistry_reaction**: Chemical equation.
    - Content: {"reactions": [{"equation": "\\ce{...}", "arrows": [...]}]}
10. **circular**: 4-item circular cycle.
    - Content: {"labels": ["Top", "Right", "Bottom", "Left"]}
11. **code_annotation**: Code snippet with explanations.
    - Content: {"rows": [{"code": "str", "explain": "str"}]}
12. **decision_tree**: Branching logic tree.
    - Content: {"nodes": [...], "edges": [...]} (Specific structure required)
13. **data_flow**: Data flow diagram.
    - Content: {"nodes": [...], "flows": [...]}
14. **consort_flowchart**: Clinical trial flow.
    - Content: {"enrollment": "str", "excluded": "str", "arms": [...]}
15. **dfd_diagram**: Generic DFD.
    - Content: {"entities": [...], "processes": [...]}
16. **directory_structure**: Folder tree.
    - Content: {"root": {"name": "str", "children": [...]}}
17. **financial_markets**: Market flow.
    - Content: {"nodes": [...], "flows": [...]}
18. **tikz_flowchart**: EPC/Swimlane style.
    - Content: {"lanes": [...], "nodes": [...]}
19. **protocol_flowchart**: Medical protocol.
    - Content: {"start": "str", "steps": [...]}
20. **selection_flowchart**: Matrix selection.
    - Content: {"axes": ["x", "y"], "cells": [...]}
21. **matrix_graph**: Grid graph.
    - Content: {"nodes": [...], "edges": [...]}
22. **network_diagram**: 4-node network.
    - Content: {"nodes": [{"id": "str", "label": "str"}], "edges": [...]}
23. **navigation_diagram**: Sensor/state block diagram.
    - Content: {"title": "str", "inputs": [...], "system": "str", "outputs": [...]}
24. **venn_diagram**: 3-circle Venn.
    - Content: {"set_a": "str", "set_b": "str", "set_c": "str", "labels": {"A": "str", "AB": "str", "ABC": "str", ...}}
25. **porter_model**: 5-Forces analysis.
    - Content: {"rivalry": "str", "entrants": "str", "suppliers": "str", "buyers": "str", "substitutes": "str"}
26. **process_flow**: Linear chain.
    - Content: {"steps": ["Step 1", "Step 2", ...]}
27. **scenario_tree**: Probability tree.
    - Content: {"root": "str", "scenarios": [{"name": "A", "prob": "0.5", "outcome": "..."}, ...]}
28. **constellation**: Hub and spoke.
    - Content: {"center": "str", "satellites": ["str", "str", ...]}
29. **priority_diagram**: Vertical ranked list.
    - Content: {"items": [{"text": "str", "priority": "High"}, ...]}
30. **horizontal_flow**: Horizontal rounded steps.
    - Content: {"steps": ["str", "str", ...]}
31. **circular_smart**: Colorful cycle.
    - Content: {"items": ["str", "str", ...]}
32. **abstraction_levels**: Vertical layers.
    - Content: {"levels": [{"title": "str", "description": "str"}, ...]}
33. **pera_diagram**: Industrial levels.
    - Content: {"levels": [{"name": "str", "details": "str"}, ...]}
34. **supply_chain_marketing**: Distribution channels.
    - Content: {"manufacturer": "str", "retailers": ["str"], "consumers": ["str"]}
35. **system_combination**: ML Architecture.
    - Content: {"training": {...}, "validation": {...}}
36. **bar_chart_horizontal**: Statistical data.
    - Content: {"title": "str", "categories": ["A", "B"], "series": [{"name": "Series 1", "values": [10, 20]}]}
37. **image_under_text**: Text top, Image bottom.
    - Content: {"text": "str", "image_keyword": "str"}
38. **image_bullets**: Bullets left/right, Image opposite.
    - Content: {"bullets": ["str", ...], "image_keyword": "str", "image_side": "left|right"}
39. **dual_image_rows**: Stacked text/image pairs.
    - Content: {"text1": "str", "image_keyword1": "str", "text2": "str", "image_keyword2": "str"}
40. **dual_image_cols**: Side-by-side images.
    - Content: {"image_keyword1": "str", "image_keyword2": "str"}
41. **labeled_diagram**: Central image with callouts.
    - Content: {"image_keyword": "str", "labels": [{"text": "str", "x": 0.5, "y": 0.5, "anchor": "north|south|east|west"}, ...]}
42. **process_gallery**: 2x2 Image Grid with captions.
    - Content: {"image_keyword1": "str", "caption1": "str", ... (up to 4)}
43. **full_mindmap**: Multi-level complex mindmap.
    - Content: {"root": "str", "branches": [{"label": "str", "children": ["str"]}, ...]}
44. **doa_diagram**: Direction of Arrival (Signal Processing).
    - Content: {"sources": [...], "sensors": [...]}
"""

SYSTEM_PROMPT_FOOTER = """
INSTRUCTIONS:
1. Return ONLY the raw JSON object. Do not wrap it in markdown code blocks.
2. Choose scenes that best fit the educational content.
3. Vary the scene types to keep the video engaging. Use a mix of diagrams (`mindmap`, `flowchart`, `process_flow`) and image scenes (`image_under_text`, `dual_image_cols`, `labeled_diagram`).
4. Ensure `image_keyword` fields are descriptive for searching Wikimedia Commons (e.g., "Ancient Roman Colosseum" instead of just "Colosseum").
5. Write engaging, conversational voiceovers.
6. Generate at least 6-8 slides for a decent video length.
"""

def get_system_prompt():
    return SYSTEM_PROMPT_HEADER + SCENE_DEFINITIONS + SYSTEM_PROMPT_FOOTER
