import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from src.profile_extraction import extract_profile
from src.job_matching import match_job,read_job
from src.career_recommendation import recommend_careers
ROOT=Path(__file__).resolve().parents[1]
class Phase3Tests(unittest.TestCase):
    def test_required_preferred(self):
        r=match_job(extract_profile('Skills: Python, SQL'),'Required skills: Python, SQL, Excel\nPreferred: Tableau')
        self.assertEqual(r['missing_skills'],['excel']);self.assertEqual(r['skill_coverage_percent'],66.67);self.assertEqual(r['missing_preferred_skills'],['tableau'])
    def test_no_skills(self):
        self.assertIsNone(match_job(extract_profile('Python'),'Welcome aboard')['skill_coverage_percent'])
    def test_empty(self):
        with self.assertRaises(ValueError): match_job(extract_profile('Python'),' ')
    def test_inferred(self):
        self.assertTrue(match_job(extract_profile('Python'),'Use Python and SQL')['requirements_inferred'])
    def test_ranking(self):
        r=recommend_careers('ESP32 Arduino IoT MQTT sensors Python',ROOT/'sample_data/career_roles.csv')
        self.assertEqual(r.iloc[0].role,'IoT Developer');self.assertTrue(r.similarity_score.between(0,1.000001).all())
    def test_save(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'model.joblib';recommend_careers('Python',ROOT/'sample_data/career_roles.csv',model_path=p);self.assertTrue(p.is_file())
    def test_read(self):
        self.assertIn('SQL',read_job(ROOT/'sample_data/job_descriptions/data_analyst.txt'))
