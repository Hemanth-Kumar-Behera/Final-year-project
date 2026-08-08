from src.ingestion.ocr_engine import process_ocr_task

# Replace with the path to your newspaper image
IMAGE_PATH = r"C:\Users\heman\OneDrive\Desktop\News-lens-pro\data\sample_news.png"

print("📤 Sending image to the background worker...")
result = process_ocr_task.delay(IMAGE_PATH)

print(f"✅ Task ID: {result.id}")
print("👀 Watch your other terminal... the worker should start crunching!")