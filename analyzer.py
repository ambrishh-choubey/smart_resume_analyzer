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
    # Break text into individual words and tag their parts of speech
    tokens = word_tokenize(text)
    tagged_words = nltk.pos_tag(tokens)
    
    # Load standard English filler words (stop words)
    stop_words = set(stopwords.words('english'))
    
    meaningful_words = set()
    for word, tag in tagged_words:
        # NN, NNS, NNP, NNPS are NLTK codes for Nouns (Singular, Plural, Proper)
        is_noun = tag.startswith('NN')
        is_not_filler = word not in stop_words
        is_valid_length = len(word) > 2
        
        if is_noun and is_not_filler and is_valid_length:
            meaningful_words.add(word)
            
    return meaningful_words

def calculate_match(resume_text, jd_text):
    clean_resume = clean_text(resume_text)
    clean_jd = clean_text(jd_text)

    # 1. Calculate TF-IDF Cosine Similarity for the overall match score
    vectorizer = TfidfVectorizer(stop_words='english')
    vectors = vectorizer.fit_transform([clean_jd, clean_resume])
    similarity = cosine_similarity(vectors[0:1], vectors[1:2])
    match_percentage = round(similarity[0][0] * 100, 2)

    # 2. Extract strictly meaningful noun-based keywords for comparison
    jd_keywords = extract_meaningful_keywords(clean_jd)
    resume_keywords = extract_meaningful_keywords(clean_resume)
    
    # Find words that are in the JD but missing from the Resume
    missing_words = list(jd_keywords - resume_keywords)
    
    return match_percentage, missing_words[:10]