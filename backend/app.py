from flask import Flask, request, jsonify
from flask_cors import CORS
from transformers import pipeline, AutoModelForSeq2SeqLM, AutoTokenizer

import pdfplumber
import docx
from pptx import Presentation
import requests
from bs4 import BeautifulSoup
import logging
import os
from werkzeug.utils import secure_filename

from db import users_collection, teachers_collection, materials_collection
import bcrypt
import os
from flask import send_from_directory
from datetime import datetime

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True, allow_headers="*", methods=["GET", "POST", "OPTIONS"])
logging.basicConfig(level=logging.DEBUG)
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'pptx'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_pdf(filepath, start_page=1, end_page=None):
    text = ""
    try:
        if not os.path.exists(filepath):
            raise ValueError(f"File not found: {filepath}")
            
        if not os.access(filepath, os.R_OK):
            raise ValueError(f"File not readable: {filepath}")
            
        with pdfplumber.open(filepath) as pdf:
            total_pages = len(pdf.pages)
            app.logger.debug(f"Processing PDF with {total_pages} pages")
            
            if start_page < 1 or start_page > total_pages:
                raise ValueError(f"Start page must be between 1 and {total_pages}")
                
            if end_page is None:
                end_page = total_pages
            elif end_page < start_page or end_page > total_pages:
                raise ValueError(f"End page must be between {start_page} and {total_pages}")
                
            for page_num in range(start_page - 1, end_page):
                try:
                    page = pdf.pages[page_num]
                    page_text = page.extract_text()
                    
                    if page_text:
                        text += page_text + "\n"
                        app.logger.debug(f"Extracted {len(page_text)} characters from page {page_num + 1}")
                    else:
                        app.logger.warning(f"No text found on page {page_num + 1}")
                        
                except Exception as e:
                    app.logger.error(f"Error extracting text from page {page_num + 1}: {str(e)}")
                    continue
                    
        if not text.strip():
            raise ValueError("No extractable text found in the specified page range")
            
        app.logger.info(f"Successfully extracted text from pages {start_page} to {end_page}")
        return text.strip()
        
    except pdfplumber.PDFSyntaxError as e:
        app.logger.error(f"Invalid PDF file: {str(e)}")
        raise ValueError("The file appears to be corrupted or not a valid PDF")
    except Exception as e:
        app.logger.error(f"Error processing PDF: {str(e)}")
        raise ValueError(f"Failed to process PDF: {str(e)}")

def extract_text_from_docx(filepath):
    doc = docx.Document(filepath)
    text = "\n".join([para.text for para in doc.paragraphs])
    return text.strip()

def extract_text_from_pptx(filepath, start_slide=1, end_slide=None):
    prs = Presentation(filepath)
    text = ""
    total_slides = len(prs.slides)
    if end_slide is None or end_slide > total_slides:
        end_slide = total_slides
    for slide_num in range(start_slide - 1, end_slide):
        slide = prs.slides[slide_num]
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text += shape.text + "\n"
    return text.strip()

def extract_text_from_url(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        paragraphs = soup.find_all("p")
        text = "\n".join([para.get_text() for para in paragraphs])
        return text.strip()
    except requests.exceptions.RequestException:
        return None

def generate_summary(text):
    if not text or not isinstance(text, str) or text.strip() == "":
        return "Invalid input. Please enter text."
    
    try:
        # Preprocess text - remove extra whitespace and ensure minimum length
        text = ' '.join(text.split())
        if len(text) < 100:
            return "The text is too short to summarize effectively."
            
        # Split text into chunks if too long
        max_length = 1024  # Model's max token limit
        if len(text) > max_length:
            text = text[:max_length]
            app.logger.warning(f"Text truncated to {max_length} characters")
            
        summary = summarizer(text, max_length=130, min_length=30, do_sample=False)
        if not summary or len(summary) == 0:
            return "Unable to generate summary from the provided text."
            
        return summary[0]['summary_text']
    except Exception as e:
        app.logger.error(f"Error during summarization: {e}")
        return "An error occurred during summarization."

def parse_mcq(generated_text):
    """Parse the generated text into question, options, and the correct answer."""
    lines = generated_text.split("\n")
    question = lines[0].replace("Question:", "").strip()
    options = [line.replace("Option:", "").strip() for line in lines[1:-1]]
    correct_answer = lines[-1].replace("Answer:", "").strip()
    return question, options, correct_answer

@app.route('/summarize', methods=['POST'])
def summarize():
    if 'text' in request.json:
        text = request.json['text']
        summary = generate_summary(text)
        return jsonify({'summary': summary})
        
    return jsonify({'error': 'No text provided'}), 400

# @app.route('/quiz', methods=['POST'])
# def generate_quiz():
#     if 'quiz_data' in request.json:
#         quiz_data = request.json['quiz_data']
#         # Load the fine-tuned model and tokenizer
#         model = AutoModelForSeq2SeqLM.from_pretrained(r"D:\Study_Buddy\Study_Buddy\backend\Quiz")
#         tokenizer = AutoTokenizer.from_pretrained(r"D:\Study_Buddy\Study_Buddy\backend\Quiz")

#         # Generate MCQ
#         input_text = f"Context: {quiz_data} Generate multiple-choice questions with options."

#         inputs = tokenizer(input_text, return_tensors="pt", max_length=512, truncation=True)

#         # Generate the output using the fine-tuned model
#         outputs = model.generate(
#             inputs["input_ids"],
#             max_length=128,
#             num_beams=5,
#             temperature=0.2,
#             do_sample=True,
#             top_k=50,
#             top_p=0.95,
#             num_return_sequences=1,
#             early_stopping=True
#         )
#         generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)

#         app.logger.debug(f"Generated text: {generated_text}")  # Log the generated text
#         app.logger.debug(f"Generated text: {generated_text}")  # Log the generated text
#         question, options, correct_answer = parse_mcq(generated_text)



#         return jsonify({'question': question, 'options': options, 'correct_answer': correct_answer})
        
#     return jsonify({'error': 'No quiz data provided'}), 400

@app.route('/important_questions', methods=['POST'])
def generate_important_questions():
    if 'important_data' in request.json:
        important_data = request.json['important_data']
        # Logic for generating important questions based on important_data
        # For now, just return a placeholder response
        return jsonify({'important_questions': 'Generated important questions based on provided data'})
        
    return jsonify({'error': 'No important data provided'}), 400


@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    if not all(k in data for k in ("name", "email", "password", "role")):
        return jsonify({"success": False, "error": "Missing fields"}), 400
    if users_collection.find_one({"email": data["email"]}):
        return jsonify({"success": False, "error": "Email already exists"}), 400
    
    hashed_password = bcrypt.hashpw(data["password"].encode('utf-8'), bcrypt.gensalt())

    users_collection.insert_one({
        "name": data["name"],
        "email": data["email"],
        "password": hashed_password,
        "role": data["role"]
    })
    return jsonify({"success": True})

@app.route('/signin', methods=['POST'])
def signin():
    data = request.get_json()
    user = users_collection.find_one({
        "email": data.get("email"),
        "role": data.get("role")
    })
    
    if user and bcrypt.checkpw(data.get("password").encode('utf-8'), user["password"]):
        return jsonify({"success": True, "role": user["role"], "name": user["name"]})

@app.route('/teacher/profile', methods=['POST'])
def create_or_update_teacher_profile():
    data = request.get_json()
    required_fields = ['user_email', 'name', 'bio']
    if not all(field in data for field in required_fields):
        return jsonify({'success': False, 'error': 'Missing fields'}), 400

    user_email = data['user_email']
    teacher = teachers_collection.find_one({'email': user_email})

    if teacher:
        teachers_collection.update_one(
            {'email': user_email},
            {'$set': {'name': data['name'], 'bio': data['bio']}}
        )
    else:
        teachers_collection.insert_one({
            'email': user_email,
            'name': data['name'],
            'bio': data['bio']
        })

    return jsonify({'success': True})

@app.route('/teacher/profile/<email>', methods=['GET'])
def get_teacher_profile(email):
    teacher = teachers_collection.find_one({'email': email}, {'_id': 0})
    if not teacher:
        return jsonify({'success': False, 'error': 'Profile not found'}), 404
    return jsonify({'success': True, 'profile': teacher})

STUDY_MATERIALS_FOLDER = 'study_materials'
if not os.path.exists(STUDY_MATERIALS_FOLDER):
    os.makedirs(STUDY_MATERIALS_FOLDER)

@app.route('/teacher/materials', methods=['POST'])
def upload_study_material():
    if 'file' not in request.files:
        return jsonify({'success': False, 'error': 'No file part'}), 400
    file = request.files['file']
    title = request.form.get('title')
    description = request.form.get('description', '')
    teacher_email = request.form.get('teacher_email')

    if not file or file.filename == '':
        return jsonify({'success': False, 'error': 'No selected file'}), 400
    if not title or not teacher_email:
        return jsonify({'success': False, 'error': 'Missing title or teacher email'}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(STUDY_MATERIALS_FOLDER, filename)
    file.save(filepath)

    materials_collection.insert_one({
        'teacher_email': teacher_email,
        'title': title,
        'description': description,
        'file_path': filepath,
        'uploaded_at': datetime.utcnow()
    })

    return jsonify({'success': True})

@app.route('/teacher/materials/<teacher_email>', methods=['GET'])
def get_study_materials(teacher_email):
    materials = list(materials_collection.find({'teacher_email': teacher_email}, {'_id': 0}))
    return jsonify({'success': True, 'materials': materials})

@app.route('/study_materials/<filename>', methods=['GET'])
def download_study_material(filename):
    return send_from_directory(STUDY_MATERIALS_FOLDER, filename)
if __name__ == "__main__":
    print("Starting Flask app on http://0.0.0.0:5002")
    app.run(debug=True, host='0.0.0.0', port=5002)
