"""Localized, dependency-free chart renderers for the 2026 consultation."""
from html import escape as e
LANGS=('en','fr','fa')
COLORS=['#085064','#2f6f3e','#aeb0b3','#ee9521','#a95127']
def tr(lang,*words):return words[LANGS.index(lang)]
def pct(n,d):return f'{100*n/d:.1f}%' if d else '—'
def count(data,*keys):return sum(i['count'] for i in data['items'] if i['label']['en'] in keys)
def label(lang,i):return e(i['label'][lang])
def legend(items,d,lang):
 return '<div class="dc-legend">'+''.join(f'<div><span class="dc-swatch" style="background:{c}"></span><span>{e(l)}</span><bdi>{n} · {pct(n,d)}</bdi></div>' for l,n,c in items)+'</div>'
def stack(items,d,lang):
 return '<div class="dc-stack" aria-hidden="true" dir="ltr">'+''.join(f'<span style="flex:{n};background:{c}" title="{e(l,quote=True)}: {pct(n,d)}">'+(pct(n,d) if d and n/d>=.13 else '')+'</span>' for l,n,c in items if n>0)+'</div>'+legend(items,d,lang)
def donut(items,d,lang,headline,sub):
 if not d:return legend(items,d,lang)
 pos=0; stops=[]
 for l,n,c in items:
  if n:stops.append(f'{c} {100*pos/d:.6f}% {100*(pos+n)/d:.6f}%');pos+=n
 return f'<div class="dc-donut-layout"><div class="dc-donut" aria-hidden="true" style="background:conic-gradient({",".join(stops)})"><div><strong dir="ltr">{headline}</strong><span>{e(sub)}</span></div></div>{legend(items,d,lang)}</div>'
def bars(items,d,lang,color='#085064'):
 return ''.join(f'<div class="dc-bar-row"><div class="dc-bar-label"><span>{label(lang,i)}</span><span class="dc-value" dir="ltr">{i["count"]} · {pct(i["count"],d)}</span></div><div class="dc-track" aria-hidden="true"><div class="dc-fill" style="width:{100*i["count"]/d if d else 0:.4f}%;background:{color}"></div></div></div>' for i in items)
def metric(n,d,lang,text):return f'<div class="dc-card dc-metric"><span class="dc-num" dir="ltr">{pct(n,d)}</span><strong>{e(text)}</strong><div class="dc-note" dir="ltr">{n}/{d}</div></div>'
def details(lang,title,body):return f'<details><summary>{e(title)}</summary>{body}</details>'
def insight(lang,text):return f'<p class="dc-insight"><strong>{tr(lang,"What we learned","Ce que nous retenons","آنچه آموختیم")}: </strong>{e(text)}</p>'
GROUPS=[(('Migration, identity and belonging','Migration, identité et appartenance','مهاجرت، هویت و تعلق'),['Cultural adjustment after migration','Belonging in Québec','Maintaining cultural identity after migration','Social isolation and building community connections']), (('Equality, inclusion and discrimination','Égalité, inclusion et discrimination','برابری، فراگیری و تبعیض'),['Equality and equity','Diversity and inclusion','Discrimination and stereotypes','Racism and racialization']), (('Dialogue and cultural coexistence','Dialogue et coexistence culturelle','گفت‌وگو و همزیستی فرهنگی'),['Freedom of expression and respectful disagreement','Religious diversity and secularism','Inclusion within diaspora and ethnocultural communities']), (('Gender, sexuality and personal boundaries','Genre, sexualité et limites personnelles','جنسیت، گرایش جنسی و مرزهای شخصی'),['Consent and personal boundaries','Gender equality','Sexual orientation and gender identity','Changing gender roles'])]
def visual(lang,q,data):
 d=data['n']; items=data['items']; entries=[(i['label'][lang],i['count'],COLORS[j%len(COLORS)]) for j,i in enumerate(items)]
 if q=='1':return '<div class="dc-grid">'+''.join(metric(i['count'],d,lang,i['label'][lang]) for i in items[:2])+'</div>'+details(lang,tr(lang,'More participant roles','Autres profils','دیگر گروه‌های شرکت‌کننده'),bars(items,d,lang))
 if q=='2':return stack(entries,d,lang)
 if q=='3':
  if 'selection_total' not in data:raise ValueError('Regenerate aggregate JSON with the updated aggregate_consultation.py first.')
  total=data['selection_total']; other=data['other_selections']; entries=[(i['label'][lang],i['count'],['#085064','#c96e14','#2f6f3e','#aeb0b3'][j%4]) for j,i in enumerate(items)]
  if other:entries.append((tr(lang,'Other languages (combined selections)','Autres langues (sélections regroupées)','سایر زبان‌ها (مجموع انتخاب‌ها)'),other,'#aeb0b3'))
  b=data['breadth']; breadth=[(tr(lang,*l),n,c) for l,n,c in zip([('One language','Une langue','یک زبان'),('Two languages','Deux langues','دو زبان'),('Three or more','Trois ou plus','سه زبان یا بیشتر')],b,['#aeb0b3','#085064','#2f6f3e'])]
  return '<h4>'+tr(lang,'Share of all predefined language selections','Part de toutes les sélections de langues prédéfinies','سهم از کل انتخاب‌های زبان‌های از پیش تعیین‌شده')+'</h4>'+stack(entries,total,lang)+f'<p class="dc-note">{total} · '+tr(lang,'language selections (not people). The data table gives percentages of respondents for displayed individual languages.','sélections de langues (et non de personnes). Le tableau présente les pourcentages de répondant·es pour les langues affichées séparément.','انتخاب زبان (نه تعداد افراد). جدول، درصد پاسخ‌دهندگان را برای زبان‌های جداگانه نمایش می‌دهد.')+'</p><h4>'+tr(lang,'Number of languages selected per response','Nombre de langues choisies par réponse','تعداد زبان‌های انتخاب‌شده در هر پاسخ')+'</h4>'+stack(breadth,d,lang)+insight(lang,tr(lang,'Multiple languages were selected by many respondents; consider multilingual communication.','De nombreuses personnes ont choisi plusieurs langues; prévoir une communication multilingue.','بسیاری از پاسخ‌دهندگان چند زبان را انتخاب کردند؛ ارتباطات چندزبانه در نظر گرفته شود.'))
 if q=='4':return '<div class="dc-theme-grid">'+''.join(f'<div class="dc-theme"><h4>{tr(lang,*g)}</h4>{bars([i for i in items if i["label"]["en"] in keys],d,lang,["#085064","#2f6f3e","#c96e14","#537393"][j])}</div>' for j,(g,keys) in enumerate(GROUPS))+'</div><p class="dc-note">'+tr(lang,'Editorial groupings; individual choices are preserved and not added together.','Regroupements éditoriaux; les choix individuels sont conservés et ne sont pas additionnés.','دسته‌بندی موضوعی برای نمایش؛ گزینه‌ها جداگانه حفظ شده و با هم جمع نشده‌اند.')+'</p>'
 if q=='5':
  n=count(data,'Frequently','Sometimes');return f'<span class="dc-num" dir="ltr">{pct(n,d)}</span><p>'+tr(lang,'Experienced or observed misunderstandings sometimes or frequently.','Ont vécu ou observé des malentendus parfois ou fréquemment.','گاهی یا به دفعات سوءتفاهم را تجربه یا مشاهده کرده‌اند.')+'</p>'+stack([(l,n,c) for (l,n,_),c in zip(entries,['#085064','#478995','#adc7cb','#dedede','#999999'])],d,lang)
 if q=='6':return bars(items[:5],d,lang)+details(lang,tr(lang,'Explore all other barriers','Voir les autres obstacles','مشاهده دیگر موانع'),bars(items[5:],d,lang,'#7899a2'))+insight(lang,tr(lang,'Language, social connections and practical access to resources deserve attention alongside cultural differences.','Les langues, les liens sociaux et l’accès pratique aux ressources méritent autant d’attention que les différences culturelles.','زبان، ارتباطات اجتماعی و دسترسی عملی به منابع در کنار تفاوت‌های فرهنگی نیازمند توجه‌اند.'))
 if q=='7':return donut(entries,d,lang,pct(count(data,'Agree','Strongly agree'),d),tr(lang,'Support dialogue','Favorables au dialogue','موافق گفت‌وگو'))
 if q=='8':
  groups=[(tr(lang,'Interested / very interested','Intéressé·es / très intéressé·es','علاقه‌مند / بسیار علاقه‌مند'),count(data,'Interested','Very interested'),'#2f6f3e'),(tr(lang,'Maybe','Peut-être','شاید'),count(data,'Maybe'),'#c96e14'),(tr(lang,'Little or no interest','Peu ou pas intéressé·es','علاقه کم یا بدون علاقه'),count(data,'Not very interested','Not interested'),'#777777')]
  return '<div class="dc-rings">'+''.join(f'<div class="dc-ring-card"><div class="dc-ring" aria-hidden="true" style="background:conic-gradient({c} {100*n/d if d else 0:.4f}%,#e8f0f1 0)"><strong dir="ltr">{pct(n,d)}</strong></div><b>{e(l)}</b><bdi>{n}/{d}</bdi></div>' for l,n,c in groups)+'</div>'+insight(lang,tr(lang,'Interest does not predict actual attendance.','L’intérêt ne prédit pas la participation réelle.','علاقه به معنی حضور قطعی نیست.'))
 if q=='9':return '<div class="dc-grid">'+''.join(metric(i['count'],d,lang,i['label'][lang]) for i in items[:4])+'</div><h4>'+tr(lang,'Other preferred activities','Autres activités préférées','دیگر فعالیت‌های مورد علاقه')+'</h4>'+bars(items[4:],d,lang,'#c96e14')
 if q=='11':
  # Symmetric scale about the midpoint of the unsure segment; empty space makes left and right comparable.
  reverse=list(reversed(entries)); neg=count(data,'Disagree','Strongly disagree'); neu=count(data,'Unsure'); pos=count(data,'Agree','Strongly agree'); extent=max(neg+neu/2,pos+neu/2,1); pad=extent-neg-neu/2; tail=extent-pos-neu/2
  html=f'<div class="dc-diverge-head" dir="ltr"><span>{tr(lang,"Disagreement","Désaccord","مخالفت")}</span><span>{tr(lang,"Uncertainty","Incertitude","عدم اطمینان")}</span><span>{tr(lang,"Agreement","Accord","موافقت")}</span></div><div class="dc-stack dc-diverge" dir="ltr" aria-hidden="true"><span style="flex:{pad};background:transparent"></span>'+''.join(f'<span style="flex:{n};background:{c}"></span>' for l,n,c in reverse if n)+f'<span style="flex:{tail};background:transparent"></span></div>'
  return html+legend(entries,d,lang)+f'<p class="dc-note">{pct(pos,d)} · '+tr(lang,'agreement; the question combines several subjects.','d’accord; la question combine plusieurs sujets.','موافق؛ سؤال چند موضوع را با هم مطرح می‌کند.')+'</p>'
 return bars(items,d,lang)
