import os
import glob
import json
from pathlib import Path
from pypdf import PdfReader
from docx import Document

BASE_DIR = Path(__file__).resolve().parent
PROFILE_JSON = BASE_DIR / "user_profile.json"

def extract_pdf_text(filepath):
    try:
        reader = PdfReader(str(filepath))
        text = ""
        for page in reader.pages:
            t = page.extract_text()
            if t:
                text += t + "\n"
        return text
    except Exception as e:
        print(f"Error reading PDF {filepath}: {e}")
        return ""

def extract_docx_text(filepath):
    try:
        doc = Document(str(filepath))
        text = []
        for p in doc.paragraphs:
            if p.text.strip():
                text.append(p.text.strip())
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text.append(cell.text.strip())
        return "\n".join(text)
    except Exception as e:
        print(f"Error reading DOCX {filepath}: {e}")
        return ""

def build_profile():
    print("[ProfileBuilder] Extracting user resume, sample cover letters, and interview scenarios...")
    
    # 1. Resume
    resume_dir = BASE_DIR / "Resume"
    resume_text = ""
    for pdf in resume_dir.glob("*.pdf"):
        txt = extract_pdf_text(pdf)
        if txt:
            resume_text += f"--- {pdf.name} ---\n{txt}\n"
            
    # 2. Cover Letter Samples
    cl_dir = BASE_DIR / "Cover Letters"
    sample_cl_texts = []
    for pdf in cl_dir.glob("*.pdf"):
        txt = extract_pdf_text(pdf)
        if txt:
            sample_cl_texts.append({
                "filename": pdf.name,
                "text": txt
            })
            
    # 3. Interview Scenarios & Q&A
    scenarios_dir = BASE_DIR / "Scenarios and Questions for Interview"
    scenarios_text = ""
    for doc_file in scenarios_dir.glob("*.docx"):
        txt = extract_docx_text(doc_file)
        if txt:
            scenarios_text += f"--- {doc_file.name} ---\n{txt}\n"
            
    profile_data = {
        "name": "Shane Bacchus",
        "email": "sbacchus91@gmail.com",
        "resume_text": resume_text,
        "scenarios_text": scenarios_text,
        "cover_letter_samples": sample_cl_texts,
        "sample_count": len(sample_cl_texts)
    }
    
    with open(PROFILE_JSON, "w", encoding="utf-8") as f:
        json.dump(profile_data, f, indent=2, ensure_ascii=False)
        
    print(f"[ProfileBuilder] Profile saved to user_profile.json! Loaded resume, {len(sample_cl_texts)} cover letters, and interview scenarios.")
    return profile_data

def get_profile():
    if PROFILE_JSON.exists():
        try:
            with open(PROFILE_JSON, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"Error reading user_profile.json: {e}")
    return build_profile()

if __name__ == "__main__":
    build_profile()
