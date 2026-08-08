import re
import os
import json
import asyncio
from pathlib import Path
from docling.document_converter import DocumentConverter
from docling_core.types.doc.labels import DocItemLabel
from src.celery_app import app
from src.models.bias_detector import BiasDetector

# Initialize models globally for the worker process
# (Note: In production, moving these inside the task prevents memory bloat)
detector = BiasDetector()
converter = DocumentConverter()

# --- CONFIGURATION: Garbage patterns for e-papers ---
NOISE_PATTERNS = [
    r"whatsapp", r"facebook", r"twitter", r"instagram", 
    r"e-paper", r"the publishers?", r"permit(ting)? sharing",
    r"click here", r"all rights reserved", r"scan to read",
    r"ocr scan", r"a missing"
]

def clean_text_list(text_parts):
    """Removes duplicates and social media junk from OCR fragments."""
    cleaned = []
    for text in text_parts:
        text = text.strip()
        # Skip noise patterns
        if any(re.search(p, text, re.IGNORECASE) for p in NOISE_PATTERNS):
            continue
        # Skip very short fragments (UI elements)
        if len(text.split()) < 4:
            continue
        cleaned.append(text)
    
    # Remove duplicates while maintaining order
    return list(dict.fromkeys(cleaned))

@app.task(name="process_ocr_task")
def process_ocr_task(image_path):
    path = Path(image_path).resolve()
    if not path.exists():
        print(f"❌ File not found: {image_path}")
        return []

    try:
        print(f"🧠 Docling V2: Processing {path.name}...")
        result = converter.convert(path)
        doc = result.document
        
        stories = []
        current_story = {"title": "OCR Clip", "text_parts": []}
        
        # 1. Iterate through document items
        for item, level in doc.iterate_items():
            label = getattr(item, "label", None)
            text = item.text.strip()
            
            # Identify Headlines/Sections
            if label in [DocItemLabel.TITLE, DocItemLabel.SECTION_HEADER]:
                if current_story["text_parts"]:
                    stories.append(current_story)
                current_story = {
                    "title": text if len(text) > 5 else "News Update", 
                    "text_parts": []
                }
            
            # Identify Body Text
            elif label in [DocItemLabel.PARAGRAPH, DocItemLabel.LIST_ITEM]:
                current_story["text_parts"].append(text)

        # Add the final story
        if current_story["text_parts"]:
            stories.append(current_story)

        # 2. Final Filtering and Analysis
        final_results = []
        for i, story in enumerate(stories):
            # Apply the garbage filter to text parts
            filtered_parts = clean_text_list(story["text_parts"])
            full_content = " ".join(filtered_parts)
            
            # CRITICAL: Ignore story if it's mostly junk or too short
            if len(full_content) < 200: 
                continue

            # Run political/sentiment analysis
            analysis = detector.analyze(full_content)
            
            # Prepare data for your Comparison Dashboard
            final_results.append({
                "title": story["title"],
                "content": full_content,
                "category": analysis.get('topic', 'General'),
                "bias_label": analysis.get('label', 'Neutral'),
                "political_spectrum": analysis.get('spectrum', 'Center'), # For Left/Right display
                "confidence": f"{analysis.get('confidence', 0)}%",
                "source": "Verified OCR Scan",
                "raw_text": full_content,
                "metadata": {
                    "is_newspaper_clip": True,
                    "sentiment_score": analysis.get('sentiment', 0.5)
                }
            })

        print(f"🔥 Successfully extracted {len(final_results)} clean stories.")
        return final_results

    except Exception as e:
        print(f"❌ Docling V2 Analysis Failed: {e}")
        return []