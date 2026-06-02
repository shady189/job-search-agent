import os
import sys
import subprocess
from flask import Flask, request, render_template, Response, jsonify, send_file
from werkzeug.utils import secure_filename

# Initialize Flask, explicitly setting the template and static folders to the frontend directory
app = Flask(__name__, 
            template_folder='../frontend/templates', 
            static_folder='../frontend/static')

# Ensure the upload directory exists
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.join(BASE_DIR, 'input')
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')
os.makedirs(INPUT_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'resume' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['resume']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and file.filename.endswith('.pdf'):
        # Save explicitly as resume.pdf to match the agent's expected path
        file_path = os.path.join(INPUT_DIR, 'resume.pdf')
        file.save(file_path)
        return jsonify({'success': True, 'message': 'File uploaded successfully'})
    else:
        return jsonify({'error': 'Invalid file type. Please upload a PDF.'}), 400

@app.route('/run-agent')
def run_agent():
    """Execute the JobSearchAgent and stream its output via SSE."""
    script_path = os.path.join(BASE_DIR, 'JobSearchAgent.py')
    
    def generate():
        # Run the agent as a subprocess and stream output line-by-line
        process = subprocess.Popen(
            [sys.executable, '-u', script_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            cwd=BASE_DIR
        )
        
        for line in iter(process.stdout.readline, ''):
            # Format as Server-Sent Event
            yield f"data: {line.strip()}\n\n"
            
        process.stdout.close()
        process.wait()
        
        # Send a special DONE event when finished
        yield "data: DONE\n\n"

    return Response(generate(), mimetype='text/event-stream')

@app.route('/results')
def results():
    html_file = os.path.join(OUTPUT_DIR, 'job_search_results.html')
    if os.path.exists(html_file):
        return send_file(html_file)
    else:
        return "Results not found. Please run the agent first.", 404

if __name__ == '__main__':
    # Run the Flask app on port 5001 to avoid macOS AirPlay conflict
    app.run(debug=True, port=5001)
