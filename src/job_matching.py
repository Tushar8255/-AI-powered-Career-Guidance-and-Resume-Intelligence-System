"""Compare explicit required skills separately from preferred skills."""
import re
from pathlib import Path
from sklearn.metrics.pairwise import cosine_similarity
from src.career_recommendation import make_vectorizer
from src.skill_extraction import extract_skills

def read_job(path):
    p=Path(path).expanduser()
    if p.suffix.lower() != '.txt' or p.stat().st_size > 1024*1024:
        raise ValueError('Provide a TXT job description of at most 1 MB')
    return p.read_text(encoding='utf-8-sig')

def match_job(profile, text):
    if not text.strip():
        raise ValueError('Job description is empty')
    sections={'required':[], 'preferred':[], 'other':[]}
    current='other'
    title='Unspecified role'
    for line in text.splitlines():
        head, sep, body=line.partition(':')
        key=head.strip().lower()
        if sep and key in ('job title','title','role'):
            title=body.strip(); current='other'; continue
        if sep:
            current = 'required' if key in ('required skills','requirements','mandatory skills','required qualifications') else 'preferred' if key in ('preferred','preferred skills','nice to have') else 'other'
            line=body
        sections[current].append(line)
    required=set(extract_skills(' '.join(sections['required'])))
    preferred=set(extract_skills(' '.join(sections['preferred'])))
    inferred=not bool(sections['required'])
    if inferred:
        required=set(extract_skills(' '.join(sections['other']))) - preferred
    candidate=set(profile.technical_skills)
    try:
        matrix=make_vectorizer().fit_transform([profile.recommendation_text(),text])
        similarity=round(float(cosine_similarity(matrix[0:1],matrix[1:2])[0,0])*100,2)
    except ValueError:
        similarity=0.0
    missing=sorted(required-candidate)
    return {'target_role':title,'cosine_similarity_percent':similarity,'required_skills':sorted(required),
            'matching_skills':sorted(required & candidate),'missing_skills':missing,
            'preferred_skills':sorted(preferred),'missing_preferred_skills':sorted(preferred-candidate),
            'skill_coverage_percent':round(100*len(required & candidate)/len(required),2) if required else None,
            'requirements_inferred':inferred,'learning_suggestions':[f'Learn {s} and demonstrate it in a small practical project.' for s in missing]}
