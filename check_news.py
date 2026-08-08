import pickle
import os

metadata_path = "data/vector-storage/metadata.pkl"

if os.path.exists(metadata_path):
    with open(metadata_path, "rb") as f:
        data = pickle.load(f)
    
    print(f"--- 📊 DATABASE STATUS ---")
    print(f"Total Articles: {len(data)}")
    print("-" * 30)

    for idx, article in data.items():
        print(f"Title: {article.get('title')}")
        print(f"Source: {article.get('source')}")
        print(f"Bias: {article.get('bias_label')} ({article.get('bias_score')}%)")
        print(f"Summary: {article.get('summary')[:100]}...") # Just show first 100 chars
        print("-" * 30)
else:
    print("Database file not found. Check your storage path!")