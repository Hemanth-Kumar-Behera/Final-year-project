from transformers import pipeline
import torch

class NewsSummarizer:
    def __init__(self):
        device = 0 if torch.cuda.is_available() else -1
        
        try:
            self.summarizer = pipeline(
                "summarization", 
                model="facebook/bart-large-cnn", 
                device=device,
                local_files_only=True 
            )
        except Exception:
            print("📥 First run detected: Downloading BART-CNN model...")
            self.summarizer = pipeline(
                "summarization", 
                model="facebook/bart-large-cnn", 
                device=device
            )

    def summarize(self, text):
        if not text or len(text.split()) < 30: # Check by word count, not chars
            return text
            
        try:
            # We remove the local_files_only from the call context
            summary = self.summarizer(
                text, 
                max_length=150, 
                min_length=30, 
                do_sample=False,
                truncation=True 
            )
            return summary[0]['summary_text']
        except Exception as e:
            # If it still fails, just return the original text instead of crashing
            return text

    def summarize_cluster(self, articles):
        if not articles:
            return ""
            
        # 1. Clean and Combine
        # Filter out empty or tiny snippets that confuse the model
        valid_texts = [a.get('content', '') for a in articles if len(a.get('content', '')) > 100]
        
        if not valid_texts:
            return articles[0].get('content', '')[:300] # Fallback to a slice

        combined_text = " ".join(valid_texts)[:3000] # Keep under token limit

        # 2. Safety Check: If combined text is too short for a 'Summary'
        if len(combined_text.split()) < 50:
            return combined_text

        try:
            # CRITICAL: We do NOT pass model_kwargs here
            summary = self.summarizer(
                combined_text, 
                max_length=200, 
                min_length=50, # Reduced to avoid the 'input too short' error
                do_sample=False,
                truncation=True
            )
            return summary[0]['summary_text']
        except Exception as e:
            print(f"⚠️ Summarization failed: {e}")
            return valid_texts[0][:300] # Fallback