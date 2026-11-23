#!/usr/bin/env python3
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
preview=Path('/mnt/data/MinuteMind_Playable_Preview.html')
questions=json.loads((root/'app/src/main/assets/questions.json').read_text(encoding='utf-8'))
s=preview.read_text(encoding='utf-8')
start=s.index('<script id="question-data" type="application/json">')
end=s.index('</script>',start)
js=json.dumps(questions,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
s=s[:start]+'<script id="question-data" type="application/json">'+js+s[end:]
s=s.replace("source:'MinuteMind original'", "source:q.editorialStatus==='unreviewed'?'MinuteMind generated question · review pending':'MinuteMind starter question'")
a=s.index('async function start(mode,topic=null)')
b=s.index('function renderQuestion()',a)
s=s[:a]+'''async function start(mode,topic=null){
 if(mode==='Daily'&&stats.daily===today())return;
 clearInterval(interval);
 state.screen='loading'; state.mode=mode; state.topic=topic; state.idx=0;
 state.answers=[]; state.selected=null; state.score=0; state.seconds=60;
 set('<div style="display:grid;place-items:center;min-height:75vh;color:var(--muted)"><div>✦ &nbsp;Preparing your next challenge…</div></div>');
 const prior=storage.get('seen_v2',[]), seen=new Set(Array.isArray(prior)?prior:[]);
 const visible=base.filter(q=>!topic||q.category===topic);
 const available=visible.filter(q=>!seen.has(q.id));
 let current=(mode==='Daily'?shuffle(available,todaysSeed()):shuffle(available)).slice(0,10).map(mapQ);
 if(current.length<10 && mode!=='Daily'){
   const remote=await onlineQuestions(topic);
   for(const q of remote){
     if(current.length>=10)break;
     if(!seen.has(q.id) && !current.some(x=>x.id===q.id))current.push(q);
   }
 }
 if(current.length<10){
   // Every local question in the selected topic is exhausted: start a new
   // shuffled cycle, without repeating any ID *within* this round.
   for(const q of visible)seen.delete(q.id);
   const eligible=visible.filter(q=>!current.some(x=>x.id===q.id));
   const fallback=mode==='Daily'?shuffle(eligible,todaysSeed()+37):shuffle(eligible);
   for(const q of fallback.slice(0,10-current.length))current.push(mapQ(q));
 }
 if(!current.length){set('<p>Unable to load questions.</p><button class="action" onclick="home()">Back home</button>');return}
 // Reserve questions before the first answer; leaving/relaunching won't re-roll
 // already served question IDs. History is retained for all 8,000 offline items.
 for(const q of current)seen.add(q.id);
 const external=[...seen].filter(x=>x.startsWith('otdb-'));
 if(external.length>10000)for(const id of external.slice(0,external.length-8000))seen.delete(id);
 storage.set('seen_v2',[...seen]);
 current=shuffle(current);
 state.round=current; state.answers=Array(current.length).fill(null);
 state.screen='quiz'; renderQuestion();
 if(mode==='Quick'){
   clearInterval(interval);
   interval=setInterval(()=>{
     if(state.screen!=='quiz'){clearInterval(interval);return}
     if(state.selected===null){
       state.seconds--;
       if(state.seconds<=0){finish();return}
       const label=$('#seconds');
       if(label){label.textContent=state.seconds+'s';if(state.seconds<=15)label.style.color='var(--pink)'}
     }
   },1000);
 }
}
''' +s[b:]
s=s.replace("const seen=storage.get('seen',[]);storage.set('seen',[...new Set([...seen,...state.round.map(q=>q.id)])].slice(-2500));","")
s=s.replace('Free to play • Fresh questions online • Play offline','8,000 offline questions • Play without sign-in')
s=s.replace('This preview includes 120 original questions. Progress is stored locally in your browser when storage is available.',
'''This development preview contains 8,000 offline items (1,000 in each category), including original starters and automatically generated questions/challenges that need editorial fact-checking and variety improvements. Previously served questions are tracked on this browser until each offline category pool is exhausted, assuming local storage is enabled.''')
s=s.replace('Online content is community contributed; factual review is recommended before commercial release.',
            'Both generated and online content require editorial review before commercial release.')
# Stable short identifiers for online questions (cannot store whole sentences as IDs)
s=s.replace("const text=decode(q.question),correct=decode(q.correct_answer);return{id:'otdb-'+text+'|'+correct,cat:decode(q.category)",
"const text=decode(q.question),correct=decode(q.correct_answer);return{id:'otdb-'+stableHash(text+'|'+correct),cat:decode(q.category)")
anchor='const mapQ=q=>'
s=s.replace(anchor,'''function stableHash(text){let a=2166136261,b=5381;for(let i=0;i<text.length;i++){const c=text.charCodeAt(i);a=Math.imul(a^c,16777619);b=(Math.imul(b,33)^c)|0}return (a>>>0).toString(16).padStart(8,'0')+(b>>>0).toString(16).padStart(8,'0')}
'''+anchor)
preview.write_text(s,encoding='utf-8')
print('Preview HTML',preview.stat().st_size, 'bytes; question count',len(questions))
