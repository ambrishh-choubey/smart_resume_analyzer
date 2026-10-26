import os
import uuid
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from db import get_db_connection
import PyPDF2

# IMPORT UPDATED HERE
from analyzer import calculate_match, extract_candidate_info

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {'txt', 'pdf'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_pdf(file_path):
    text = ""
    try:
        with open(file_path, "rb") as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
        return text
    except Exception as e:
        print(f"Error in reading pdf: {e}")
        return None

@app.route("/")
def Home():
    return render_template("index.html")

@app.route("/dashboard")
def Dashboard():
    db_connection = get_db_connection()
    metrics = {'total': 0, 'avg_score': 0, 'top_score': 0}
    resumes = []
    
    if db_connection:
        try:
            cursor = db_connection.cursor()
            cursor.execute("SELECT unique_id, original_filename, match_score FROM uploaded_resumes ORDER BY match_score DESC")
            resumes = cursor.fetchall()
            
            if resumes:
                metrics['total'] = len(resumes)
                scores = [row[2] for row in resumes if row[2] is not None]
                if scores:
                    metrics['avg_score'] = round(sum(scores) / len(scores), 2)
                    metrics['top_score'] = max(scores)
        except Exception as e:
            print(f"Database error: {e}")
        finally:
            cursor.close()
            db_connection.close()

    return render_template("dashboard.html", resumes=resumes, metrics=metrics)

@app.route("/resume", methods=["GET", "POST"])
def ResumeAnalyzer():
    if request.method == "POST":
        resume = request.files.get("file1")
        job_description = request.form.get("text")

        if resume and allowed_file(resume.filename):
            unique_id = str(uuid.uuid4())
            filename = secure_filename(resume.filename)
            extension = os.path.splitext(filename)[1]
            unique_filename = unique_id + extension
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], unique_filename)

            resume.save(filepath)
            extracted_resume_text = extract_text_from_pdf(filepath)
            
            match_score = 0
            missing_keys = []
            candidate_info = {}

            if extracted_resume_text and job_description:
                match_score, missing_keys = calculate_match(extracted_resume_text, job_description)
                # NEW EXTRACTION CALL
                candidate_info = extract_candidate_info(extracted_resume_text)
                
                print(f"Match Score: {match_score}%")
                print(f"Candidate Info: {candidate_info}")

            db_connection = get_db_connection()
            if db_connection:
                try:
                    cursor = db_connection.cursor()
                    # SQL QUERY UPDATED FOR NEW COLUMNS
                    sql_query = """
                        INSERT INTO uploaded_resumes
                        (unique_id, original_filename, file_path, match_score, candidate_name, email, phone, experience_years) 
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """
                    values = (
                        unique_id, 
                        filename, 
                        filepath, 
                        match_score,
                        candidate_info.get("name"),
                        candidate_info.get("email"),
                        candidate_info.get("phone"),
                        candidate_info.get("experience")
                    )
                    cursor.execute(sql_query, values)
                    db_connection.commit()
                except Exception as e:
                    print(f"Database execution error: {e}")
                finally:
                    cursor.close()
                    db_connection.close()

            if job_description:
                job_description = job_description.strip()
                text_filename = unique_id + ".txt"
                text_path = os.path.join(app.config["UPLOAD_FOLDER"], text_filename)
                with open(text_path, "w", encoding="utf-8") as file:
                    file.write(job_description)

            return render_template("resume.html", score=match_score, missing_keywords=missing_keys, info=candidate_info)

    return render_template("resume.html")

@app.route("/contact")
def Contact():
    return render_template("contact.html")

if __name__ == "__main__":
    app.run(debug=True)