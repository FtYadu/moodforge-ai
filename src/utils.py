import os
import requests
from PIL import Image
from io import BytesIO

def ensure_dir(path: str):
    if not os.path.exists(path):
        os.makedirs(path)

def download_image(url: str, save_path: str):
    try:
        response = requests.get(url)
        response.raise_for_status()
        image = Image.open(BytesIO(response.content))
        image.save(save_path)
        print(f"Saved image to {save_path}")
    except Exception as e:
        print(f"Failed to download image from {url}: {e}")

def resize_image_for_grid(image_path: str, target_size=(1024, 1024)):
    try:
        with Image.open(image_path) as img:
            img = img.resize(target_size, Image.Resampling.LANCZOS)
            img.save(image_path)
    except Exception as e:
        print(f"Failed to resize image {image_path}: {e}")
