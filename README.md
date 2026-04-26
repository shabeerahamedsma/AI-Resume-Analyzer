# AI Resume Analyzer

AI Resume Analyzer is a Python + NLP project with a simple Streamlit frontend.
It lets users upload a PDF resume, extract text, analyze quality, and receive an ATS-style score with improvement tips.

## Features
- Upload resume in PDF format
- Extract text from PDF
- NLP-based analysis:
  - section detection
  - skill extraction
  - keyword matching against target job description
  - formatting and impact checks
- Resume score out of 100 with category breakdown
- Actionable suggestions for improvement

## Tech Stack
- Python 3.10+
- Streamlit (frontend)
- pypdf (PDF text extraction)
- Lightweight NLP (tokenization, keyword overlap, heuristics)

## Project Structure
- `app.py`: Streamlit UI
- `analyzer.py`: NLP and scoring logic
- `requirements.txt`: Dependencies

## Run Locally
1. Create and activate a virtual environment:
   - Windows PowerShell:
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Start the app:
   ```powershell
   streamlit run app.py
   ```
4. Open the local URL shown by Streamlit (usually `http://localhost:8501`).

## How Scoring Works
Score is weighted across:
- Contact details (10)
- Core resume sections (25)
- Skills coverage (25)
- Keyword alignment (20)
- Formatting and impact signals (20)

## Notes
- Text extraction quality depends on the PDF content. Scanned-image PDFs may require OCR before analysis.
- Keyword recommendations are suggestions and should be added only when truthful to your background.
