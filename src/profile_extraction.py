"""Extract evidence from common resume sections; absent fields remain empty."""
import re
from dataclasses import dataclass, asdict
from src.skill_extraction import extract_skills
from src.text_preprocessing import extract_keywords

HEADINGS = {
    'education': ['education', 'academic qualifications', 'educational qualifications', 'academic background'],
    'technical_skills': ['skills', 'technical skills', 'technical expertise', 'core competencies'],
    'certifications': ['certifications', 'certificates', 'courses and certifications', 'licenses and certifications'],
    'projects': ['projects', 'academic projects', 'personal projects', 'technical projects'],
    'work_experience': ['experience', 'work experience', 'professional experience', 'employment', 'internships', 'internship', 'training'],
    'professional_interests': ['interests', 'professional interests', 'career interests', 'areas of interest'],
    'other': ['summary', 'profile', 'objective', 'career objective', 'achievements', 'languages', 'references', 'contact', 'personal details', 'hobbies', 'awards']
}
LOOKUP = {alias: key for key, aliases in HEADINGS.items() for alias in aliases}

@dataclass
class CandidateProfile:
    education: list[str]
    technical_skills: list[str]
    certifications: list[str]
    projects: list[str]
    work_experience: list[str]
    professional_interests: list[str]
    keywords: list[str]

    def to_dict(self):
        return asdict(self)

    def recommendation_text(self):
        fields = [self.education, self.technical_skills, self.certifications, self.projects, self.work_experience, self.professional_interests]
        return ' '.join(item for field in fields for item in field)

def extract_profile(text: str) -> CandidateProfile:
    sections = {key: [] for key in HEADINGS}
    current = 'other'
    for raw in text.splitlines():
        line = raw.strip().lstrip('•▪●–- ').strip()
        if not line:
            continue
        heading, sep, content = line.partition(':')
        key = LOOKUP.get(heading.strip().casefold())
        if key and (sep or heading == line):
            current = key
            if content.strip():
                sections[current].append(content.strip())
        else:
            sections[current].append(line)
    if not sections['education']:
        degree = re.compile(r'\b(?:b\.?\s?tech|m\.?\s?tech|b\.?\s?e\.|bsc|msc|bca|mca|mba|phd|bachelor|master|diploma)\b', re.I)
        sections['education'] = [line for line in sections['other'] if degree.search(line)]
    profile = CandidateProfile(sections['education'], extract_skills(text), sections['certifications'], sections['projects'], sections['work_experience'], sections['professional_interests'], [])
    profile.keywords = extract_keywords(profile.recommendation_text())
    return profile
