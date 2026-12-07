"""Run locally with private Google Forms CSV/TSV. Never commit the source export."""
import csv,json,sys
from pathlib import Path
from datetime import datetime
from collections import Counter
from consultation_content import OPTIONS,QUESTIONS
ROOT=Path(__file__).resolve().parents[1]
def main():
    if len(sys.argv)!=2: raise SystemExit('Usage: python3 scripts/aggregate_consultation.py /private/export.tsv')
    source=Path(sys.argv[1]).resolve()
    if ROOT in source.parents: raise SystemExit('Keep the private export outside the repository.')
    with source.open(encoding='utf-8-sig',newline='') as f:
        sample=f.read(10000); f.seek(0)
        dialect=csv.Sniffer().sniff(sample,delimiters=',\t')
        header,*rows=csv.reader(f,dialect)
    if len(header)!=13 or any(len(r)!=13 for r in rows): raise SystemExit('Expected original 13-column form export; verify column order.')
    if any(not header[i].lstrip().startswith(f'{i}.') for i in range(1,13)): raise SystemExit('Question order changed; review mappings.')
    rows=[r for r in rows if any(x.strip() for x in r)]
    dates=[datetime.strptime(r[0].strip(),'%m/%d/%Y %H:%M:%S').date() for r in rows]
    data={'id':'2026-belonging','total':len(rows),'start':str(min(dates)),'end':str(max(dates)),'questions':{},'written':{str(i):sum(bool(r[i].strip()) for r in rows) for i in (10,12)}}
    for i,opts in OPTIONS.items():
        valid=[r[i] for r in rows if r[i].strip()]; counts=Counter()
        for val in valid:
            # Count each predefined option at most once per respondent. Free-text options are never exported.
            parts=val.split(', ') if i in (1,3,4,6,9) else [val]
            counts.update(set(p.split('/')[0].strip() for p in parts))
        items=[]
        for en,fr,fa in opts:
            n=counts[en]
            if i in (1,2,3) and n<5: continue
            if i==2 and en.startswith(('۱','۴')): en={'۱ تا ۳ سال':'1–3 years','۴ تا ۷ سال':'4–7 years'}[en]
            items.append({'label':{'en':en,'fr':fr,'fa':fa},'count':n})
        if i in (1,3,4,6,9): items.sort(key=lambda x:-x['count'])
        data['questions'][str(i)]={'title':dict(zip(('en','fr','fa'),QUESTIONS[i])),'n':len(valid),'multiple':i in (1,3,4,6,9),'items':items,'small_categories_omitted':i in (1,2,3)}
    # Combine small residence categories; keep non-disclosure separate.
    q2=data['questions']['2']
    residence=Counter(r[2].split('/')[0].strip() for r in rows if r[2].strip())
    q2['items']=[{'label':dict(zip(('en','fr','fa'),labels)),'count':n} for labels,n in [
        (('Less than 4 years','Moins de 4 ans','کمتر از ۴ سال'),residence['Less than 1 year']+residence['۱ تا ۳ سال']),
        (('4–7 years','4 à 7 ans','۴ تا ۷ سال'),residence['۴ تا ۷ سال']),
        (('More than 7 years','Plus de 7 ans','بیش از ۷ سال'),residence['More than 7 years']),
        (('Not disclosed / other','Non précisé / autre','اعلام نشده / سایر'),q2['n']-sum(residence[k] for k in ('Less than 1 year','۱ تا ۳ سال','۴ تا ۷ سال','More than 7 years')))] if n]
    q2['small_categories_omitted']=False
    # All predefined language choices, counting each choice once per response.
    langkeys={x[0] for x in OPTIONS[3]}
    selections=[set(p.split('/')[0].strip() for p in r[3].split(', ')) & langkeys for r in rows if r[3].strip()]
    q3=data['questions']['3']; total_choices=sum(map(len,selections))
    q3['selection_total']=total_choices
    q3['other_selections']=total_choices-sum(x['count'] for x in q3['items'])
    q3['breadth']=[sum(len(x)==1 for x in selections),sum(len(x)==2 for x in selections),sum(len(x)>=3 for x in selections)]
    out=ROOT/'data/consultations/2026-belonging.json';out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); print(f'Wrote {out}; {len(rows)} submissions. Review consent and output before publication.')
if __name__=='__main__':main()
