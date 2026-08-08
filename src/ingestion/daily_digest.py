import pandas as pd
import numpy as np
from datetime import datetime, timedelta
# UPDATE THIS LINE to match your actual file name
from src.database.vector_db import VectorStorage 

def generate_report():
    # Initialize your storage class
    storage = VectorStorage()
    
    # Use the method you wrote to get data (usually returns a list or DF)
    # If your method is named differently, update it here
    try:
        df = storage.get_all_articles_as_df() 
    except AttributeError:
        # Fallback if the method name is different in your vector_db.py
        data = storage.load_all() # Common alternative name
        df = pd.DataFrame(data)

    if df.empty:
        print("📭 The Beast is hungry. No articles found in the Database.")
        return

    # Clean up the scores (ensure they are floats)
    df['score'] = pd.to_numeric(df['score'], errors='coerce').fillna(0)

    print("\n" + "="*50)
    print(f"🌎 GLOBAL INTELLIGENCE REPORT | {datetime.now().strftime('%Y-%m-%d')}")
    print("="*50)
    
    # --- 1. BIAS HEATMAP ---
    print(f"\n🔍 SOURCE BIAS PROFILE (Intensity):")
    # Group by source and find average bias confidence
    source_profile = df.groupby('source')['score'].mean().sort_values(ascending=False)
    
    for source, score in source_profile.items():
        # Visual indicator for "Beast Mode"
        indicator = "🔴" if score > 70 else "🟡" if score > 40 else "🟢"
        print(f"  {indicator} {source:15} | {score:.1f}%")

    # --- 2. MOST POLARIZING ---
    print("\n🚩 TOP 3 MOST BIASED HEADLINES:")
    highly_biased = df.sort_values(by='score', ascending=False).head(3)
    for _, row in highly_biased.iterrows():
        print(f"  - [{row['source']}] {row['title']}")
        print(f"    Label: {row['bias']} | Conf: {row['score']}%")

    # --- 3. TRENDING ---
    print("\n🔥 TOP TOPICS IN THE BEAST:")
    if 'category' in df.columns:
        print(df['category'].value_counts().head(5))
    else:
        print("  (Category data not available in current metadata)")

    print("\n" + "="*50)

if __name__ == "__main__":
    generate_report()