import os
import uuid
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from db import get_db_connection
import PyPDF2

from analyzer import calculate_match

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {'txt', 'pdf'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Ensure the upload folder exists immediately when the app starts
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
            # Fetch all resumes sorted by the highest match score
            cursor.execute("SELECT unique_id, original_filename, match_score FROM uploaded_resumes ORDER BY match_score DESC")
            resumes = cursor.fetchall()
            
            # Calculate metrics if the database is not empty
            if resumes:
                metrics['total'] = len(resumes)
                # Ensure we only calculate scores that are not NULL
                scores = [row[2] for row in resumes if row[2] is not None]
                if scores:
                    metrics['avg_score'] = round(sum(scores) / len(scores), 2)
                    metrics['top_score'] = max(scores)
        except Exception as e:
            print(f"Database error: {e}")
        finally:
            cursor.close()
            db_connection.close()

    # Pass the database array and the metrics dictionary to the HTML template
    return render_template("dashboard.html", resumes=resumes, metrics=metrics)

@app.route("/resume", methods=["GET", "POST"])
def ResumeAnalyzer():
    if request.method == "POST":
        resume = request.files.get("file1")
        job_description = request.form.get("text")

        # Check if a file was uploaded and if it has a valid extension
        if resume and allowed_file(resume.filename):
            unique_id = str(uuid.uuid4())
            filename = secure_filename(resume.filename)
            extension = os.path.splitext(filename)[1]
            unique_filename = unique_id + extension
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], unique_filename)

            # 1. Save the file (The folder now definitely exists)
            resume.save(filepath)

            # 2. Extract the text and calculate the match
            extracted_resume_text = extract_text_from_pdf(filepath)
            
            if extracted_resume_text and job_description:
                match_score, missing_keys = calculate_match(extracted_resume_text, job_description)
                print(f"Match Score: {match_score}%")
                print(f"Missing Keywords: {missing_keys}")


            # 3. Database Insertion (Updated)
            db_connection = get_db_connection()
            if db_connection:
                try:
                    cursor = db_connection.cursor()
                    # Updated query to include match_score
                    sql_query = """
                        INSERT INTO uploaded_resumes
                        (unique_id, original_filename, file_path, match_score) 
                        VALUES (%s, %s, %s, %s)
                    """
                    # Pass the match_score variable we generated in step 2
                    values = (unique_id, filename, filepath, match_score)
                    cursor.execute(sql_query, values)
                    db_connection.commit()
                    print(f"Successfully inserted {filename} with score {match_score}% into database.")
                except Exception as e:
                    print(f"Database execution error: {e}")
                finally:
                    cursor.close()
                    db_connection.close()

            # 4. Save Job Description
            if job_description:
                job_description = job_description.strip()
                text_filename = unique_id + ".txt"
                text_path = os.path.join(app.config["UPLOAD_FOLDER"], text_filename)
                with open(text_path, "w", encoding="utf-8") as file:
                    file.write(job_description)
                print("Saved Job Description:", text_path)

    # Pass the results back to the webpage
            return render_template("resume.html", score=match_score, missing_keywords=missing_keys)

    # If it's a GET request (user just opening the page), render it normally without variables
    return render_template("resume.html")

@app.route("/contact")
def Contact():
    return render_template("contact.html")

# This is the crucial block that was missing to keep the server running
if __name__ == "__main__":
    app.run(debug=True)