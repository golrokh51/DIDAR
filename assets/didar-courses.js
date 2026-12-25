/* DIDAR courses — CSV-powered, works on FR / EN / FA course pages.
   Reads /data/courses.csv, only changes existing .svc-topics containers after successful fetch.
   Add a course by adding a row; remove from public view with published=FALSE.
   No dependencies. Compatible with GitHub Pages static hosting. */
(()=>{
  'use strict';
  const CSV_URL='/data/courses.csv';
  const lang=(document.documentElement.lang||'fr').split('-')[0].toLowerCase();
  const locale=['fr','en','fa'].includes(lang)?lang:'fr';
  const statusWords={
    fr:{available:'Déjà proposé',planned:'À venir · selon la demande',paused:'Temporairement indisponible'},
    en:{available:'Currently offered',planned:'Potential offering · interest welcome',paused:'Temporarily unavailable'},
    fa:{available:'در حال ارائه',planned:'برنامه احتمالی · پذیرای ابراز علاقه',paused:'فعلاً در دسترس نیست'}
  };
  // Correct CSV reader: handles quoted commas, escaped quotes, CRLF and multiline cells.
  function parseCSV(text){
    text=String(text||'').replace(/^\uFEFF/,'');
    const rows=[];let row=[],field='',quoted=false;
    for(let i=0;i<text.length;i++){
      const char=text[i];
      if(quoted){
        if(char==='"'&&text[i+1]==='"'){field+='"';i++;}
        else if(char==='"')quoted=false;
        else field+=char;
      }else if(char==='"'&&field===''){quoted=true;}
      else if(char===','){row.push(field);field='';}
      else if(char==='\n'||char==='\r'){
        if(char==='\r'&&text[i+1]==='\n')i++;
        row.push(field);field='';
        if(row.some(cell=>cell!==''))rows.push(row);
        row=[];
      }else{field+=char;}
    }
    if(quoted)throw new Error('Unclosed quoted field in courses.csv');
    if(field!==''||row.length){row.push(field);rows.push(row);}
    if(!rows.length)return [];
    const headings=rows.shift().map(x=>x.trim());
    const expected=['id','slug','published','sort_order','category','status','title_fr','title_en','title_fa','description_fr','description_en','description_fa'];
    if(!expected.every(k=>headings.includes(k)))throw new Error('Missing required CSV columns');
    return rows.filter(r=>r.length===headings.length).map(r=>Object.fromEntries(headings.map((h,i)=>[h,r[i].trim()])));
  }
  function topicCard(item,index){
    const card=document.createElement('article');card.className='svc-topic';
    card.dataset.courseId=item.id;
    if(item.slug)card.dataset.courseSlug=item.slug;
    card.id='course-'+item.id.toLowerCase();
    if(item.status==='available')card.classList.add('svc-topic-current');
    const idx=document.createElement('span');idx.className='svc-topic-index';idx.textContent=String(index+1).padStart(2,'0');card.appendChild(idx);
    const wrapper=document.createElement('div');
    if(statusWords[locale][item.status]){
      const badge=document.createElement('span');badge.className='svc-offering-status';
      badge.textContent=statusWords[locale][item.status];
      wrapper.appendChild(badge);
    }
    const heading=document.createElement('h3');
    heading.textContent=item['title_'+locale]||item.title_fr||item.id;
    const detail=document.createElement('p');
    detail.textContent=item['description_'+locale]||item.description_fr||'';
    wrapper.append(heading,detail);card.appendChild(wrapper);
    return card;
  }
  function findTargets(){
    const out=[];
    document.querySelectorAll('[data-didar-course-category]').forEach(node=>{
      out.push({category:node.dataset.didarCourseCategory,node});
    });
    // Works without editing the existing section markup (as in the uploaded DIDAR files).
    if(!out.length){
      const languages=document.querySelector('#information .svc-topics');
      const coding=document.querySelector('#kids-coding .svc-topics');
      if(languages)out.push({category:'language',node:languages});
      if(coding)out.push({category:'coding',node:coding});
    }
    return out;
  }
  async function updateCourses(){
    const targets=findTargets();
    if(!targets.length)return; // Do not alter unrelated DIDAR pages.
    try{
      const response=await fetch(CSV_URL,{cache:'no-store'});
      if(!response.ok)throw new Error('Cannot load courses.csv: HTTP '+response.status);
      const all=parseCSV(await response.text());
      const valid=all.filter(r=>/^(true|yes|1|oui)$/i.test(r.published)&&['language','coding'].includes(r.category));
      for(const {category,node} of targets){
        const subset=valid.filter(r=>r.category===category).sort((a,b)=>(Number(a.sort_order)||0)-(Number(b.sort_order)||0));
        // Replace only after successfully reading and validating CSV.
        const replacement=document.createDocumentFragment();
        subset.forEach((item,i)=>replacement.appendChild(topicCard(item,i)));
        if(!subset.length){
          const p=document.createElement('p');
          p.textContent={fr:'Aucun cours à afficher pour le moment.',en:'No courses to display at the moment.',fa:'در حال حاضر دوره‌ای برای نمایش وجود ندارد.'}[locale];
          replacement.appendChild(p);
        }
        node.replaceChildren(replacement);
      }
    }catch(err){
      console.error('[DIDAR Courses] Course list could not be loaded:',err);
      const messages={fr:'Impossible de charger les cours pour le moment. Veuillez nous contacter.',en:'Courses could not be loaded right now. Please contact us.',fa:'بارگذاری دوره‌ها ممکن نیست. لطفاً با دیدار تماس بگیرید.'};
      targets.forEach(({node})=>{node.replaceChildren();const p=document.createElement('p');p.textContent=messages[locale];node.appendChild(p);});
    }
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',updateCourses,{once:true});
  else updateCourses();
})();
