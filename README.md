# AI-Powered Career Guidance and Resume Intelligence System

**InternsElite Internship Project | Tushar Gulbake**

A terminal-based Python application for PDF resume analysis, structured profile extraction, career ranking, job-description matching, skill-gap analysis and optional Gemini career guidance.

## GitHub repository

[Source code repository](https://github.com/Tushar8255/-AI-powered-Career-Guidance-and-Resume-Intelligence-System) | [Main program](main.py) | [Python modules](src/)

```powershell
git clone https://github.com/Tushar8255/-AI-powered-Career-Guidance-and-Resume-Intelligence-System.git
cd ./-AI-powered-Career-Guidance-and-Resume-Intelligence-System
```

## Installation (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Usage

```powershell
python main.py --resume sample_data/sample_resume.pdf
python main.py --resume sample_data/sample_resume.pdf --job sample_data/job_descriptions/data_analyst.txt
python main.py --resume sample_data/sample_resume.pdf --job-input
python main.py --resume sample_data/sample_resume.pdf --json
python main.py --resume sample_data/sample_resume.pdf --export --save-model
```

For manual job input, finish with END on its own line. Use Required skills and Preferred headings. Exported personal data stays in reports/generated; the optional role-only model is regenerated locally.

## Optional AI assistant

Copy `.env.example` to `.env` and enter your own Gemini API key privately. Select a model available to your account. Never commit credentials.

```powershell
Copy-Item .env.example .env
python main.py --resume sample_data/sample_resume.pdf --job sample_data/job_descriptions/data_analyst.txt --interactive
```

After consent, choose resume improvements, summary, project rewrites, roadmap, skill recommendations or chatbot. Use /back to return, /clear to reset chat and 0 to exit. Local analysis works without an API key.

## Key features

- PDF resume parsing and structured profile extraction
- Technical skill identification and career recommendations
- Job-description matching and required/preferred skill-gap analysis
- Optional Gemini-powered resume feedback, summaries, project rewrites and learning roadmaps
- Contextual career chatbot and offline performance evaluation

## Architecture

PDF extraction (PyMuPDF) → NLP and structured profile (NLTK, regex) → TF-IDF unigram/bigram and cosine ranking (scikit-learn) → job matching and skill gaps → optional Gemini assistant. Career ranking uses 46 hand-authored roles. No supervised training is performed.

## Evaluation

```powershell
python evaluate.py
python -m unittest discover -s tests -v
```

The included user-run synthetic evaluation contains 23 resume excerpts, 20 ranking cases and 8 job cases. Skill precision 94.64%, recall 96.36%, F1 95.50%; career top-1 90%, top-3/top-5 100%, MRR 0.95; required-skill F1 95.24%; missing-skill F1 100%. These are small in-domain benchmark results, not real-world hiring accuracy. See [evaluation results and methodology](reports/evaluation/README.md) for details. The packaged version previously passed 29 automated tests; rerun the tests after cloning to verify your installation.

### Skill extraction evaluation

![Extraction evaluation](reports/evaluation/extraction.png)

### Career recommendation evaluation

![Ranking evaluation](reports/evaluation/ranking.png)

## Project structure

- main.py: CLI entry point
- src/: parsing, NLP, ranking, job matching and AI modules
- sample_data/: fictional resume, job descriptions, role dataset and evaluation labels
- tests/: automated tests
- evaluate.py: offline evaluation
- reports/: internship report, sample outputs and evaluation results
- models/: generated model documentation

## Internship report

[Download the project report (PDF)](reports/Internship_Project_Report_Tushar_Gulbake.pdf)
## Project Demonstration

Watch the demonstration of the AI-Powered Career Guidance and Resume Intelligence System.

[▶ Watch Project Demo on YouTube](https://youtu.be/ABidMfHMTIk)

## Privacy and limitations

Use fictional or authorized resumes. AI features send selected profile data and questions to Gemini after consent; basic redaction is not full anonymization. Review generated text for unsupported claims. Image-only PDFs require OCR not included here. Dictionary extraction may miss unknown skills and negation. Similarity scores are not hiring probabilities. API availability and quota vary. Do not publish private resumes, exports, credentials or personal report details without authorization.
