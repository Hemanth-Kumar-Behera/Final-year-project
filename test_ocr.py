import os
# Change the import to match the function name in your ocr_engine.py
from src.ingestion.ocr_engine import process_ocr_task

# 1. Setup - Make sure this path is correct!
IMAGE_PATH = "data/sample_news.png"

if os.path.exists(IMAGE_PATH):
    print(f"🚀 Sending Image to Celery Worker...")
    
    # We use .delay() to send it to the Celery worker (Redis)
    # If you want to run it LOCALLY without Celery for a quick test, 
    # just use process_ocr_task(IMAGE_PATH)
    result = process_ocr_task.delay(IMAGE_PATH)
    
    print(f"✅ Task sent to worker! ID: {result.id}")
    print("Now look at your OTHER terminal (the one running Celery) to see the output.")
else:
    print(f"❌ Error: Could not find image at {IMAGE_PATH}")