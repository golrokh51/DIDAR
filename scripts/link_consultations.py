"""Add a localized consultation cross-link to existing pages without replacing them."""
from pathlib import Path
import re,sys
ROOT=Path(__file__).resolve().parents[1]
COPY={
'fr':('Consultations communautaires','Découvrez les résultats de nos consultations et les pistes d’action proposées.','Explorer les consultations'),
'en':('Community Consultations','Explore what our community told us and the proposed directions for action.','Explore consultations'),
'fa':('نظرسنجی‌ها و مشورت‌های اجتماعی','نتایج نظرسنجی‌های جامعه و پیشنهادهای حاصل از آن‌ها را ببینید.','مشاهده نظرسنجی‌ها')}
TARGETS=[('fr','community-voices/index.html'),('en','en/community-voices/index.html'),('fa','fa/community-voices/index.html'),('en','en/reports/index.html')]
def main():
 apply='--apply' in sys.argv
 for lang,rel in TARGETS:
  p=ROOT/rel
  if not p.is_file():print(f'SKIP missing: {rel}');continue
  text=p.read_text(encoding='utf-8'); href=('' if lang=='fr' else '/'+lang)+'/community-voices/consultations/'
  if 'id="didar-consultation-link"' in text:print(f'Already linked: {rel}');continue
  end=list(re.finditer(r'</main\s*>',text,re.I)); head=list(re.finditer(r'</head\s*>',text,re.I))
  if len(end)!=1 or len(head)!=1:print(f'SKIP unexpected structure: {rel}');continue
  title,desc,label=COPY[lang]; block=f'\n    <!-- DIDAR consultation directory -->\n    <section class="dc-main dc-cta" id="didar-consultation-link"><div class="container"><div class="dc-card"><h2>{title}</h2><p>{desc}</p><a href="{href}">{label} →</a></div></div></section>\n  '
  updated=text[:end[0].start()]+block+text[end[0].start():]
  if '/assets/consultations.css' not in updated:updated=re.sub(r'</head\s*>','  <link rel="stylesheet" href="/assets/consultations.css">\n</head>',updated,count=1,flags=re.I)
  print(('UPDATE' if apply else 'WOULD UPDATE')+f': {rel}')
  if apply:p.write_text(updated,encoding='utf-8')
 if not apply:print('Dry run only; add --apply to write changes.')
if __name__=='__main__':main()
