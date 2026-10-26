import re
import nltk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

# Download required NLTK data dictionaries (runs silently in the background)
nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True)

def clean_text(text):
    text = re.sub(r'[^a-zA-Z0-9\s]', '', text)
    return text.lower()

def extract_meaningful_keywords(text):
    tokens = word_tokenize(text)
    tagged_words = nltk.pos_tag(tokens)
    stop_words = set(stopwords.words('english'))
    
    meaningful_words = set()
    for word, tag in tagged_words:
        is_noun = tag.startswith('NN')
        is_not_filler = word not in stop_words
        is_valid_length = len(word) > 2
        
        if is_noun and is_not_filler and is_valid_length:
            meaningful_words.add(word)
            
    return meaningful_words

def calculate_match(resume_text, jd_text):
    clean_resume = clean_text(resume_text)
    clean_jd = clean_text(jd_text)

    vectorizer = TfidfVectorizer(stop_words='english')
    vectors = vectorizer.fit_transform([clean_jd, clean_resume])
    similarity = cosine_similarity(vectors[0:1], vectors[1:2])
    match_percentage = round(similarity[0][0] * 100, 2)

    jd_keywords = extract_meaningful_keywords(clean_jd)
    resume_keywords = extract_meaningful_keywords(clean_resume)
    missing_words = list(jd_keywords - resume_keywords)
    
    return match_percentage, missing_words[:10]

def extract_candidate_info(resume_text):
    info = {
        "name": None,
        "email": None,
        "phone": None,
        "experience": None
    }
    
    # Extract Email
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    email_match = re.search(email_pattern, resume_text)
    if email_match:
        info["email"] = email_match.group(0)

    # Extract Phone Number
    phone_pattern = r'\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b'
    phone_match = re.search(phone_pattern, resume_text)
    if phone_match:
        info["phone"] = phone_match.group(0)

    # Extract Years of Experience
    exp_pattern = r'(\d+)(?:\+?|\s*(?:to|-)\s*\d+)?\s*(?:years?|yrs?)\s*(?:of)?\s*experience'
    exp_match = re.search(exp_pattern, resume_text, re.IGNORECASE)
    if exp_match:
        info["experience"] = exp_match.group(1)
        
    # Extract Name (Grabs the first non-empty line)
    lines = [line.strip() for line in resume_text.split('\n') if line.strip()]
    if lines:
        info["name"] = lines[0][:50] 

    return info