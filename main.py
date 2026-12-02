"""Phase 4 terminal entry point."""
from pathlib import Path
import argparse
import json
import sys
from src.resume_parser import extract_resume_text
from src.profile_extraction import extract_profile
from src.career_recommendation import recommend_careers
from src.job_matching import read_job, match_job
ROOT=Path(__file__).resolve().parent

def main():
    parser=argparse.ArgumentParser(description='Resume intelligence and career guidance CLI')
    parser.add_argument('--resume',required=True)
    parser.add_argument('--top',type=int,default=5)
    parser.add_argument('--json',action='store_true',help='Print structured JSON')
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--job',help='TXT job description')
    group.add_argument('--job-input',action='store_true',help='Paste job description; finish with END')
    parser.add_argument('--export',action='store_true',help='Save personal analysis locally')
    parser.add_argument('--save-model',action='store_true',help='Save fitted role-only TF-IDF model')
    parser.add_argument('--interactive',action='store_true',help='Open optional Gemini AI menu')
    args=parser.parse_args()
    if args.json and args.interactive: parser.error('--json and --interactive cannot be combined')
    if args.top<1: parser.error('--top must be positive')
    try:
        profile=extract_profile(extract_resume_text(args.resume))
        results=recommend_careers(profile.recommendation_text(),ROOT/'sample_data/career_roles.csv',args.top,ROOT/'models/career_model.joblib' if args.save_model else None)
        cols=['role','similarity_percent','skill_coverage_percent']
        report={'profile':profile.to_dict(),'career_recommendations':results[cols].to_dict('records')}
        if args.job or args.job_input:
            if args.job: text=read_job(args.job)
            else:
                print('Paste job description. Enter END on its own line to finish.',file=sys.stderr)
                lines=[]
                while True:
                    try: line=input()
                    except EOFError: break
                    if line.strip()=='END': break
                    lines.append(line)
                text='\n'.join(lines)
            report['job_matching']=match_job(profile,text)
        if args.json: print(json.dumps(report if args.job or args.job_input else profile.to_dict(),indent=2,ensure_ascii=True))
        else:
            print('\n===== EXTRACTED CANDIDATE PROFILE =====')
            for field,values in profile.to_dict().items():
                print(f'\n{field.replace("_"," ").title()}:')
                for value in values or ['Not identified']: print(f'  - {value}')
            print('\n===== CAREER RECOMMENDATIONS =====')
            print(results[cols].to_string(index=False))
            if 'job_matching' in report:
                print('\n===== JOB MATCHING AND SKILL-GAP REPORT =====')
                for key,value in report['job_matching'].items():
                    print(f'{key.replace("_"," ").title()}: {", ".join(value) or "None" if isinstance(value,list) else value if value is not None else "Not available"}')
        if args.export:
            target=ROOT/'reports/generated/analysis.json';target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text(json.dumps(report,indent=2,ensure_ascii=True),encoding='utf-8')
            print(f'Private report saved: {target}',file=sys.stderr)
        if args.interactive:
            from src.chatbot import interactive
            interactive(report)
        return 0
    except (OSError,ValueError,RuntimeError) as exc:
        print(f'Error: {exc}',file=sys.stderr);return 1
    except (KeyboardInterrupt, EOFError):
        print('Cancelled.',file=sys.stderr);return 130
if __name__=='__main__': sys.exit(main())
