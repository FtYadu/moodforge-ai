import json
import os
from typing import Dict, Any
import openai
import yaml

class ConceptAnalyzer:
    def __init__(self, config_path: str = "config.yaml"):
        self.config = self._load_config(config_path)
        openai.api_key = self.config.get("OPENAI_API_KEY")
        
        self.templates = {
            "wedding": "Focus on romance, elegance, floral arrangements, and venue details.",
            "corporate": "Focus on professionalism, branding, clean lines, and office environments.",
            "product": "Focus on lighting, texture, background context, and product highlighting.",
            "fashion": "Focus on styling, pose, fabric details, and atmospheric lighting."
        }

    def _load_config(self, path: str) -> Dict[str, Any]:
        try:
            with open(path, 'r') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            print(f"Config file not found at {path}")
            return {}

    def analyze_concept(self, prompt: str) -> Dict[str, Any]:
        """
        Analyzes a one-liner concept and returns a structured brief.
        """
        system_prompt = """
        You are an expert creative director. Analyze the user's concept and extract a structured brief for a mood board.
        Output MUST be a valid JSON object with the following keys:
        - title: A catchy title for the mood board.
        - mood: A list of 3-5 mood keywords (e.g., "Romantic", "Ethereal").
        - style: A description of the visual style (e.g., "Cinematic, warm lighting").
        - palette: A list of 5 hex color codes.
        - character: A detailed description of the main characters (if any).
        - shots: A dictionary with keys 'character', 'location', 'detail', each containing a list of 3 specific image prompts.
        
        Ensure the prompts are optimized for Leonardo.ai (highly descriptive, artistic style keywords).
        """

        try:
            response = openai.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            
            content = response.choices[0].message.content
            # Clean up potential markdown formatting
            if content.startswith("```json"):
                content = content.replace("```json", "").replace("```", "")
            
            return json.loads(content)
        except Exception as e:
            print(f"Error in analysis: {e}")
            return {}

    def get_template_suggestion(self, concept: str) -> str:
        """
        Simple keyword matching to suggest a template.
        """
        concept_lower = concept.lower()
        if "wedding" in concept_lower or "marriage" in concept_lower:
            return "wedding"
        elif "office" in concept_lower or "business" in concept_lower:
            return "corporate"
        elif "shoe" in concept_lower or "bottle" in concept_lower or "product" in concept_lower:
            return "product"
        elif "dress" in concept_lower or "fashion" in concept_lower:
            return "fashion"
        return "general"

if __name__ == "__main__":
    # Test run
    analyzer = ConceptAnalyzer()
    result = analyzer.analyze_concept("Luxury wedding at Burj Al Arab, sunset vibes")
    print(json.dumps(result, indent=2))
