from flask import Flask, render_template, request, jsonify
import os

app = Flask(__name__)

# Set upload folder and allowed extensions
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['ALLOWED_EXTENSIONS'] = {'mp4', 'avi', 'mov', 'mkv'}

# Function to check allowed file extensions
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'video_file' not in request.files:
        return 'No file part', 400

    file = request.files['video_file']
    
    if file.filename == '':
        return 'No selected file', 400
    
    if file and allowed_file(file.filename):
        # Save the uploaded video file
        filename = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filename)
        
        # Add your processing logic here (e.g., send the video to Django for subtitle generation)
        return jsonify({"message": "File uploaded successfully", "filename": filename}), 200
    else:
        return 'Invalid file type', 400

if __name__ == '__main__':
    app.run(debug=True)
