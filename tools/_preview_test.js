
'use strict';
const base = JSON.parse(document.getElementById('question-data').textContent);
const topics=[['World','🌍','Cities, places & maps',22],['Science','🧪','Discover how it works',17],['History','🏛️','Moments that shaped us',23],['Technology','💻','Digital life & inventions',18],['Nature','🌿','Wildlife & planet Earth',17],['Sports','🏆','Games & great moments',21],['Film & TV','🎬','Cinema & characters',11],['Everyday','💡',"Knowledge you'll actually use",null]];
const $=document.querySelector.bind(document);
const storage={get(k,defaultVal){try{return JSON.parse(localStorage.getItem('mm_'+k))??defaultVal}catch{return defaultVal}},set(k,v){try{localStorage.setItem('mm_'+k,JSON.stringify(v))}catch{}}};
const state={screen:'home',mode:'Quick',topic:null,round:[],idx:0,answers:[],selected:null,seconds:60,score:0,busy:false};
let interval;
let stats=storage.get('stats',{games:0,best:0,coins:0,correct:0,streak:0,daily:''});
const today=()=>new Date().toLocaleDateString('en-CA');
function escapeHtml(t){return String(t).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function shuffle(arr,seed){const a=[...arr];let x=(seed??Math.floor(Math.random()*2147483647))||1;for(let i=a.length-1;i>0;i--){x=(Math.imul(x,1664525)+1013904223)|0;const j=(x>>>0)%(i+1);[a[i],a[j]]=[a[j],a[i]]}return a}
function todaysSeed(){return Number(new Date().toISOString().substring(0,10).replace(/-/g,''))}
function stableHash(text){let a=2166136261,b=5381;for(let i=0;i<text.length;i++){const c=text.charCodeAt(i);a=Math.imul(a^c,16777619);b=(Math.imul(b,33)^c)|0}return (a>>>0).toString(16).padStart(8,'0')+(b>>>0).toString(16).padStart(8,'0')}
const mapQ=q=>({id:q.id,cat:q.category,q:q.question,options:shuffle([q.correct,...q.incorrect]),correct:q.correct,why:q.explanation,source:q.editorialStatus==='unreviewed'?'MinuteMind generated question · review pending':'MinuteMind starter question'});
const app=$('#app');
function set(html){app.innerHTML=html;$('.phone').scrollTop=0;window.scrollTo(0,0)}
function header(){return `<div class="top"><div class="brandIcon">✦</div><div><div class="brand">MINUTEMIND</div><div class="sub">A little smarter, every day</div></div><button class="iconBtn" aria-label="About MinuteMind" onclick="about()">ⓘ</button></div>`}
function home(){clearInterval(interval);state.screen='home';const done=stats.daily===today();set(`${header()}<div class="chips"><div class="chip"><span>🔥</span>${stats.streak} day streak</div><div class="chip"><span>✦</span>${stats.coins} coins</div></div><h1 class="hello">Ready for a quick<br>brain boost?</h1><p class="desc">Challenge your curiosity. Discover something new.</p><button class="hero" onclick="start('Quick')"><div class="eyebrow">⚡ QUICK PLAY</div><h2>60-second<br>showdown</h2><small>10 questions. One minute. Your move.</small><div class="herofoot"><span class="blackpill">PLAY NOW&nbsp; →</span><span>◷ &nbsp;01:00</span></div></button><button class="daily" ${done?'disabled':''} onclick="start('Daily')"><div class="em">📅</div><div><strong>${done?'Daily complete ✓':"Today's daily quiz"}</strong><p>${done?'Come back tomorrow for a new round':'10 questions • +50 coin bonus'}</p></div><span class="arrow">${done?'✓':'→'}</span></button><div class="section-title"><h3>Explore categories</h3><small>08 worlds</small></div><div class="topics">${topics.map(([name,emoji,detail])=>`<button class="tile" onclick="start('Category',${JSON.stringify(name).replace(/"/g,'&quot;')})"><span class="emoji">${emoji}</span><strong>${escapeHtml(name)}</strong><small>${escapeHtml(detail)}</small></button>`).join('')}</div><div class="stats"><div><strong>${stats.games}</strong><small>Rounds played</small></div><div><strong>${stats.best}</strong><small>Best score</small></div><div><strong>${stats.correct}</strong><small>Right answers</small></div></div><p class="note">8,000 offline questions • Play without sign-in</p>`)}
async function onlineQuestions(topic){try{let cat=topics.find(t=>t[0]===topic)?.[3];if(topic==='Everyday')return[];const url='https://opentdb.com/api.php?amount=20&type=multiple'+(cat?'&category='+cat:'');const controller=new AbortController();const t=setTimeout(()=>controller.abort(),6000);let json;try{const response=await fetch(url,{signal:controller.signal});json=await response.json()}finally{clearTimeout(t)}if(json.response_code!==0)return[];const decode=s=>{const el=document.createElement('textarea');el.innerHTML=s;return el.value};return json.results.filter(q=>q.incorrect_answers.length===3).map(q=>{const text=decode(q.question),correct=decode(q.correct_answer);return{id:'otdb-'+stableHash(text+'|'+correct),cat:decode(q.category),q:text,correct,options:shuffle([correct,...q.incorrect_answers.map(decode)]),why:'Community-contributed question. Source: Open Trivia DB.',source:'Open Trivia DB · CC BY-SA 4.0'}}).filter(q=>new Set(q.options).size===4)}catch{return[]}}
async function start(mode,topic=null){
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
function renderQuestion(){if(state.screen!=='quiz')return;const {mode,topic,round,idx,selected,score,seconds}=state;const q=round[idx];set(`<div class="quizhead"><button class="back" onclick="confirmLeave()" aria-label="Leave round">←</button><span class="quiztitle">${escapeHtml(mode==='Category'?topic.toUpperCase():mode==='Daily'?'DAILY CHALLENGE':'QUICK PLAY')}</span><span class="points">✦ ${score}</span></div><div class="progressText"><span>Question ${idx+1} of ${round.length}</span><span class="timer" id="seconds">${mode==='Quick'?seconds+'s':'Take your time'}</span></div><div class="bar"><i style="width:${(idx+1)/round.length*100}%"></i></div><div class="categoryHint"><span>✦ &nbsp;KNOWLEDGE CHECK</span><span style="color:var(--muted)">${escapeHtml(q.cat)}</span></div><div class="question">${escapeHtml(q.q)}</div><div class="smallcap">SELECT YOUR ANSWER</div><div class="options">${q.options.map((option,i)=>{const good=selected!==null&&option===q.correct,bad=selected===i&&option!==q.correct;return `<button class="answer ${good?'good':bad?'bad':''}" ${selected!==null?'disabled':''} onclick="answer(${i})"><strong>${'ABCD'[i]}</strong><span>${escapeHtml(option)}</span>${good||bad?`<b class="mark" style="color:${bad?'var(--pink)':'var(--mint)'}">${good?'✓':'×'}</b>`:''}</button>`}).join('')}</div>${selected!==null?`<div class="why"><strong>${q.options[selected]===q.correct?'✓ Nailed it!':'Not quite — now you know!'}</strong><p>${escapeHtml(q.why)}</p>${q.source.startsWith('Open')?`<div class="source">${escapeHtml(q.source)}</div>`:''}</div><button class="action" onclick="next()">${idx===round.length-1?'SEE RESULTS':'NEXT QUESTION'} &nbsp;→</button>`:'<p class="note">Answer confidently. Every question teaches you something.</p>'}`)}
function answer(i){if(state.screen!=='quiz'||state.selected!==null)return;state.selected=i;state.answers[state.idx]=i;if(state.round[state.idx].options[i]===state.round[state.idx].correct)state.score+=100;renderQuestion()}
function next(){if(state.selected===null)return;if(state.idx===state.round.length-1)finish();else{state.idx++;state.selected=null;renderQuestion()}}
function finish(){if(state.screen!=='quiz')return;clearInterval(interval);state.screen='result';const correct=state.round.filter((q,i)=>state.answers[i]!==null&&q.options[state.answers[i]]===q.correct).length;const todayStr=today(),newDaily=state.mode==='Daily'&&stats.daily!==todayStr;stats.games++;stats.correct+=correct;stats.best=Math.max(stats.best,state.score);stats.coins+=correct*5+(newDaily?50:0);if(newDaily){let last=stats.daily;if(last){const yesterday=new Date();yesterday.setDate(yesterday.getDate()-1);stats.streak=(last===yesterday.toLocaleDateString('en-CA'))?stats.streak+1:1}else stats.streak=1;stats.daily=todayStr}storage.set('stats',stats);const title=correct>=8?'Brilliant work!':correct>=5?'Nice effort!':'Keep your curiosity alive!';set(`<div class="result"><div class="star">✦</div><h1>${title}</h1><p>You completed your ${state.mode.toLowerCase()} round</p><div class="scorebox"><small>TOTAL SCORE</small><div class="score">${state.score}</div><span>${correct}/${state.round.length} correct &nbsp; • &nbsp; Best: ${stats.best}</span></div><button class="action" onclick="start(state.mode==='Daily'?'Quick':state.mode,state.topic)">PLAY AGAIN &nbsp;→</button><div class="twobutton"><button class="action secondary" onclick="home()">⌂ &nbsp;HOME</button><button class="action secondary" onclick="share()">↗ &nbsp;SHARE</button></div></div><div class="review"><h3>YOUR ANSWERS</h3>${state.round.map((q,i)=>{const guess=state.answers[i]===null?'No answer':q.options[state.answers[i]],good=guess===q.correct;return `<div class="reviewItem"><strong>${good?'✓':'×'} &nbsp;${i+1}. ${escapeHtml(q.q)}</strong>${good?'':`<p class="no">Your answer: ${escapeHtml(guess)}</p>`}<p class="ok">Correct: ${escapeHtml(q.correct)}</p><p style="color:var(--muted)">${escapeHtml(q.why)}</p></div>`}).join('')}</div>`)}
function share(){const text=`I scored ${state.score} in MinuteMind Trivia! Can you beat my score?`;if(navigator.share)navigator.share({text}).catch(()=>{});else if(navigator.clipboard)navigator.clipboard.writeText(text).then(()=>alert('Score copied!')).catch(()=>alert(text));else alert(text)}
function confirmLeave(){if(confirm('Leave this round? Your answers will not count toward your score.'))home()}
function about(){clearInterval(interval);state.screen='about';set(`<button class="back" onclick="home()">←</button><h1 style="font-size:29px;margin-top:27px">About MinuteMind</h1><p class="legal">A little smarter, every day. This development preview contains 8,000 offline items (1,000 in each category), including original starters and automatically generated questions/challenges that need editorial fact-checking and variety improvements. Previously served questions are tracked on this browser until each offline category pool is exhausted, assuming local storage is enabled. No sign-in required.</p><h3>Question sourcing</h3><p class="legal">Online questions: <a href="https://opentdb.com/" target="_blank" rel="noopener">Open Trivia DB</a>, licensed under <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener">CC BY-SA 4.0</a>. Both generated and online content require editorial review before commercial release.</p><p class="legal">This is a development preview, not a finished production app. There are no paid rewards or gambling features. Monetization is not enabled.</p><button class="action" onclick="home()">BACK TO GAME &nbsp;→</button>`)}
home();
