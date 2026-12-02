"""Content-based ranking: fit on role descriptions, then transform candidate."""
from pathlib import Path
import hashlib
import joblib
import pandas as pd
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from src.text_preprocessing import tokenize
from src.skill_extraction import extract_skills

def make_vectorizer():
    return TfidfVectorizer(tokenizer=tokenize, token_pattern=None, lowercase=False, ngram_range=(1, 2))

def recommend_careers(profile_text, roles_csv, top_n=5, model_path=None):
    if top_n < 1:
        raise ValueError('top_n must be positive')
    path = Path(roles_csv)
    roles = pd.read_csv(path).fillna('')
    if not {'role','description','skills'}.issubset(roles.columns) or roles.empty:
        raise ValueError('Invalid career dataset')
    # Cache is written only; never deserialize untrusted Joblib files.
    vectorizer = make_vectorizer()
    corpus = (roles.description + ' ' + roles.skills.str.replace(';',' ',regex=False)).tolist()
    matrix = vectorizer.fit_transform(corpus)
    if model_path:
        target = Path(model_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({'vectorizer':vectorizer,'role_matrix':matrix,'roles':roles,
                     'dataset_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                     'sklearn_version':sklearn.__version__}, target)
    scores = cosine_similarity(vectorizer.transform([profile_text]), matrix).ravel()
    skills = set(extract_skills(profile_text))
    roles['similarity_score'] = scores
    roles['similarity_percent'] = (scores*100).round(2)
    roles['skill_coverage_percent'] = [round(100*len(skills & set(s.split(';')))/len(set(s.split(';'))),2) if s else 0 for s in roles.skills]
    return roles.sort_values(['similarity_score','skill_coverage_percent','role'],ascending=[False,False,True]).head(top_n)
