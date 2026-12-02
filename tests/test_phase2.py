import unittest
from pathlib import Path
from src.profile_extraction import extract_profile
from src.skill_extraction import extract_skills
from src.resume_parser import extract_resume_text
from src.text_preprocessing import tokenize

ROOT = Path(__file__).resolve().parents[1]
class Phase2Tests(unittest.TestCase):
    def test_aliases(self):
        self.assertEqual(extract_skills('C++, C#, Internet of Things, sklearn'), ['c#','c++','iot','scikit-learn'])
    def test_boundaries(self):
        self.assertEqual(extract_skills('JavaScript and a dockerized application'), ['javascript'])
    def test_sections(self):
        p = extract_profile('Education: B.Tech ECE\nProjects\nRobot using ESP32\nInternships\nLab trainee\nCertifications: IoT course\nInterests: Robotics')
        self.assertEqual(p.education, ['B.Tech ECE'])
        self.assertEqual(p.projects, ['Robot using ESP32'])
        self.assertEqual(p.work_experience, ['Lab trainee'])
        self.assertEqual(p.certifications, ['IoT course'])
        self.assertEqual(p.professional_interests, ['Robotics'])
        self.assertIn('esp32', p.technical_skills)
    def test_missing(self):
        self.assertEqual(extract_profile('Python').work_experience, [])
    def test_tokens(self):
        self.assertEqual(tokenize('C++ and C# with Python'), ['c++','c#','python'])
    def test_pdf(self):
        p = extract_profile(extract_resume_text(str(ROOT/'sample_data/sample_resume.pdf')))
        self.assertIn('python', p.technical_skills)
        self.assertTrue(p.education and p.projects and p.certifications)
    def test_invalid(self):
        with self.assertRaises(FileNotFoundError):
            extract_resume_text('missing.pdf')
if __name__ == '__main__':
    unittest.main()
