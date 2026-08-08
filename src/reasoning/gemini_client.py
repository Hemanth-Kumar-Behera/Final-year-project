import google.generativeai as genai
import os

class GeminiClient:
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')

    def get_completion(self, prompt):
        response = self.model.generate_content(prompt)
        return response.text