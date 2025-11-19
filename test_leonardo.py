import os
import requests
import yaml

def load_config():
    with open('config.yaml', 'r') as f:
        return yaml.safe_load(f)

def test_connection():
    config = load_config()
    api_key = config.get('LEONARDO_API_KEY')
    
    if not api_key:
        print("⚠️  No Leonardo API key found in config.yaml. Skipping actual API call.")
        return

    url = "https://cloud.leonardo.ai/api/rest/v1/me"
    headers = {
        "accept": "application/json",
        "authorization": f"Bearer {api_key}"
    }

    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            print("✅ Leonardo.ai API connection successful!")
            print(f"User details: {response.json()}")
        else:
            print(f"❌ API connection failed: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"❌ Error connecting to Leonardo.ai: {e}")

if __name__ == "__main__":
    test_connection()
