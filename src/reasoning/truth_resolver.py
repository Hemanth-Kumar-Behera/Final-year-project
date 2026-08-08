import google.generativeai as genai
import os

class TruthResolver:
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')

    def resolve_narratives(self, articles):
        """
        Beast Mode: Compares sources to find the factual core.
        """
        # Combine all article summaries into one prompt
        combined_text = "\n\n".join([
            f"Source: {a['source_name']} (Bias: {a['bias_label']})\nSummary: {a['summary']}" 
            for a in articles
        ])

        prompt = f"""
        You are a News Intelligence Auditor. I will provide multiple reports on the same event.
        
        REPORTS:
        {combined_text}

        TASK:
        1. Identify the 'Core Facts' agreed upon by ALL sources.
        2. Identify 'Points of Contention' (where Left and Right sources disagree).
        3. Provide a 'Neutral Ground' summary (The Truth).
        
        Format the output as a clean JSON object with keys: 'facts', 'controversies', and 'ground_truth'.
        """
        
        response = self.model.generate_content(prompt)
        return response.text