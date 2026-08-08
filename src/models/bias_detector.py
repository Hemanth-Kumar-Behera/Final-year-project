from transformers import pipeline
import torch
from ..config import CATEGORIES 

class BiasDetector:
    def __init__(self):
        # Determine device (GPU if available)
        device = 0 if torch.cuda.is_available() else -1
        
        # We use BART-Large-MNLI for zero-shot classification (Topics & Bias)
        self.classifier = pipeline(
            "zero-shot-classification",
            model="facebook/bart-large-mnli",
            device=device
        )
        
        # Using a specialized sentiment pipeline for semantic analysis
        self.sentiment_analyzer = pipeline(
            "sentiment-analysis",
            model="distilbert-base-uncased-finetuned-sst-2-english",
            device=device
        )

        self.context_labels = CATEGORIES 
        self.bias_labels = ["Left-wing", "Neutral", "Right-wing"]

    def analyze(self, text):
        if isinstance(text, list): 
            text = " ".join(text)
        if not text.strip(): 
            return {"label": "N/A", "confidence": 0, "topic": "Unknown", "spectrum": 0}

        # Step 1: Detect Category (Sports, Health, Politics, etc.)
        context_result = self.classifier(text[:512], self.context_labels)
        top_topic = context_result['labels'][0]
        
        # Step 2: Semantic Sentiment Analysis (The "Mood" of the reporting)
        sent_result = self.sentiment_analyzer(text[:512])[0]
        # Normalize sentiment to a score: 0 (Negative) to 1 (Positive)
        sentiment_score = 0.8 if sent_result['label'] == 'POSITIVE' else 0.2
        
        # Step 3: Bias Analysis
        bias_label = "Neutral"
        bias_confidence = round(context_result['scores'][0] * 100, 2)
        spectrum_value = 0 # 0 is Dead Center

        if top_topic == "Politics":
            bias_result = self.classifier(text[:512], self.bias_labels)
            bias_label = bias_result['labels'][0]
            bias_confidence = round(bias_result['scores'][0] * 100, 2)
            
            # Map labels to numerical positions for your React Slider (-100 to 100)
            spectrum_map = {
                "Left-wing": -75,
                "Neutral": 0,
                "Right-wing": 75
            }
            spectrum_value = spectrum_map.get(bias_label, 0)

        # Step 4: Calculate Neutrality Index
        # (How close to the center is it? 1.0 is perfectly neutral)
        neutrality_index = round(1.0 - abs(spectrum_value / 100), 2)

        return {
            "topic": top_topic,
            "label": bias_label,
            "bias_label": bias_label, # Keeping for backward compatibility
            "confidence": bias_confidence,
            "spectrum": spectrum_value,
            "sentiment": sentiment_score,
            "neutrality": neutrality_index,
            "raw_sentiment_label": sent_result['label']
        }