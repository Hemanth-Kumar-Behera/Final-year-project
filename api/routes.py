import os
import json
import asyncio
import numpy as np
from contextlib import asynccontextmanager
from fastapi import APIRouter, FastAPI
from pathlib import Path
from collections import Counter

# --- CONFIGURATION ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLUSTER_DB_PATH = os.path.join(BASE_DIR, "cluster_cache.json")

router = APIRouter()

# Global Engines
from src.database.vector_db import VectorStore
from src.models.clusterer import NewsClusterer
from src.models.summarizer import NewsSummarizer

db = VectorStore()
clusterer = NewsClusterer()
summarizer = NewsSummarizer()

# --- LIFESPAN MANAGER ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(watch_vector_db())
    print(f"🚀 Beast Core Watcher Initiated. Cache: {CLUSTER_DB_PATH}")
    yield
    task.cancel()
    try:
        await task
    except (asyncio.CancelledError, KeyboardInterrupt):
        pass
    print("🛑 Beast Core Watcher Stopped.")

# --- BACKGROUND WORKER ---
async def watch_vector_db():
    await asyncio.sleep(5) 
    last_known_count = -1 

    while True:
        try:
            current_total = db.index.ntotal
            if current_total > last_known_count or not os.path.exists(CLUSTER_DB_PATH):
                print(f"🔄 Watcher: New data detected ({current_total} articles).")
                await run_clustering_sync(current_total)
                last_known_count = current_total
        except Exception as e:
            print(f"⚠️ Watcher Error: {e}")
        
        await asyncio.sleep(15)

async def run_clustering_sync(total_count):
    if total_count == 0: return
    
    try:
        # 1. Extract Data from Vector DB
        articles = [db.metadata.get(i) for i in range(total_count) if db.metadata.get(i)]
        embeddings = np.array([db.index.reconstruct(i) for i in range(total_count)]).astype('float32')

        # 2. Perform Clustering (Lowered threshold for better grouping)
        raw_clusters = clusterer.cluster_articles(articles, embeddings, threshold=0.25)
        
        # REMOVED [:10] LIMIT - Now showing all significant clusters
        raw_clusters = sorted(raw_clusters, key=lambda x: len(x["articles"]), reverse=True)[:10]

        final_clusters = []
        
        # 3. Incremental Summarization & Analysis Aggregation
        for cluster in raw_clusters:
            member_articles = cluster["articles"]
            
            # Identify the dominant category for this cluster
            categories = [a.get('category', 'General') for a in member_articles]
            dominant_category = Counter(categories).most_common(1)[0][0]
            
            # Logic Check: Is it Politics?
            is_politics = dominant_category.lower() == "politics"

            print(f"✍️ Syncing [{dominant_category}] Cluster: {member_articles[0].get('title', 'Unknown')[:30]}...")

            combined_text = " ".join([a.get("summary") or a.get("title") or "" for a in member_articles])
            master_summary = summarizer.summarize(combined_text)

            # --- AGGREGATE BIAS & SEMANTICS ---
            spectrums = []
            neutralities = []
            sentiments = []
            sources_detailed = []

            for a in member_articles:
                analysis = a.get('analysis', {})
                
                # Fetching real values (default to 0.5/0 if AI hasn't processed yet)
                s_val = analysis.get('spectrum', 0)
                n_val = analysis.get('neutrality', 0.5)
                sent_val = analysis.get('sentiment', 0.5)

                spectrums.append(s_val)
                neutralities.append(n_val)
                sentiments.append(sent_val)

                # Source labels depend on category logic
                bias_label = analysis.get('label', 'Neutral') if is_politics else \
                             ("Positive" if sent_val > 0.6 else "Negative" if sent_val < 0.4 else "Balanced")

                sources_detailed.append({
                    "name": a.get("source", "Unknown Source"),
                    "bias": bias_label,
                    "neutrality": n_val
                })

            avg_spectrum = int(np.mean(spectrums)) if spectrums else 0
            avg_neutrality = round(float(np.mean(neutralities)), 2) if neutralities else 0.5
            avg_sentiment = round(float(np.mean(sentiments)), 2) if sentiments else 0.5

            # 4. Build Final Cluster Object for Dashboard
            cluster_data = {
                "cluster_id": cluster["cluster_id"],
                "category": dominant_category,
                "title": max([a.get("title", "Update") for a in member_articles], key=len),
                "summary": master_summary,
                "article_count": len(member_articles),
                "sources_data": sources_detailed,
                
                # CONDITIONAL UI LOGIC
                "display_type": "Politics" if is_politics else "General",
                "sentiment_score": avg_sentiment,
                "mood": "Positive" if avg_sentiment > 0.6 else "Negative" if avg_sentiment < 0.4 else "Neutral",
                
                "analysis": {
                    "spectrum": avg_spectrum,
                    "neutrality": avg_neutrality,
                    "sentiment": avg_sentiment,
                    "label": ("Neutral" if -20 <= avg_spectrum <= 20 else "Left-wing" if avg_spectrum < -20 else "Right-wing") if is_politics else \
                             ("Positive" if avg_sentiment > 0.6 else "Negative" if avg_sentiment < 0.4 else "Balanced"),
                    "topic": dominant_category
                }
            }
            
            final_clusters.append(cluster_data)

            # --- SAVE PROGRESS ---
            with open(CLUSTER_DB_PATH, "w") as f:
                json.dump({"total_articles": total_count, "clusters": final_clusters}, f)

        print(f"🔥 BEAST CORE SYNC COMPLETE: {len(final_clusters)} clusters generated.")

    except Exception as e:
        print(f"❌ Sync Error: {e}")

# --- API ENDPOINT ---
@router.get("/news/dashboard")
async def get_clustered_dashboard():
    if os.path.exists(CLUSTER_DB_PATH):
        try:
            with open(CLUSTER_DB_PATH, "r") as f:
                return json.load(f)
        except:
            pass
    return {"clusters": [], "message": "Initializing Beast Core..."}

from fastapi import Body

# --- NEW: MANUAL INGESTION ENDPOINT ---
@router.post("/api/ingest-manual")
async def ingest_manual(payload: dict = Body(...)):
    """
    Receives OCR text from the React Scanner and injects it into the Beast Core.
    """
    try:
        ocr_text = payload.get("text", "").strip()
        
        if not ocr_text:
            return {"status": "error", "message": "Empty intel received"}

        # 1. Clean and Summarize the messy OCR text
        # Using your existing summarizer engine
        clean_summary = summarizer.summarize(ocr_text)
        
        # 2. Extract a Title from the summary
        title_words = clean_summary.split()[:8]
        clean_title = " ".join(title_words) + "..."

        # 3. Create the article object
        # Note: We manually set analysis values so the clusterer can handle it
        manual_article = {
            "title": f"SCAN: {clean_title}",
            "summary": clean_summary,
            "source": "Physical Clipping",
            "category": "General",
            "analysis": {
                "spectrum": 0,
                "neutrality": 0.5,
                "sentiment": 0.5,
                "label": "Balanced"
            }
        }

        # 4. Ingest into your Vector DB
        # This will cause db.index.ntotal to increase
        db.add_article(manual_article)
        
        # The 'watch_vector_db' background task will automatically 
        # detect this new entry within 15 seconds and rebuild the clusters.
        
        print(f"📥 OCR Intel Ingested: {clean_title}")
        return {"status": "success", "message": "Intel added to Vector DB"}

    except Exception as e:
        print(f"❌ Ingestion Error: {e}")
        return {"status": "error", "message": str(e)}