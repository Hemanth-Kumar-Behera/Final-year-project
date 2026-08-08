import os
import numpy as np
from celery import Celery
from pathlib import Path

# --- SINGLETON AI INITIALIZATION ---
# We initialize these ONCE when the worker starts, not inside every task.
from src.models.summarizer import NewsSummarizer
from src.models.bias_detector import BiasDetector
from src.database.vector_db import VectorStore

print("🧠 BEAST CORE: Initializing AI Models...")
summarizer = NewsSummarizer()
bias_engine = BiasDetector()
vector_db = VectorStore()
print("✅ BEAST CORE: Systems Online.")

# --- CELERY CONFIG ---
REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
app = Celery("news_beast", broker=REDIS_URL, backend=REDIS_URL)

app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    worker_concurrency=1, # Solo pool handles AI much better
    task_time_limit=600,  # 10 min limit for heavy Docling tasks
)

# --- TASK 1: THE GLOBAL SYNCER (20+ SOURCES) ---
@app.task(name="sync_global_news")
def sync_global_news():
    TARGETS = {
        "BBC": "https://www.bbc.com/news",
        "Reuters": "https://www.reuters.com/world/",
        "CNN": "https://edition.cnn.com/world",
        "AlJazeera": "https://www.aljazeera.com/where/middle-east/",
        "AssociatedPress": "https://apnews.com/hub/world-news",
        "FoxNews": "https://www.foxnews.com/world",
        "TheGuardian": "https://www.theguardian.com/world",
        "NYTimes": "https://www.nytimes.com/section/world",
        "DeutscheWelle": "https://www.dw.com/en/world/s-3392",
        "SkyNews": "https://news.sky.com/world",
        "NDTV": "https://www.ndtv.com/world-news",
        "TimesOfIndia": "https://timesofindia.indiatimes.com/world",
        "TheHindu": "https://www.thehindu.com/news/international/",
        "CNA": "https://www.channelnewsasia.com/world",
        "SouthChinaMorningPost": "https://www.scmp.com/news/world",
        "TechCrunch": "https://techcrunch.com/category/artificial-intelligence/",
        "Wired": "https://www.wired.com/category/science/",
        "Bloomberg": "https://www.bloomberg.com/politics",
        "CNBC": "https://www.cnbc.com/world-politics/",
        "IndoAsianNews": "https://ians.in/"
    }

    for name, url in TARGETS.items():
        # High-Priority Parallelism
        process_single_site.apply_async(args=[name, url], priority=5)

    return f"🚀 Parallel deployment launched for {len(TARGETS)} global nodes."

# --- TASK 2: INDIVIDUAL SITE PROCESSOR ---
@app.task(name="process_single_site")
def process_single_site(name, url):
    from src.ingestion.web_scrapers import NewsScraper
    scraper = NewsScraper()

    articles = scraper.scrape_site(name, url) 
    count = 0
    
    for art in articles:
        # 1. Deduplication using URL Hash
        if vector_db.exists(art['url']):
            continue

        try:
            # 2. Sequential AI Processing (Using Pre-loaded Models)
            art['summary'] = summarizer.summarize(art['content'])
            bias_data = bias_engine.analyze(art['content'])
            
            # Standardize bias data format
            if isinstance(bias_data, list): bias_data = bias_data[0]
            
            art['bias_label'] = bias_data.get('label', 'Neutral')
            art['bias_score'] = bias_data.get('confidence', 0)
            art['source_name'] = name

            # 3. Vector Embedding & Storage
            embeddings = vector_db.model.encode([art['content']]) 
            vector_db.add_to_db(embeddings, [art])
            count += 1
            
        except Exception as e:
            print(f"⚠️ Node {name} failed to process article: {e}")
            
    return f"✅ {name} synchronized: {count} stories added."

# --- TASK 3: ADVANCED OCR PROCESSOR (DOCLING V2) ---
@app.task(name="process_ocr_upload")
def process_ocr_upload(image_path):
    # Import inside task to avoid circular imports
    from src.ingestion.ocr_engine import process_ocr_task 
    
    print(f"🛰️ BEAST SCAN: Analyzing Image Structure: {image_path}")
    stories = process_ocr_task(image_path)
    
    if not stories:
        return "⚠️ OCR Engine (Docling) returned no data. Check layout complexity."

    processed_count = 0
    for i, story in enumerate(stories):
        # Handle both dict and raw text outputs from Docling
        raw_text = story.get('content', '') if isinstance(story, dict) else str(story)

        # Noise filter for e-paper sharing/ads
        if len(raw_text.strip()) < 50:
            continue

        try:
            # Multi-Stage AI Enrichment
            summary = summarizer.summarize(raw_text)
            bias_data = bias_engine.analyze(raw_text)
            if isinstance(bias_data, list): bias_data = bias_data[0]

            final_art = {
                "title": story.get('title') if isinstance(story, dict) and story.get('title') else f"Intelligence Clip {i+1}",
                "content": raw_text,
                "summary": summary,
                "bias_label": bias_data.get('label', 'Neutral'),
                "bias_score": bias_data.get('confidence', 0),
                "url": f"local://{Path(image_path).name}/{i}",
                "source_name": "AI OCR Analysis"
            }

            # Vectorize the Segment
            embeddings = vector_db.model.encode([raw_text])
            vector_db.add_to_db(embeddings, [final_art])
            processed_count += 1
            print(f"📊 Segment {i} Analyzed and Indexed.")
            
        except Exception as e:
            print(f"❌ Analysis failed for segment {i}: {e}")
        
    return f"📸 Intelligence extracted: {processed_count} clusters mapped to Vector DB."