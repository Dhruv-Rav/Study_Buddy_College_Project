# Study Buddy College Project

## Overview
Study Buddy is a web application designed to assist students and teachers with study materials, summarization, and quiz generation using AI models. The project consists of a React frontend and a Flask backend integrated with AI models for text summarization and quiz generation.

## Features
- User authentication (Sign Up / Sign In)
- Teacher profile management
- Upload and download study materials (PDF, DOCX, PPTX)
- Text summarization using a pre-trained transformer model
- AI-powered quiz generation (multiple-choice questions) using a fine-tuned model
- Responsive and user-friendly React frontend with Tailwind CSS

## Project Structure
```
Study_Buddy_College_Project/
├── backend/                      # Flask backend API
│   ├── app.py                   # Main backend application
│   ├── db.py                    # Database connection and collections
│   ├── requirements.txt         # Python dependencies
│   ├── fine_tuned_model1/       # Large fine-tuned AI model (excluded from Git)
│   ├── study_materials/         # Uploaded study materials (excluded from Git)
│   └── uploads/                 # User uploads (excluded from Git)
├── src/                         # React frontend source code
│   ├── components/              # React components
│   ├── lib/                     # Helper libraries (API calls, summarizer)
│   ├── App.jsx                 # Main React app component
│   ├── main.jsx                # React entry point
│   └── index.css               # Global styles
├── .gitignore                   # Git ignore rules (excludes large files)
├── package.json                 # Frontend dependencies and scripts
├── tailwind.config.js           # Tailwind CSS configuration
├── vite.config.js               # Vite build configuration
└── README.md                   # Project documentation (this file)
```

## Setup Instructions

### Prerequisites
- Node.js (v16 or higher)
- Python 3.8 or higher
- Git
- MongoDB instance (local or cloud)

### Backend Setup
1. Navigate to the backend directory:
   ```bash
   cd Study_Buddy_College_Project/backend
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   source venv/Scripts/activate   # Windows
   # or
   source venv/bin/activate       # macOS/Linux
   ```
3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure MongoDB connection in `db.py` as needed.
5. Run the Flask backend:
   ```bash
   python app.py
   ```

### Frontend Setup
1. Navigate to the frontend directory:
   ```bash
   cd Study_Buddy_College_Project
   ```
2. Install Node.js dependencies:
   ```bash
   npm install
   ```
3. Start the development server:
   ```bash
   npm run dev
   ```
4. Open the app in your browser at `http://localhost:5173` (or the port shown in the terminal).

## Notes on Large Model Files
- The fine-tuned AI model (~850MB) is excluded from the Git repository due to size constraints.
- To use the quiz generation feature, download the model files separately and place them in:
  ```
  backend/fine_tuned_model1/
  ```
- Ensure the model files include:
  - `model.safetensors`
  - `config.json`
  - `tokenizer.json`
  - Other related files

## Usage
- Use the chat interface to summarize text or upload documents for summarization.
- Teachers can upload study materials and manage profiles.
- Quiz generation is available via the backend API (currently commented out; enable as needed).

## Contributing
Contributions are welcome! Please open issues or pull requests for bug fixes and feature requests.