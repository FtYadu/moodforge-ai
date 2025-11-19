import os
import json
import time
from flask import Flask, render_template, request, jsonify, send_from_directory
from src.analyzer import ConceptAnalyzer
from src.image_gen import LeonardoWrapper
from src.moodboard import MoodBoardComposer
from src.drive_integration import DriveIntegrator
from src.utils import ensure_dir, download_image

app = Flask(__name__, static_folder="frontend", template_folder="frontend")

# Initialize components
analyzer = ConceptAnalyzer()
image_gen = LeonardoWrapper()
composer = MoodBoardComposer()
drive = DriveIntegrator()

# Ensure directories
ensure_dir("data/generated")
ensure_dir("data/outputs")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/generate', methods=['POST'])
def generate():
    data = request.json
    concept = data.get('concept')
    
    if not concept:
        return jsonify({"error": "Concept is required"}), 400

    try:
        # 1. Analyze Concept
        print(f"Analyzing concept: {concept}")
        brief = analyzer.analyze_concept(concept)
        if not brief:
            return jsonify({"error": "Analysis failed"}), 500
            
        # 2. Generate Images
        print("Generating images...")
        generated_images = []
        
        # Character Ref
        char_desc = brief.get('character', "A generic model")
        char_ref_url = image_gen.generate_character_ref(char_desc)
        if char_ref_url:
            local_path = f"data/generated/char_ref_{int(time.time())}.png"
            download_image(char_ref_url, local_path)
            generated_images.append(local_path)
        
        # Generate Shots (Mocking loop for brevity, in real app iterate through brief['shots'])
        # For Phase 1 demo, we'll just generate a few based on the brief
        all_prompts = []
        if 'shots' in brief:
            for category in ['character', 'location', 'detail']:
                all_prompts.extend(brief['shots'].get(category, [])[:3])
        
        # Generate remaining images to reach 9
        for i, prompt in enumerate(all_prompts):
            if len(generated_images) >= 9:
                break
            print(f"Generating shot {i+1}: {prompt}")
            urls = image_gen.generate_image(prompt)
            if urls:
                local_path = f"data/generated/shot_{i}_{int(time.time())}.png"
                download_image(urls[0], local_path)
                generated_images.append(local_path)
        
        # Fill with placeholders if needed (for testing without full API usage)
        while len(generated_images) < 9:
             generated_images.append("data/generated/placeholder.png") # Ensure this exists or handle it

        # 3. Compose Mood Board
        print("Composing mood board...")
        output_filename = f"moodboard_{int(time.time())}.pdf"
        output_path = os.path.join("data/outputs", output_filename)
        
        composer.create_moodboard(
            generated_images, 
            brief.get('title', 'Mood Board'), 
            brief.get('palette', ['#000000']), 
            output_path
        )
        
        # 4. Upload to Drive
        print("Uploading to Drive...")
        drive_link = drive.upload_file(output_path)
        
        return jsonify({
            "status": "success",
            "brief": brief,
            "pdf_url": f"/outputs/{output_filename}",
            "preview_url": f"/outputs/{output_filename.replace('.pdf', '.png')}",
            "drive_link": drive_link
        })

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/outputs/<path:filename>')
def serve_output(filename):
    return send_from_directory('data/outputs', filename)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
