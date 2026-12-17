(()=>{
'use strict';
const CLE='cstudio.mascotte.on';
const DELAI_REPOS=30000;
const DELAI_BAILLE=2200;
const reduit=window.matchMedia?window.matchMedia('(prefers-reduced-motion: reduce)').matches:false;
const SVG=`<svg class="m-svg" viewBox="0 0 250 230" aria-hidden="true">
<ellipse class="m-ombre" cx="125" cy="218" rx="60" ry="7"/>
<g class="m-ambiance"><g class="m-reaction">
<g class="m-jambes"><path d="M104 156 V196" fill="none" stroke="#011a37" stroke-width="20" stroke-linecap="round"/><path class="m-jambe m-jambe-g" d="M104 156 V196" fill="none" stroke="#fadba4" stroke-width="12" stroke-linecap="round"/><path d="M146 156 V196" fill="none" stroke="#011a37" stroke-width="20" stroke-linecap="round"/><path class="m-jambe m-jambe-d" d="M146 156 V196" fill="none" stroke="#fadba4" stroke-width="12" stroke-linecap="round"/><ellipse class="m-pied m-pied-g" cx="100" cy="202" rx="18" ry="9" fill="#f8b521" stroke="#011a37" stroke-width="4"/><ellipse class="m-pied m-pied-d" cx="150" cy="202" rx="18" ry="9" fill="#f8b521" stroke="#011a37" stroke-width="4"/></g>
<path d="M82 46 H168 Q196 46 196 74 V140 Q196 170 166 170 H84 Q54 170 54 140 V74 Q54 46 82 46 Z" fill="#fadba4" stroke="#011a37" stroke-width="5"/>
<g class="m-prop m-prop-blouse"><path d="M64 142 Q125 134 186 142 V170 Q186 178 176 178 H74 Q64 178 64 170 Z" fill="#ffffff" stroke="#011a37" stroke-width="4"/><path d="M104 140 L125 158 L146 140" fill="none" stroke="#011a37" stroke-width="4"/><rect x="142" y="158" width="24" height="16" rx="3" fill="#f8b521" stroke="#011a37" stroke-width="3"/><circle cx="112" cy="162" r="2.5" fill="#011a37"/><circle cx="112" cy="172" r="2.5" fill="#011a37"/></g>
<g class="m-prop m-prop-beret"><g transform="rotate(-12 108 44)"><ellipse cx="108" cy="44" rx="46" ry="16" fill="#f8b521" stroke="#011a37" stroke-width="4"/><path d="M108 28 q6 -10 1 -16" fill="none" stroke="#011a37" stroke-width="4" stroke-linecap="round"/></g></g>
<g class="m-taches"><circle cx="78" cy="60" r="7" fill="#f8b521" opacity=".85"/><circle cx="172" cy="66" r="6" fill="#e5b35c" opacity=".9"/><circle cx="88" cy="52" r="4" fill="#f8b521" opacity=".8"/><circle cx="166" cy="55" r="3.5" fill="#e5b35c"/></g>
<g class="m-prop m-prop-casque"><path d="M66 78 Q125 16 184 78" fill="none" stroke="#011a37" stroke-width="9" stroke-linecap="round"/><circle cx="66" cy="94" r="15" fill="#f8b521" stroke="#011a37" stroke-width="4"/><circle cx="184" cy="94" r="15" fill="#f8b521" stroke="#011a37" stroke-width="4"/><path d="M66 100 Q72 128 100 130" fill="none" stroke="#011a37" stroke-width="5" stroke-linecap="round"/><circle cx="102" cy="130" r="7" fill="#f8b521" stroke="#011a37" stroke-width="3"/></g>
<g class="m-prop m-prop-casque-pilote"><path d="M70 76 Q125 18 180 76 Q182 62 168 54 Q125 22 82 54 Q68 62 70 76 Z" fill="#f8b521" stroke="#011a37" stroke-width="5"/><path d="M82 62 Q125 30 168 62" fill="none" stroke="#fff3d6" stroke-width="6"/><path d="M70 68 Q58 92 66 112 L84 104 Q76 86 82 70 Z" fill="#f8b521" stroke="#011a37" stroke-width="4"/><path d="M180 68 Q192 92 184 112 L166 104 Q174 86 168 70 Z" fill="#f8b521" stroke="#011a37" stroke-width="4"/><path d="M84 104 Q125 122 166 104" fill="none" stroke="#011a37" stroke-width="4"/></g>
<rect x="70" y="62" width="110" height="78" rx="24" fill="#022247" stroke="#011a37" stroke-width="4"/>
<g class="m-suie"><ellipse cx="90" cy="72" rx="12" ry="8" fill="#011a37" opacity=".75"/><ellipse cx="158" cy="112" rx="10" ry="7" fill="#011a37" opacity=".7"/><ellipse cx="122" cy="68" rx="8" ry="5" fill="#011a37" opacity=".6"/></g>
<g class="m-yeux"><circle cx="102" cy="94" r="15" fill="#fff3d6" stroke="#f8b521" stroke-width="2.5"/><circle cx="148" cy="94" r="15" fill="#fff3d6" stroke="#f8b521" stroke-width="2.5"/><g class="m-pupille"><circle cx="102" cy="94" r="7" fill="#011a37"/><circle cx="99.5" cy="91.5" r="2.2" fill="#fff3d6"/></g><g class="m-pupille"><circle cx="148" cy="94" r="7" fill="#011a37"/><circle cx="145.5" cy="91.5" r="2.2" fill="#fff3d6"/></g></g>
<g class="m-yeux-spirale"><path d="M102 87 a7 7 0 1 0 7 7 a12 12 0 1 0 -12 -12" fill="none" stroke="#f8b521" stroke-width="3" stroke-linecap="round"/><path d="M148 87 a7 7 0 1 0 7 7 a12 12 0 1 0 -12 -12" fill="none" stroke="#f8b521" stroke-width="3" stroke-linecap="round"/></g>
<g class="m-yeux-coeur"><path d="M102 88 c-4 -6 -12 -2 -9 5 c2 5 9 9 9 9 c0 0 7 -4 9 -9 c3 -7 -5 -11 -9 -5 z" fill="#f8b521" stroke="#011a37" stroke-width="1.5"/><path d="M148 88 c-4 -6 -12 -2 -9 5 c2 5 9 9 9 9 c0 0 7 -4 9 -9 c3 -7 -5 -11 -9 -5 z" fill="#f8b521" stroke="#011a37" stroke-width="1.5"/></g>
<g class="m-larmes"><path d="M88 108 q-4 10 0 15 q4 -5 0 -15 z" fill="#fadba4" stroke="#011a37" stroke-width="1.5"/><path d="M162 108 q-4 10 0 15 q4 -5 0 -15 z" fill="#fadba4" stroke="#011a37" stroke-width="1.5"/></g>
<g class="m-sourcils"><path d="M86 66 L110 73 M164 66 L140 73" fill="none" stroke="#f8b521" stroke-width="5" stroke-linecap="round"/></g>
<circle cx="78" cy="110" r="5" fill="#f8b521" opacity=".55"/><circle cx="172" cy="110" r="5" fill="#f8b521" opacity=".55"/>
<path class="m-b-sourire" d="M104 116 Q125 132 146 116" fill="none" stroke="#f8b521" stroke-width="5" stroke-linecap="round"/>
<path class="m-b-rire" d="M100 114 Q125 116 150 114 Q144 140 125 140 Q106 140 100 114 Z" fill="#f8b521" stroke="#011a37" stroke-width="2"/>
<ellipse class="m-b-o" cx="125" cy="122" rx="7" ry="9" fill="#f8b521" stroke="#011a37" stroke-width="2"/>
<ellipse class="m-b-baille" cx="125" cy="124" rx="12" ry="14" fill="#022247" stroke="#f8b521" stroke-width="4"/>
<path class="m-b-mecontent" d="M108 126 Q125 112 142 126" fill="none" stroke="#f8b521" stroke-width="5" stroke-linecap="round"/>
<path class="m-b-dort" d="M110 124 Q125 130 140 124" fill="none" stroke="#f8b521" stroke-width="5" stroke-linecap="round"/>
<g class="m-prop m-prop-pancarte"><path d="M78 148 L52 92" stroke="#011a37" stroke-width="7" stroke-linecap="round"/><rect x="2" y="52" width="82" height="38" rx="6" fill="#fadba4" stroke="#011a37" stroke-width="4"/><text x="43" y="78" text-anchor="middle" font-family="Georgia,serif" font-size="20" font-weight="bold" fill="#011a37">SALUT</text></g>
<g class="m-prop m-prop-manette"><rect x="76" y="140" width="98" height="34" rx="17" fill="#f8b521" stroke="#011a37" stroke-width="5"/><rect x="88" y="153" width="18" height="6" rx="3" fill="#011a37"/><rect x="94" y="147" width="6" height="18" rx="3" fill="#011a37"/><circle cx="152" cy="150" r="6" fill="#011a37"/><circle cx="160" cy="162" r="6" fill="#011a37"/><rect x="116" y="153" width="18" height="5" rx="2.5" fill="#011a37" opacity=".8"/></g>
<g class="m-prop m-prop-palette"><g transform="rotate(-16 48 158)"><ellipse cx="48" cy="158" rx="32" ry="20" fill="#ffffff" stroke="#011a37" stroke-width="4"/><ellipse cx="60" cy="150" rx="6" ry="5" fill="#011a37"/><circle cx="34" cy="152" r="6" fill="#f8b521"/><circle cx="44" cy="146" r="5" fill="#e5b35c"/><circle cx="52" cy="162" r="5" fill="#f8b521"/><circle cx="38" cy="166" r="5" fill="#022247"/><circle cx="28" cy="160" r="4" fill="#f8b521"/></g></g>
<g class="m-prop m-prop-fiole"><g class="m-fiole"><rect x="206" y="94" width="18" height="16" rx="3" fill="#ffffff" stroke="#011a37" stroke-width="4"/><path d="M196 110 Q196 100 208 100 H222 Q234 100 234 110 L244 150 Q246 166 226 166 H204 Q184 166 186 150 Z" fill="#ffffff" stroke="#011a37" stroke-width="4"/><path d="M188 150 Q214 142 242 150 L244 156 Q246 166 226 166 H204 Q184 166 186 156 Z" fill="#f8b521" stroke="#011a37" stroke-width="2.5"/><g class="m-mousse"><circle cx="206" cy="88" r="6" fill="#fff3d6" stroke="#011a37" stroke-width="2.5"/><circle cx="218" cy="80" r="5" fill="#fff3d6" stroke="#011a37" stroke-width="2.5"/><circle cx="198" cy="82" r="4" fill="#fff3d6" stroke="#011a37" stroke-width="2.5"/><circle cx="228" cy="90" r="4.5" fill="#fff3d6" stroke="#011a37" stroke-width="2.5"/></g></g></g>
<g class="m-prop m-prop-cle"><g transform="rotate(20 208 160)"><rect x="200" y="120" width="16" height="70" rx="8" fill="#f8b521" stroke="#011a37" stroke-width="4"/><path d="M200 124 Q198 96 220 92 Q242 88 246 108 L234 112 Q230 100 220 104 Q210 108 212 124 Z" fill="#f8b521" stroke="#011a37" stroke-width="4"/><g class="m-etincelles"><path d="M236 84 l4 8 8 4 -8 4 -4 8 -4 -8 -8 -4 8 -4 z" fill="#f8b521"/><path d="M188 132 l3 6 6 3 -6 3 -3 6 -3 -6 -6 -3 6 -3 z" fill="#fff3d6"/><circle cx="244" cy="132" r="4" fill="#f8b521"/></g></g></g>
<g class="m-prop m-boulon-tombe"><g class="m-boulon-petit"><path d="M206 186 l8 -4 8 4 v8 l-8 4 -8 -4 z" fill="#f8b521" stroke="#011a37" stroke-width="2"/><circle cx="214" cy="190" r="3" fill="#011a37"/></g></g>
<g class="m-prop m-prop-jonglage"><circle class="m-balle m-balle-1" cx="90" cy="40" r="7" fill="#f8b521" stroke="#011a37" stroke-width="2"/><circle class="m-balle m-balle-2" cx="125" cy="20" r="7" fill="#fadba4" stroke="#011a37" stroke-width="2"/><circle class="m-balle m-balle-3" cx="160" cy="40" r="7" fill="#e5b35c" stroke="#011a37" stroke-width="2"/></g>
<g class="m-prop m-prop-fusee"><path d="M40 104 Q54 118 54 132 H26 Q26 118 40 104 Z" fill="#f8b521" stroke="#011a37" stroke-width="4"/><rect x="26" y="130" width="28" height="50" rx="6" fill="#ffffff" stroke="#011a37" stroke-width="4"/><path d="M26 156 L14 176 L26 172 Z" fill="#f8b521" stroke="#011a37" stroke-width="3"/><path d="M54 156 L66 176 L54 172 Z" fill="#f8b521" stroke="#011a37" stroke-width="3"/><circle cx="40" cy="146" r="7" fill="#022247" stroke="#f8b521" stroke-width="3"/><g class="m-flamme"><path d="M32 182 Q40 206 48 182 Q40 196 32 182 Z" fill="#f8b521" stroke="#011a37" stroke-width="3"/><path d="M36 184 Q40 196 44 184 Q40 190 36 184 Z" fill="#fff3d6"/></g></g>
<g class="m-prop m-fumee"><circle class="m-fumee-1" cx="20" cy="198" r="8" fill="#fff3d6" opacity=".75"/><circle class="m-fumee-2" cx="10" cy="186" r="6" fill="#fff3d6" opacity=".6"/><circle class="m-fumee-3" cx="30" cy="210" r="6" fill="#fff3d6" opacity=".55"/></g>
<g class="m-antenne"><path d="M125 48 V30" fill="none" stroke="#011a37" stroke-width="6" stroke-linecap="round"/><circle class="m-antenne-boule" cx="125" cy="20" r="10" fill="#f8b521" stroke="#011a37" stroke-width="4"/></g>
<g class="m-bras m-bras-g"><path d="M54 108 Q44 130 48 150" fill="none" stroke="#011a37" stroke-width="12" stroke-linecap="round"/><circle cx="48" cy="152" r="9" fill="#fadba4" stroke="#011a37" stroke-width="3"/></g>
<g class="m-bras m-bras-d"><path d="M196 108 Q206 130 202 150" fill="none" stroke="#011a37" stroke-width="12" stroke-linecap="round"/><circle cx="202" cy="152" r="9" fill="#fadba4" stroke="#011a37" stroke-width="3"/></g>
<text class="m-zzz" x="168" y="44" font-family="Georgia,serif" font-size="16" font-weight="bold" fill="#fadba4">z z</text>
</g></g>
</svg>`;
const BIENVENUE={
 jeux:['Casque vissé, manette en main !','Prêt à jouer, les deux mains dessus !','Manette en main, prêt à jouer !'],
 design:['Béret sur la tête, palette en main !','Je peins, et je me tache un peu.','Un coup de pinceau, et voilà !'],
 tests:['Blouse mise, je teste la fiole...','Attention, ça peut mousser !','Un test, deux tests, trois...'],
 publication:['Casque de pilote, contact... envol !','Fumée, décollage, tout va bien.','Cap sur la lune, moteur chaud !'],
 equipe:['Coucou l\'équipe ! Pancarte levée !','Grand coucou à tout le monde !','Je salue mes collègues, pancarte en main.'],
 parametres:['Grosse clé en main, un boulon à serrer !','Étincelles garanties, attention aux doigts !','Un quart de tour de plus...'],
 autre:['Je me promène par ici...','Je regarde ce que tu fais.','Je flâne, tranquillement.']
};
const GENERIQUES=['Aïe, mon antenne !','Encore un clic ?','Oh, ça picote !','Clic ! Clic ! Je suis réveillé.','Tu aimes les boutons, hein ?','Je rebondis à chaque clic !','Petit saut de surprise !','Ça fait du bien de cliquer.'];
const LANCE=['C\'est parti ! Décollage !','Lancement ! Je saute de joie !','Trois, deux, un... jouez !','Grand saut activé !'];
const TESTE=['Je teste... rien n\'a explosé ?','Un test de plus, et hop !','Verdict : c\'est vivant !','Je renifle le résultat... curieux.'];
const AGACE=['Bon. Ça suffit, là.','Un clic de plus et je fume !','Tu veux me user, c\'est ça ?','Stop ! Mon antenne chauffe !','Je vais bouder si ça continue.'];
const REVEIL=['Hmpf ? Je ne dormais pas !','Cinq minutes de plus...','Oh, tu es revenu !'];
const PAUSE=['Bâââille... je fatigue, moi.','Zzz... je compte les moutons en pixels...'];
const CHATOUILLE=['Hihi ! Ça chatouille !','Arrête, je vais rire !','Mes circuits rigolent !','Oh là là, mes antennes !','Non, pas les pieds !'];
const GAGS=[['eternue',1200],['antenne',2800],['court-circuit',1300],['roulade',1300],['jonglage',2400],['coucou',2200],['explosion',1400]];
const TEXTES_GAG={
 eternue:['ATCHOUM ! Pardon.','Et... ATCHOUM ! Ça pique.','Poussière dans l\'antenne...'],
 antenne:['Oups, mon antenne !','Je la remets, une seconde.','Elle fait des caprices, celle-là.'],
 'court-circuit':['Bzzzt ! Ça pétille !','Petit court-circuit, rien de grave.','Odeur de grillé... bizarre.'],
 roulade:['Roulade ! Et hop !','Je fais le tonneau !','Trois points de plus pour la roulade.'],
 jonglage:['Trois balles, aucune tombée !','Je jongle... presque.','Regarde, je gère !'],
 coucou:['Coucou, je passe le bord !','Coucou ! Je dépasse un peu.','Je fais coucou par-dessus le bord !'],
 explosion:['Paf ! La fiole a explosé.','Boum ! Visage noirci.','Ça mousse... puis ça saute !']
};

let on=true;
try{on=localStorage.getItem(CLE)!=='0'}catch(e){on=true}
let mode='';
let dernierTexte='';
let frame=0;
let dernierSouris=null;
let derniereActivite=0;
let reposTimer=0;
let bailleTimer=0;
let reactTimer=0;
let bulleTimer=0;
let bienvenueTimer=0;
let gagTimer=0;
let dernierGag='';
const clics=[];
let racine=null;
let bascule=null;
let svg=null;
let bulle=null;
let pupilles=[];

const pick=list=>{
 let t=list[0];
 for(let i=0;i<6;i++){t=list[Math.floor(Math.random()*list.length)];if(t!==dernierTexte)break}
 dernierTexte=t;
 return t;
};

const MODES_APPLI={jeux:'jeux',fiche:'jeux',consoles:'jeux',manette:'jeux',tests:'tests',design:'design',assets:'design',titrage:'design',videos:'design',
 equipe:'equipe',orchestrateur:'equipe',rd:'equipe',prompts:'equipe',studio:'parametres',planning:'parametres',miseenpage:'parametres',publication:'publication',parametres:'parametres'};
const TITRES_APPLI={'jeux':'jeux','tests':'tests','equipe':'equipe','studio':'studio','assets':'assets','design':'design','videos':'videos','orchestrateur':'orchestrateur',
 'planning':'planning','agent r&d':'rd','r&d':'rd','consoles':'consoles','titrage':'titrage','prompts':'prompts','mise en page':'miseenpage','manette':'manette'};
const modeDeOnglet=t=>MODES_APPLI[t]||'autre';

const ongletCourant=()=>{
 let t=null;
 try{if(typeof current==='string'&&current)t=current}catch(e){}
 if(!t){
  const b=document.querySelector('[data-page].active,[data-page][aria-selected="true"]');
  if(b)t=b.dataset.page||null;
 }
 if(!t){
  const titre=(document.getElementById('titre-page')?.textContent||'').trim().toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  t=TITRES_APPLI[titre]||null;
 }
 return t||'autre';
};

const dire=(texte,duree)=>{
 if(!on||!bulle||!texte)return;
 bulle.textContent=texte;
 bulle.classList.add('m-visible');
 clearTimeout(bulleTimer);
 bulleTimer=setTimeout(()=>{if(bulle)bulle.classList.remove('m-visible')},duree||3000);
};

const viser=(e)=>{
 if(!on||reduit||!e||!svg||!pupilles.length)return;
 const etat=racine.dataset.etat;
 if(etat==='dort'||etat==='baille')return;
 const r=svg.getBoundingClientRect();
 if(!r.width)return;
 const cx=r.left+r.width*(125/250);
 const cy=r.top+r.height*(94/230);
 const dx=e.clientX-cx;
 const dy=e.clientY-cy;
 const d=Math.hypot(dx,dy)||1;
 const k=5.2*Math.min(1,d/90);
 const px=(dx/d*k).toFixed(2);
 const py=(dy/d*k).toFixed(2);
 const t='translate('+px+' '+py+')';
 for(const p of pupilles)p.setAttribute('transform',t);
};

const remettrePupilles=()=>{
 for(const p of pupilles)p.setAttribute('transform','translate(0 0)');
};

const planifierRepos=()=>{
 clearTimeout(reposTimer);
 clearTimeout(bailleTimer);
 if(!on||!racine)return;
 if(racine.dataset.etat!=='dort'&&racine.dataset.etat!=='baille')racine.dataset.etat='eveil';
 reposTimer=setTimeout(()=>{
  if(!on||!racine)return;
  racine.dataset.etat='baille';
  racine.dataset.react='none';
  remettrePupilles();
  dire(PAUSE[0],2600);
  bailleTimer=setTimeout(()=>{
   if(!on||!racine)return;
   racine.dataset.etat='dort';
   dire(PAUSE[1],3200);
  },DELAI_BAILLE);
 },DELAI_REPOS);
};

const reveiller=()=>{
 if(!on||!racine)return false;
 const etat=racine.dataset.etat;
 if(etat==='dort'||etat==='baille'){
  racine.dataset.etat='eveil';
  planifierRepos();
  return true;
 }
 return false;
};

const declencher=(type,duree,texte)=>{
 if(!on||!racine)return;
 clearTimeout(reactTimer);
 racine.dataset.react='none';
 void racine.offsetWidth;
 racine.dataset.react=type;
 if(texte)dire(texte,Math.max(2200,duree||0));
 reactTimer=setTimeout(()=>{if(racine&&racine.dataset.react===type)racine.dataset.react='none'},duree||600);
};

const planifierGag=()=>{
 clearTimeout(gagTimer);
 if(!on||!racine||reduit)return;
 gagTimer=setTimeout(gag,12000+Math.floor(Math.random()*13000));
};

const gag=()=>{
 if(!on||!racine||reduit)return;
 if(racine.dataset.etat!=='eveil'||racine.dataset.react!=='none'){planifierGag();return}
 const liste=mode==='tests'?GAGS:GAGS.filter(x=>x[0]!=='explosion');
 let g=liste[Math.floor(Math.random()*liste.length)];
 if(g[0]===dernierGag)g=liste[(liste.indexOf(g)+1)%liste.length];
 dernierGag=g[0];
 declencher(g[0],g[1],pick(TEXTES_GAG[g[0]]));
 planifierGag();
};

const setMode=(m,parler)=>{
 if(!racine)return;
 const change=m!==mode;
 mode=m;
 racine.dataset.mode=m;
 if(change&&parler)dire(pick(BIENVENUE[m]||BIENVENUE.autre),2800);
};

const surRobot=e=>{
 if(!on||!racine||!svg)return false;
 if(e.target&&e.target.closest&&e.target.closest('.m-bascule'))return false;
 const r=svg.getBoundingClientRect();
 if(!r.width)return false;
 const cx=r.left+r.width*0.5;
 const cy=r.top+r.height*0.47;
 const dx=(e.clientX-cx)/(r.width*0.4);
 const dy=(e.clientY-cy)/(r.height*0.45);
 return dx*dx+dy*dy<=1;
};

const souris=(e)=>{
 if(!on||!racine)return;
 const now=performance.now();
 const etat=racine.dataset.etat;
 if(etat==='dort'||etat==='baille'){
  if(now-derniereActivite>500){
   derniereActivite=now;
   reveiller();
   dire(pick(REVEIL),2400);
  }
 }else if(now-derniereActivite>900){
  derniereActivite=now;
  planifierRepos();
 }
 dernierSouris=e;
 if(!frame)frame=requestAnimationFrame(()=>{frame=0;viser(dernierSouris)});
};

const clic=(e)=>{
 if(!on||!racine)return;
 if(e.target&&e.target.closest&&e.target.closest('.m-bascule'))return;
 const now=performance.now();
 clics.push(now);
 while(clics.length&&now-clics[0]>2600)clics.shift();
 const dormait=racine.dataset.etat==='dort'||racine.dataset.etat==='baille';
 if(dormait)racine.dataset.etat='eveil';
 if(dormait){
  dire(pick(REVEIL),2400);
  if(surRobot(e))declencher('chatouille',1600,pick(CHATOUILLE));
  else declencher('saut',550,null);
  planifierRepos();
  return;
 }
 if(clics.length>=6){
  clics.length=0;
  declencher('agace',2900,pick(AGACE));
  planifierRepos();
  return;
 }
 if(surRobot(e)){
  declencher('chatouille',1600,pick(CHATOUILLE));
  planifierRepos();
  return;
 }
 const m=modeDeOnglet(ongletCourant());
 if(m!==mode){
  setMode(m,true);
  declencher('saut',500,null);
  planifierRepos();
  return;
 }
 const cible=e.target&&e.target.closest?e.target.closest('button,a,[role="button"]'):null;
 const label=cible?(cible.textContent||'').trim().toLowerCase():'';
 if(label.indexOf('lancer')>=0){
  declencher('lance',850,pick(LANCE));
 }else if(label.indexOf('test')>=0){
  declencher('teste',850,pick(TESTE));
 }else{
  declencher('saut',550,pick(GENERIQUES));
 }
 planifierRepos();
};

const ecrireOn=v=>{try{localStorage.setItem(CLE,v?'1':'0')}catch(e){}};

const appliquerOn=()=>{
 if(!racine)return;
 racine.classList.toggle('m-off',!on);
 bascule.textContent=on?'Robot : on':'Robot : off';
 bascule.setAttribute('aria-pressed',String(on));
 clearTimeout(reposTimer);
 clearTimeout(bailleTimer);
 clearTimeout(reactTimer);
 clearTimeout(bulleTimer);
 clearTimeout(bienvenueTimer);
 clearTimeout(gagTimer);
 if(on){
  document.addEventListener('click',clic);
  document.addEventListener('mousemove',souris,{passive:true});
  racine.dataset.etat='eveil';
  racine.dataset.react='none';
  setMode(modeDeOnglet(ongletCourant()),false);
  planifierRepos();
  planifierGag();
  viser(dernierSouris);
  bienvenueTimer=setTimeout(()=>{
   if(on&&racine)dire(pick(BIENVENUE[mode]||BIENVENUE.autre),3200);
  },700);
 }else{
  document.removeEventListener('click',clic);
  document.removeEventListener('mousemove',souris);
  racine.dataset.etat='dort';
  racine.dataset.react='none';
  if(bulle){bulle.classList.remove('m-visible');bulle.textContent=''}
  if(frame){cancelAnimationFrame(frame);frame=0}
  remettrePupilles();
 }
};

const init=()=>{
 if(document.getElementById('mascotte'))return;
 racine=document.createElement('div');
 racine.id='mascotte';
 racine.className='mascotte';
 racine.dataset.mode='autre';
 racine.dataset.etat='eveil';
 racine.dataset.react='none';
 racine.setAttribute('role','group');
 racine.setAttribute('aria-label','Mascotte robot');
 bascule=document.createElement('button');
 bascule.type='button';
 bascule.className='m-bascule';
 bascule.textContent='Robot : on';
 bascule.addEventListener('click',e=>{
  e.stopPropagation();
  on=!on;
  ecrireOn(on);
  appliquerOn();
 });
 racine.appendChild(bascule);
 const support=document.createElement('div');
 support.innerHTML=SVG;
 svg=support.firstChild;
 racine.appendChild(svg);
 bulle=document.createElement('div');
 bulle.className='m-bulle';
 bulle.setAttribute('aria-live','polite');
 racine.appendChild(bulle);
 document.body.appendChild(racine);
 pupilles=Array.prototype.slice.call(svg.querySelectorAll('.m-pupille'));
 mode=modeDeOnglet(ongletCourant());
 racine.dataset.mode=mode;
 appliquerOn();
};

if(document.body)init();
else document.addEventListener('DOMContentLoaded',init);
})();
