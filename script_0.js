
/* ============ CONSTELLATION ============ */
const sky = document.getElementById('sky');
const ctx = sky.getContext('2d');
let W, H, nodes = [], pulses = [], skyOn = false, isDark = false;
function sizeSky(){ W = sky.width = innerWidth * devicePixelRatio; H = sky.height = innerHeight * devicePixelRatio; }
sizeSky(); addEventListener('resize', sizeSky);
function seedNodes(seedPts){
  nodes = [];
  const N = Math.min(130, Math.floor(innerWidth / 12));
  for (let i = 0; i < N; i++){
    let x, y;
    if (seedPts && i < seedPts.length){ x = seedPts[i].x * devicePixelRatio; y = seedPts[i].y * devicePixelRatio; }
    else { x = Math.random() * W; y = Math.random() * H; }
    nodes.push({ x, y, vx:(Math.random()-.5)*.14*devicePixelRatio, vy:(Math.random()-.5)*.14*devicePixelRatio, r:(Math.random()*1.6+.8)*devicePixelRatio });
  }
}
function drawSky(){
  requestAnimationFrame(drawSky);
  if (!skyOn) return;
  ctx.clearRect(0,0,W,H);
  const linkD = 150 * devicePixelRatio;
  const col = isDark ? 'rgba(244,244,242,' : 'rgba(16,16,18,';
  for (const n of nodes){ n.x += n.vx; n.y += n.vy; if (n.x<0||n.x>W) n.vx*=-1; if (n.y<0||n.y>H) n.vy*=-1; }
  ctx.lineWidth = devicePixelRatio * .7;
  for (let i = 0; i < nodes.length; i++) for (let j = i+1; j < nodes.length; j++){
    const dx=nodes[i].x-nodes[j].x, dy=nodes[i].y-nodes[j].y, d=Math.hypot(dx,dy);
    if (d < linkD){ ctx.strokeStyle = col + (0.16*(1-d/linkD)) + ')'; ctx.beginPath(); ctx.moveTo(nodes[i].x,nodes[i].y); ctx.lineTo(nodes[j].x,nodes[j].y); ctx.stroke(); }
  }
  for (const n of nodes){ ctx.fillStyle = col + '0.5)'; ctx.beginPath(); ctx.arc(n.x,n.y,n.r,0,7); ctx.fill(); }
  if (Math.random() < .012 && nodes.length > 1){
    const a = nodes[(Math.random()*nodes.length)|0];
    const c = nodes.filter(n => n!==a && Math.hypot(n.x-a.x,n.y-a.y) < linkD);
    if (c.length) pulses.push({ a, b: c[(Math.random()*c.length)|0], t: 0 });
  }
  pulses = pulses.filter(p => p.t <= 1);
  for (const p of pulses){
    p.t += .02;
    ctx.fillStyle = 'rgba(196,0,30,.9)';
    ctx.beginPath(); ctx.arc(p.a.x+(p.b.x-p.a.x)*p.t, p.a.y+(p.b.y-p.a.y)*p.t, 2.4*devicePixelRatio, 0, 7); ctx.fill();
  }
}
drawSky();

/* ============ VOICES DATA + CAROUSEL BUILD ============ */
const VOICES = [
  { img:'https://upload.wikimedia.org/wikipedia/commons/thumb/8/82/Geoffrey_Hinton_in_2026.jpg/330px-Geoffrey_Hinton_in_2026.jpg',
    tag:'The scientists', nobel:'Nobel Prize · Physics 2024', name:'Geoffrey Hinton', role:'"Godfather of AI" · ex-Google',
    say:'Left Google so he could <em>warn the world</em> about the technology he pioneered.' },
  { img:'https://upload.wikimedia.org/wikipedia/commons/thumb/2/2b/Demis_Hassabis%2C_2024_Nobel_Prize_Laureate_in_Chemistry_7_%28cropped%29.jpg/330px-Demis_Hassabis%2C_2024_Nobel_Prize_Laureate_in_Chemistry_7_%28cropped%29.jpg',
    tag:'The scientists', nobel:'Nobel Prize · Chemistry 2024', name:'Demis Hassabis', role:'CEO, Google DeepMind',
    say:'Calls AI the <em>most transformative technology in history</em> — and calls for international oversight of it.' },
  { img:'https://upload.wikimedia.org/wikipedia/commons/thumb/1/11/ICLR_2025_-_Yoshua_Bengio_02.jpg/330px-ICLR_2025_-_Yoshua_Bengio_02.jpg',
    tag:'The scientists', nobel:'Turing Award', name:'Yoshua Bengio', role:'Most-cited AI scientist alive',
    say:'Redirected his entire career to safety; chairs the world\u2019s scientific report on <em>frontier AI risk</em>.' },
  { img:'https://upload.wikimedia.org/wikipedia/commons/thumb/5/5a/Meeting_with_Masayoshi_Son_and_Sam_Altman_%28February_3%2C_2025%29_%283x4_cropped_on_Altman%29.jpg/330px-Meeting_with_Masayoshi_Son_and_Sam_Altman_%28February_3%2C_2025%29_%283x4_cropped_on_Altman%29.jpg',
    tag:'The builders', nobel:null, name:'Sam Altman', role:'CEO, OpenAI',
    say:'Signed a statement ranking AI risk alongside <em>pandemics and nuclear war</em>. About his own product.' },
  { img:'https://upload.wikimedia.org/wikipedia/commons/thumb/e/e4/Dario_Amodei_at_TechCrunch_Disrupt_2023_01_%28cropped%29.jpg/330px-Dario_Amodei_at_TechCrunch_Disrupt_2023_01_%28cropped%29.jpg',
    tag:'The builders', nobel:null, name:'Dario Amodei', role:'CEO, Anthropic',
    say:'Warns AI could erase <em>half of entry-level white-collar jobs</em> within a few years. That includes analysts.' },
  { img:'https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/Elon_Musk_-_54820081119_%28cropped%29.jpg/330px-Elon_Musk_-_54820081119_%28cropped%29.jpg',
    tag:'The builders', nobel:null, name:'Elon Musk', role:'Tesla · SpaceX · xAI',
    say:'Has repeatedly called AI one of the <em>biggest risks to civilisation</em>. Then founded an AI company.' },
  { img:'https://upload.wikimedia.org/wikipedia/commons/thumb/e/e6/Jen-Hsun_Huang_2025.jpg/330px-Jen-Hsun_Huang_2025.jpg',
    tag:'The builders', nobel:null, name:'Jensen Huang', role:'CEO, NVIDIA — the company that armed the revolution',
    say:'Declares AI the <em>new industrial revolution</em> — and every company will run on it.' },
  { img:'https://upload.wikimedia.org/wikipedia/commons/thumb/c/c3/Sundar_Pichai_-_2023_%28cropped%29.jpg/330px-Sundar_Pichai_-_2023_%28cropped%29.jpg',
    tag:'The builders', nobel:null, name:'Sundar Pichai', role:'CEO, Google &amp; Alphabet',
    say:'Calls AI \u201Cmore profound than <em>fire or electricity</em>.\u201D' },
  { img:'https://upload.wikimedia.org/wikipedia/commons/thumb/7/78/MS-Exec-Nadella-Satya-2017-08-31-22_%28cropped%29.jpg/330px-MS-Exec-Nadella-Satya-2017-08-31-22_%28cropped%29.jpg',
    tag:'The builders', nobel:null, name:'Satya Nadella', role:'CEO, Microsoft',
    say:'Says AI agents will <em>reshape all knowledge work</em> — and the software industry built on it.' },
  { img:'https://upload.wikimedia.org/wikipedia/commons/thumb/d/d4/Warren_Buffett_at_the_2015_SelectUSA_Investment_Summit_%28cropped%29.jpg/330px-Warren_Buffett_at_the_2015_SelectUSA_Investment_Summit_%28cropped%29.jpg',
    tag:'The money', nobel:null, name:'Warren Buffett', role:'Berkshire Hathaway',
    say:'Compared AI\u2019s arrival to the <em>atomic bomb</em> — a genie we won\u2019t get back in the bottle.' },
  { img:'https://upload.wikimedia.org/wikipedia/commons/thumb/e/eb/Kristalina_Georgieva_Headshot.jpg/330px-Kristalina_Georgieva_Headshot.jpg',
    tag:'The money', nobel:null, name:'Kristalina Georgieva', role:'Managing Director, IMF',
    say:'Says AI is hitting the labour market \u201Clike a <em>tsunami</em>\u201D — touching 60% of jobs in advanced economies. Like ours.' },
  { img:'https://upload.wikimedia.org/wikipedia/commons/thumb/e/e0/Ursula_von_der_Leyen_2024.jpg/330px-Ursula_von_der_Leyen_2024.jpg',
    tag:'The politicians', nobel:null, name:'Ursula von der Leyen', role:'President, European Commission',
    say:'Drove the EU AI Act — the <em>first comprehensive AI law</em> on Earth. It applies to us.' },
  { img:'https://upload.wikimedia.org/wikipedia/commons/thumb/6/6f/Pope_Leo_XIV_3_%283x4_cropped%29.png/330px-Pope_Leo_XIV_3_%283x4_cropped%29.png',
    tag:'…and the Vatican', nobel:null, name:'Pope Leo XIV', role:'Head of the Catholic Church',
    say:'Chose his papal name <em>because of AI</em> — a new industrial revolution testing human dignity.' },
];

// Added fallback index for market voices carousel
let vIdx = 0;


function voiceInitials(name){
  return name.split(' ').map(w => w[0]).join('').slice(0,2);
}
function buildPeopleRibbon(){
  const ribbon = document.getElementById('peopleRibbon');
  if(!ribbon) return;
  const cards = VOICES.concat(VOICES).map(v => `
    <article class="people-card">
      <div class="people-img">
        <div class="people-fallback">${voiceInitials(v.name)}</div>
        <img src="${v.img}" alt="${v.name}" loading="lazy" onerror="this.remove()">
      </div>
      <div class="people-body">
        <div class="people-tag">${v.tag}${v.nobel ? ' · ' + v.nobel : ''}</div>
        <div class="people-name">${v.name}</div>
        <div class="people-role">${v.role}</div>
        <div class="people-say">${v.say}</div>
      </div>
    </article>
  `).join('');
  ribbon.innerHTML = `<div class="people-track">${cards}</div>`;
}
buildPeopleRibbon();
function showVoice(){ /* consolidated carousel: no internal slide state */ }

/* ============ DECK ENGINE ============ */
const slides = [...document.querySelectorAll('.slide')];
const progress = document.getElementById('progress');
const counter  = document.getElementById('counter');
const chapterTag = document.getElementById('chapterTag');
let cur = 0, animLock = false, introDone = false;
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const S8 = slides.findIndex(s => s.id === 's8');

function setTheme(t){ isDark = (t === 'dark'); document.documentElement.classList.toggle('theme-dark', isDark); }
function skyTo(op){ gsap.to(sky, { opacity: op, duration: 1.4, ease: 'power2.out', onStart(){ if(op>0) skyOn = true; }, onComplete(){ if(op===0) skyOn = false; } }); }

function enter(i, dir = 1){
  const s = slides[i];
  slides.forEach(sl => sl.classList.remove('active'));
  s.classList.add('active');
  setTheme(s.dataset.theme);
  progress.style.width = (i / (slides.length - 1)) * 100 + '%';
  counter.textContent = String(i).padStart(2,'0') + ' / ' + String(slides.length - 1).padStart(2,'0');
  chapterTag.textContent = s.dataset.chapter || '';
  skyTo((i === 0 && introDone) || i === slides.length - 1 ? .4 : 0);
  const fx = s.querySelectorAll('.fx');
  gsap.killTweensOf(fx);
  gsap.fromTo(fx, { opacity: 0, y: 26 * dir }, { opacity: 1, y: 0, duration: reduced ? 0 : .85, stagger: reduced ? 0 : .09, ease: 'power3.out', delay: .1 });
  if (s.querySelector('#tlFill')) animTimeline(s);
  if (s.querySelector('.bar-fill')) animBars(s);
  if (s.querySelector('#lineUp')) animTwin();
  if (s.id === 'sChess') animChess();
  if (s.querySelector('.weekbar') || s.id === 'sBA') animWeek(s);
  if (s.id === 's8') showVoice(0, dir);
  if (s.id === 'sSheet') animSheet();
  if (s.id === 'sType') animType();
  if (s.id === 'sWf') animWf(s);
  if (s.id === 'sRec') animRec(s);
}

function animTimeline(s){
  gsap.fromTo('#tlFill', { width:'0%' }, { width:'100%', duration:2.4, ease:'power2.inOut', delay:.5 });
  gsap.fromTo(s.querySelectorAll('.tl-dot'), { scale:0 }, { scale:1, duration:.5, stagger:.48, ease:'back.out(3)', delay:.55 });
}
function animBars(s){
  s.querySelectorAll('.bar-fill').forEach((b,i)=> gsap.fromTo(b, { width:0 }, { width:b.dataset.w+'%', duration:1.5, ease:'power3.inOut', delay:.35+i*.16 }));
}
function animTwin(){
  ['lineUp','lineDown'].forEach((id,i)=>{
    const p = document.getElementById(id), L = p.getTotalLength();
    p.style.strokeDasharray = L; p.style.strokeDashoffset = L;
    gsap.to(p, { strokeDashoffset:0, duration:2, ease:'power2.inOut', delay:.4+i*.3 });
  });
  const up={v:0}, dn={v:0};
  gsap.to(up,{v:90,duration:2,delay:.6,ease:'power2.out',onUpdate(){document.getElementById('statUp').firstChild.textContent='~'+Math.round(up.v)+'%';}});
  gsap.to(dn,{v:99.9,duration:2.2,delay:.9,ease:'power2.out',onUpdate(){document.getElementById('statDown').firstChild.textContent='−'+dn.v.toFixed(1)+'%';}});
}
function animWeek(s){
  s.querySelectorAll('.wseg').forEach((seg,i)=> gsap.fromTo(seg, { flexGrow:.0001 }, { flexGrow:parseFloat(seg.dataset.w), duration:1.4, ease:'power3.inOut', delay:.4+i*.15 }));
}

/* chessboard */
const board = document.getElementById('board');
// Only populate the chessboard if the element exists. In the consolidated deck,
// the chessboard slide may be removed, leaving no #board in the DOM. To
// prevent a null reference error, guard the append loop.
if (board) {
  for (let i = 0; i < 64; i++) {
    const d = document.createElement('div');
    d.className = 'sq';
    board.appendChild(d);
  }
}
function grainLabel(n){ // 2^(n-1)
  const v = Math.pow(2, n-1);
  if (v < 1e3) return String(v);
  if (v < 1e6) return (v/1e3).toFixed(v<1e4?1:0)+' thousand';
  if (v < 1e9) return (v/1e6).toFixed(1)+' million';
  if (v < 1e12) return (v/1e9).toFixed(1)+' billion';
  if (v < 1e15) return (v/1e12).toFixed(1)+' trillion';
  return (v/1e18).toFixed(1)+' quintillion';
}
function animChess(){
  const sqs = board.querySelectorAll('.sq');
  sqs.forEach(sq=>{ sq.classList.remove('lit'); sq.style.background=''; });
  const st = { n: 1 };
  gsap.to(st, { n: 64, duration: 6.5, ease: 'power2.in', delay: .8, onUpdate(){
    const n = Math.floor(st.n);
    for (let i=0;i<n;i++){
      const sq = sqs[i];
      if (!sq.classList.contains('lit')){
        sq.classList.add('lit');
        const t = i/63;
        sq.style.background = t < .5 ? `rgba(16,16,18,${.15+t*1.1})` : `rgba(196,0,30,${.35+(t-.5)*1.3})`;
      }
    }
    document.getElementById('crSq').textContent = n;
    document.getElementById('crN').textContent = grainLabel(n);
  }});
}

/* excel purgatory sheet */
const sheetGrid = document.getElementById('sheetGrid');
(function buildSheet(){
  const cols = ['','A','B','C','D','E','F'];
  const rows = [
    ['1','Region','NS Act','NS FC','Δ','Δ%','Check'],
    ['2','Sweden','412,3','405,0','7,3','1.8%','OK'],
    ['3','Denmark','298.1','310,0','#VALUE!','—','#REF!'],
    ['4','Norway','201,7','198,2','3,5','1.8%','OK'],
    ['5','Finland','#N/A','96,8','#N/A','#N/A','#N/A'],
    ['6','TOTAL','#######','1 010,0','=SUM(??)','','FALSE'],
  ];
  sheetGrid.innerHTML = rows.map((r,ri)=>'<div class="srow">'+r.map((c,ci)=>{
    const hd = ri===0 ? ' hd' : '';
    const rn = ci===0 && ri>0 ? ' rn' : '';
    const err = /#|FALSE|\?\?/.test(c) && ri>0 ? ' err' : '';
    return `<div class="cell${hd}${rn}${err}">${c}</div>`;
  }).join('')+'</div>').join('');
})();
function animSheet(){
  const cells = sheetGrid.querySelectorAll('.cell:not(.hd):not(.rn)');
  gsap.set(cells, { opacity: 0 });
  gsap.to(cells, { opacity: 1, duration: .3, stagger: .05, delay: .6, ease: 'none' });
  const errs = sheetGrid.querySelectorAll('.cell.err');
  gsap.fromTo(errs, { x: 0 }, { x: 3, duration: .06, repeat: 7, yoyo: true, delay: 2.6 });
}

/* demo 1: typing */
const COMMENT = "Q2 net sales landed at MSEK 1,021, +2.1% vs FC1, driven by price realisation (+38) and favourable mix (+14), partly offset by softer volumes (\u221222) and FX (\u22129).\n\nGross margin of 41.8% came in 0.7pp below plan on input-cost pressure in laundry. Opex discipline (\u22127) more than compensated: EBIT closed at 189, +9 vs plan.\n\nWatch-item: Denmark volume trend \u2014 third consecutive month below run-rate.";
let typeTl = null;
function animType(){
  const out = document.getElementById('typeOut');
  out.innerHTML = '<span class="caret"></span>';
  if (typeTl) typeTl.kill();
  const st = { i: 0 };
  typeTl = gsap.to(st, { i: COMMENT.length, duration: 14, ease: 'none', delay: 1.1, onUpdate(){
    out.innerHTML = COMMENT.slice(0, Math.floor(st.i)).replace(/\n/g,'<br>') + '<span class="caret"></span>';
  }});
}

/* demo 2: waterfall */
function animWf(s){
  const bars = s.querySelectorAll('.wfbar');
  const cons = s.querySelectorAll('.wfcon');
  const vals = s.querySelectorAll('.wfval');
  gsap.set(bars, { scaleY: 0 });
  gsap.set(vals, { opacity: 0 });
  gsap.set(cons, { opacity: 0 });
  bars.forEach((b,i)=>{
    gsap.to(b, { scaleY: 1, duration: .7, ease: 'power3.out', delay: .6 + i*.55 });
    gsap.to(vals[i], { opacity: 1, duration: .4, delay: .9 + i*.55 });
    if (i < cons.length) gsap.to(cons[i], { opacity: 1, duration: .3, delay: 1.05 + i*.55 });
  });
}

/* demo 3: reconciliation */
function animRec(s){
  const lines = s.querySelectorAll('.rc-anim');
  lines.forEach((p,i)=>{
    const L = p.getTotalLength();
    p.style.strokeDasharray = L; p.style.strokeDashoffset = L;
    gsap.to(p, { strokeDashoffset: 0, duration: .8, ease: 'power2.inOut', delay: .8 + i*.5 });
  });
  gsap.to('#rcFlag1', { opacity: 1, duration: .5, delay: 3.1 });
  gsap.to('#rcFlag2', { opacity: 1, duration: .5, delay: 3.6 });
}

/* nav */
function go(dir){
  if (animLock) return;
  if (cur === 0 && !introDone){ finishIntro(true); return; }
  // If on the consolidated market voices slide, there is no internal carousel navigation.
  // Allow normal slide navigation to proceed to the next or previous slide by
  // skipping the old carousel logic. Previously this block intercepted
  // navigation and trapped the user on this slide.
  if (cur === S8) {
    // do nothing special; let the regular logic handle advancing to the next slide.
  }
  const nxt = Math.min(Math.max(cur + dir, 0), slides.length - 1);
  if (nxt === cur) return;
  animLock = true;
  const out = slides[cur];
  gsap.to(out.querySelectorAll('.fx, #introName, #introTitle, .caro'), {
    opacity: 0, y: -18 * dir, duration: reduced ? 0 : .35, ease: 'power2.in',
    onComplete(){
      gsap.set(out.querySelectorAll('#introName, #introTitle, .caro'), { clearProps: 'all' });
      cur = nxt; enter(cur, dir); animLock = false;
    }
  });
}
addEventListener('keydown', e => {
  if (['ArrowRight',' ','PageDown','Enter'].includes(e.key)){ e.preventDefault(); go(1); }
  else if (['ArrowLeft','PageUp'].includes(e.key)){ e.preventDefault(); go(-1); }
  else if (e.key.toLowerCase() === 'f'){ document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen(); }
  else if (e.key === 'Home'){ cur = 0; enter(0); }
  else if (e.key === 'End'){ cur = slides.length - 1; enter(cur); }
});
addEventListener('click', e => { if (e.target.closest('iframe,.reel')) return; go(1); });

/* ============ SIGNATURE OPENING ============ */
function splitChars(el){
  const txt = el.textContent; el.textContent = '';
  return [...txt].map(c => { const sp = document.createElement('span'); sp.className='ch'; sp.textContent=c; el.appendChild(sp); return sp; });
}
const chars = [...splitChars(document.getElementById('nmLine')), ...splitChars(document.getElementById('rlLine'))];
function finishIntro(fast){
  if (introDone) return;
  introDone = true;
  gsap.killTweensOf(chars);
  const pts = chars.map(c => { const r = c.getBoundingClientRect(); return { x:r.left+r.width/2, y:r.top+r.height/2 }; });
  seedNodes(pts);
  skyTo(.4);
  gsap.to('#introName', { opacity: 0, duration: fast ? .5 : 2.2, ease: 'power2.inOut' });
  gsap.fromTo('#introTitle', { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 1.2, delay: fast ? .3 : 1.4, ease: 'power3.out' });
  gsap.to('#hint', { opacity: 1, duration: 1, delay: fast ? .8 : 2.2 });
}
function runIntro(){
  enter(0);
  if (reduced){ finishIntro(true); return; }
  gsap.set(chars, { opacity: 0 });
  gsap.to(chars, { opacity: 1, duration: 1.6, stagger: .045, ease: 'power2.out', delay: .6 });
  chars.forEach(c => gsap.to(c, { x:(Math.random()-.5)*26, y:(Math.random()-.5)*20, rotation:(Math.random()-.5)*6, duration:9, delay:3.2, ease:'sine.inOut' }));
  chars.forEach(c => gsap.to(c, { x:(Math.random()-.5)*innerWidth*.85, y:(Math.random()-.5)*innerHeight*.8, rotation:(Math.random()-.5)*50, opacity:.25, duration:7, delay:12.2, ease:'power1.inOut' }));
  gsap.delayedCall(18.5, () => finishIntro(false));
}
runIntro();
