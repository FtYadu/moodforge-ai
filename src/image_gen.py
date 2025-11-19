import os
import time
import requests
import yaml
from typing import List, Dict, Optional

class LeonardoWrapper:
    def __init__(self, config_path: str = "config.yaml"):
        self.config = self._load_config(config_path)
        self.api_key = self.config.get("LEONARDO_API_KEY")
        self.base_url = "https://cloud.leonardo.ai/api/rest/v1"
        self.headers = {
            "accept": "application/json",
            "content-type": "application/json",
            "authorization": f"Bearer {self.api_key}"
        }

    def _load_config(self, path: str) -> Dict:
        try:
            with open(path, 'r') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            print(f"Config file not found at {path}")
            return {}

    def generate_image(self, prompt: str, model_id: str = "6bef9f1b-29cb-40c7-b9df-32b51c1f67d3", num_images: int = 1, width: int = 1024, height: int = 768) -> List[str]:
        """
        Generates images using Leonardo.ai.
        Returns a list of image URLs.
        """
        payload = {
            "prompt": prompt,
            "modelId": model_id,
            "width": width,
            "height": height,
            "num_images": num_images,
            "alchemy": True,
            "photoReal": True
        }

        try:
            # 1. Initiate Generation
            response = requests.post(f"{self.base_url}/generations", json=payload, headers=self.headers)
            response.raise_for_status()
            generation_id = response.json()['sdGenerationJob']['generationId']
            
            # 2. Poll for completion
            return self._wait_for_generation(generation_id)
        except Exception as e:
            print(f"Error generating image: {e}")
            return []

    def _wait_for_generation(self, generation_id: str, timeout: int = 60) -> List[str]:
        start_time = time.time()
        while time.time() - start_time < timeout:
            response = requests.get(f"{self.base_url}/generations/{generation_id}", headers=self.headers)
            if response.status_code == 200:
                data = response.json()
                status = data['generations_by_pk']['status']
                if status == 'COMPLETE':
                    return [img['url'] for img in data['generations_by_pk']['generated_images']]
                elif status == 'FAILED':
                    print("Generation failed.")
                    return []
            time.sleep(2)
        print("Generation timed out.")
        return []

    def generate_character_ref(self, character_description: str) -> Optional[str]:
        """
        Generates a base character reference image.
        """
        print(f"Generating character reference for: {character_description}")
        images = self.generate_image(character_description, num_images=1)
        return images[0] if images else None

    def generate_consistent_images(self, prompts: List[str], ref_image_url: str) -> Dict[str, List[str]]:
        """
        Generates images using a reference image for consistency.
        Note: This uses Leonardo's Image Guidance feature (ControlNet/IP-Adapter).
        """
        # Placeholder for Image Guidance implementation
        # In a real implementation, we would upload the ref_image_url as an init image or controlnet input
        # For Phase 1, we will append the character description to the prompt as a fallback if API complexity is high
        
        results = {}
        for prompt in prompts:
            print(f"Generating consistent shot: {prompt}")
            # TODO: Add controlnets logic here
            images = self.generate_image(prompt, num_images=1)
            results[prompt] = images
            
        return results

    def validate_consistency(self, image_path_1: str, image_path_2: str) -> float:
        """
        Validates consistency between two images using CLIP (mocked for now).
        """
        # Mock validation
        return 0.85

if __name__ == "__main__":
    # Test run
    gen = LeonardoWrapper()
    # print(gen.generate_image("A futuristic city skyline"))
