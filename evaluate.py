"""Offline evaluation of frozen, manually labelled synthetic cases."""
import csv
import json
from pathlib import Path
from time import perf_counter
from statistics import mean
from src.profile_extraction import extract_profile
from src.career_recommendation import recommend_careers
from src.job_matching import match_job

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'sample_data/evaluation'
OUT = ROOT / 'reports/evaluation'

def counts(expected, actual):
    e, a = set(expected), set(actual)
    return len(e & a), len(a-e), len(e-a)

def metrics(rows):
    tp, fp, fn = (sum(r[i] for r in rows) for i in range(3))
    p = tp/(tp+fp) if tp+fp else 0
    r = tp/(tp+fn) if tp+fn else 0
    return dict(tp=tp, fp=fp, fn=fn, precision=p, recall=r, f1=2*p*r/(p+r) if p+r else 0)

def write_csv(name, rows):
    with (OUT/name).open('w', newline='', encoding='utf-8') as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cases=json.loads((DATA/'resumes.json').read_text())
    jobs=json.loads((DATA/'jobs.json').read_text())
    profiles={}; skill_rows=[]; ranks=[]; details=[]; timings=[]
    for case in cases:
        start=perf_counter(); p=extract_profile(case['text']); profiles[case['id']]=p
        actual=p.technical_skills; c=counts(case['skills'],actual); skill_rows.append(c)
        rank=None; ranked=[]
        if case['primary_role']:
            ranked=recommend_careers(p.recommendation_text(),ROOT/'sample_data/career_roles.csv',top_n=100).role.tolist()
            rank=ranked.index(case['primary_role'])+1 if case['primary_role'] in ranked else 0
            ranks.append(rank)
        elapsed=(perf_counter()-start)*1000; timings.append(elapsed)
        details.append(dict(id=case['id'],expected_skills=';'.join(case['skills']),actual_skills=';'.join(actual),tp=c[0],fp=c[1],fn=c[2],primary_role=case['primary_role'],rank=rank,top5=';'.join(ranked[:5]),elapsed_ms=round(elapsed,3)))
    gaps=[]; required=[]; jd=[]
    for j in jobs:
        result=match_job(profiles[j['resume_id']],j['text']); actual=result['missing_skills']; req=result['required_skills']
        gaps.append(counts(j['missing'],actual)); required.append(counts(j['required'],req))
        jd.append(dict(id=j['id'],expected_missing=';'.join(j['missing']),actual_missing=';'.join(actual),expected_required=';'.join(j['required']),actual_required=';'.join(req),exact_gap=set(actual)==set(j['missing'])))
    summary=dict(resume_cases=len(cases),ranking_cases=len(ranks),job_cases=len(jobs),skills=metrics(skill_rows),required_skills=metrics(required),missing_skills=metrics(gaps),gap_exact_accuracy=mean(x['exact_gap'] for x in jd),ranking={**{f'top_{k}':mean(0<r<=k for r in ranks) for k in (1,3,5)},'mrr':mean(1/r if r else 0 for r in ranks)},mean_resume_processing_ms=mean(timings))
    write_csv('resume_results.csv',details); write_csv('job_results.csv',jd)
    (OUT/'metrics.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    for name, values in [('extraction', {f'{group} {m}':summary[group][m] for group in ('skills','required_skills','missing_skills') for m in ('precision','recall','f1')}),('ranking',summary['ranking'])]:
        fig,ax=plt.subplots(figsize=(9,4.5)); ax.barh(list(values),list(values.values())); ax.set_xlim(0,1.05); ax.set_xlabel('Score (0–1)'); ax.set_title(name.title()+' — synthetic benchmark'); fig.tight_layout(); fig.savefig(OUT/f'{name}.png',dpi=150); plt.close(fig)

if __name__=='__main__': main()
