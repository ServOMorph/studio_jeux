const contenu = document.getElementById('content');
const taches = {};
const retours = {};
const brouillons = {};
let equipe = null;
let projets = [];
let vue = { page: 'jeux', id: null };

const esc = echapper;
const PAGES = { jeux: 'Jeux', tests: 'Tests', equipe: 'Équipe', studio: 'Studio', assets: 'Assets', design: 'Design', orchestrateur: 'Orchestrateur', manette: 'Manette', videos: 'Vidéos', radio: 'Radio', rd: 'R&D', consoles: 'Consoles', titrage: 'Titrage', prompts: 'Prompts', planning: 'Planning', miseenpage: 'Mise en page' };
const GROUPES = {
  jeux: ['jeux', 'tests', 'consoles'],
  creation: ['assets', 'design', 'titrage', 'videos', 'radio'],
  agents: ['orchestrateur', 'equipe', 'rd', 'prompts'],
  pilotage: ['planning', 'studio'],
  reglages: ['miseenpage', 'manette']
};
const dernierePageParGroupe = { jeux: 'jeux' };
const groupeDePage = page => Object.keys(GROUPES).find(groupe => GROUPES[groupe].includes(page)) || 'jeux';
const STATUTS = { new: 'nouveau', in_analysis: 'en analyse', waiting_validation: 'à valider', resolved: 'résolu', blocked: 'bloqué' };
const reponses = {};

const LIBELLES = { termine: 'terminé', en_cours: 'en cours', en_attente: 'en attente' };

function libelle(etat) {
  const cle = String(etat || '').trim().toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[\s-]+/g, '_');
  return LIBELLES[cle] || String(etat || '');
}

function titre(nom) {
  return esc(nom).replace(/_/g, '_<wbr>');
}

function enCours(id, action) {
  return taches[id]?.[action]?.etat === 'en_cours';
}

function date(iso) {
  return iso ? new Date(iso).toLocaleDateString('fr-FR') : '';
}

function liste(titre, elements, suite = () => '') {
  if (!elements.length) return '';
  return `<section class="box"><h2>${titre} (${elements.length})</h2><ul>${elements.map((x, i) => `<li>${marqueurs(x)}${suite(i)}</li>`).join('')}</ul></section>`;
}

function manuels(sections, id) {
  const document = id && referencesFiche[id]?.tests;
  return sections.map(s => `<h3>${document ? `<button class="link" data-ouvrir="${document}" data-projet="${esc(id)}" data-section="${esc(s.titre)}">${esc(s.titre)}</button>` : esc(s.titre)}</h3><div class="texte">${markdown(s.texte)}</div>`).join('');
}

function boutonGuider(p) {
  const n = p.etat.tests_manuels.length;
  return n ? `<button class="action" data-guider="${esc(p.id)}" data-nom="${esc(p.nom)}">Me guider (${n})</button>` : '';
}

function boutonTester(p) {
  return `<button class="action" data-action="tester" data-id="${esc(p.id)}" ${p.peut_tester && !enCours(p.id, 'tester') ? '' : 'disabled'}>&#9879; Tester</button>`;
}

function boutons(p, classe) {
  return `<button class="${classe}" data-action="lancer" data-id="${esc(p.id)}" ${p.peut_lancer && !enCours(p.id, 'lancer') ? '' : 'disabled'}>&#9654; Lancer</button>`
    + boutonTester(p);
}

function encart(t) {
  const nom = t.action === 'tester' ? 'Tests' : 'Lancement';
  if (t.erreur) return `<section class="notice result" role="status"><strong>${nom}</strong><br>${esc(t.erreur)}</section>`;
  let etat;
  if (t.etat === 'en_cours') etat = t.action === 'tester' ? 'en cours' : "en cours d'exécution";
  else if (t.expiree) etat = 'arrêtés, délai dépassé';
  else if (t.code_retour !== 0) etat = `échec (code ${t.code_retour})`;
  else etat = t.action === 'tester' ? 'terminé sans erreur (code 0)' : 'lancé, puis fermé (résultat non vérifié)';
  return `<section class="notice result" role="status" data-pli-bloc="sortie ${nom}"><strong>${nom} : ${etat}</strong>${t.tronquee ? '<p class="muted">Fin de la sortie seulement</p>' : ''}${t.sortie ? `<pre>${esc(t.sortie)}</pre>` : ''}</section>`;
}

function resultat(id) {
  return ['lancer', 'tester'].map(a => taches[id]?.[a]).filter(Boolean).map(encart).join('');
}

function carte(p) {
  const e = p.etat;
  const infos = [
    e.dernier_commit ? `Dernier commit : ${date(e.dernier_commit)}` : '',
    e.actions.length ? `Actions ouvertes : ${e.actions.length}` : '',
    e.tests_manuels.length ? `Tests manuels : ${e.tests_manuels.length}` : '',
    e.dossier_present ? '' : 'Dossier introuvable'
  ].filter(Boolean).map(esc).join(' &#183; ');
  const suivi = resultat(p.id);
  return `<article class="card"><h2>${titre(p.nom)}</h2><div class="visuel">`
    + (p.en_dev ? '<span class="en-dev">En cours de dev</span>' : '')
    + (p.image
      ? `<div class="art" role="img" aria-label="Capture du jeu" data-image="${esc(p.image)}"></div>`
      : '<div class="art sans-capture">Pas encore de capture</div>')
    + (suivi ? `<div class="suivi">${suivi}</div>` : '')
    + `</div><div class="boutons">${boutons(p, 'launch')}</div><p>${infos}</p><button class="link" data-detail="${esc(p.id)}">Voir la fiche &#8594;</button></article>`;
}

function ongletRetours(p) {
  const b = brouillons[p.id] || {};
  const r = retours[p.id] || {};
  const elements = (r.liste || []).slice().reverse().map(n => `<article class="box retour"><strong>${esc(n.titre)}</strong>`
    + `<p class="muted">${esc(n.date.replace('T', ' '))}</p>${markdown(n.texte)}`
    + n.reponses.map(m => `<div class="reponse"><strong>${m.role === 'assistant' ? 'Réponse' : 'Vous'} :</strong>${markdown(m.texte)}</div>`).join('')
    + `<label>Statut <select id="statut-${esc(n.id)}" data-statut="${esc(n.id)}" data-projet="${esc(p.id)}">${Object.entries(STATUTS).map(([cle, nom]) => `<option value="${cle}" ${cle === n.statut_code ? 'selected' : ''}>${nom}</option>`).join('')}</select></label>`
    + `<textarea id="reponse-${esc(n.id)}" data-reponse="${esc(n.id)}" maxlength="8000" aria-label="Votre réponse">${esc(reponses[n.id] || '')}</textarea>`
    + `<button class="action" data-repondre="${esc(n.id)}" data-projet="${esc(p.id)}">Répondre</button></article>`).join('');
  const destination = p.retours_jeu ? 'Transmis au fichier de retours du jeu.' : 'Conservé dans le studio, non transmis à une session.';
  return `<p class="notice">${destination}</p><form id="retour-form" data-id="${esc(p.id)}"><label for="retour-titre">Titre</label><input id="retour-titre" maxlength="64" value="${esc(b.titre || '')}">`
    + `<label for="retour-texte">Votre retour</label><textarea id="retour-texte" required maxlength="8000">${esc(b.texte || '')}</textarea>`
    + `<button class="action" ${r.envoi ? 'disabled' : ''}>Enregistrer le retour</button></form>`
    + (r.message ? `<p class="notice" role="status">${esc(r.message)}</p>` : '')
    + (r.erreur ? `<p class="notice" role="alert">${esc(r.erreur)}</p>` : '')
    + (r.liste && !elements ? '<p>Aucun retour pour le moment.</p>' : elements);
}

function pageEquipe() {
  if (!equipe) return '<article class="paper" data-ui="panneau"><h1>Équipe</h1><p>Lecture en cours.</p></article>';
  const blocs = equipe.map(a => {
    const activite = a.activite
      ? `<p><strong>${esc(libelle(a.activite.etat))}</strong> : ${esc(a.activite.tache || '')} <span class="muted">(depuis ${esc(a.activite.depuis || '')})</span></p>`
      : '<p>Aucune activité déclarée.</p>';
    return `<section class="box"><h2>${esc(a.agent.toUpperCase())}</h2>${markdown(a.role)}<h3>Tâche déclarée</h3>${activite}`
      + (a.actions.length ? `<h3 data-pli-replie>Actions ouvertes (${a.actions.length})</h3><ul>${a.actions.map(x => `<li>${marqueurs(x)}</li>`).join('')}</ul>` : '')
      + '</section>';
  });
  return `<article class="paper equipe" data-ui="panneau"><h1>Équipe</h1><div class="columns" data-ui="colonnes">${blocs.join('')}</div></article>`;
}

function fiche(p) {
  const e = p.etat;
  const description = [p.moteur, p.dossier, e.dernier_commit ? `dernier commit le ${date(e.dernier_commit)}` : ''].filter(Boolean);
  const onglet = ['retours', 'documents'].includes(vue.onglet) ? vue.onglet : 'apercu';
  const entete = `<article class="paper${onglet === 'documents' ? ' large' : ''}"><button class="back" data-page="jeux">&#8592; Retour aux jeux</button><h1>${titre(p.nom)}</h1>`
    + `<div class="onglets" role="tablist">${[['apercu', 'Aperçu'], ['documents', 'Documents'], ['retours', 'Retours']].map(([cle, nom]) => `<button class="action" role="tab" aria-selected="${cle === onglet}" data-onglet="${cle}">${nom}</button>`).join('')}</div>`;
  if (onglet === 'retours') return `${entete}${ongletRetours(p)}</article>`;
  if (onglet === 'documents') return `${entete}${vueDocuments(p.id)}</article>`;
  return entete
    + `<p>${description.map(esc).join(' &#183; ')}</p>${p.note ? `<p class="muted">${esc(p.note)}</p>` : ''}`
    + `<section><h2>Modes de jeu</h2><div class="box"><ol>${p.modes.map(m => `<li>${esc(m.nom)} : ${esc(m.valeur)}</li>`).join('')}</ol></div></section>`
    + `<p>${boutons(p, 'action')}</p>${resultat(p.id)}`
    + `<div class="columns">${liste('Actions ouvertes', e.actions, i => liensReferences(p.id, i))}${liste('À faire', e.a_faire)}</div>`
    + (e.tests_manuels.length ? `<h2>Tests manuels</h2><p>${boutonGuider(p)}</p>${manuels(e.tests_manuels, p.id)}` : '')
    + '</article>';
}

function tests() {
  const blocs = projets.filter(p => p.etat.tests_manuels.length || p.peut_tester).map(p =>
    `<h2>${titre(p.nom)}</h2><p>${boutonTester(p)}${boutonGuider(p)}`
    + `<button class="link" data-detail="${esc(p.id)}">Voir la fiche &#8594;</button></p>${resultat(p.id)}${manuels(p.etat.tests_manuels)}`);
  const horsJeux = '<h2>C-Studio et hors jeux</h2><p><button class="action" data-guider="c_studio" data-nom="C-Studio et hors jeux">Me guider</button></p>'
    + '<p class="muted">Contrôles de l\'appli elle-même et ceux qui ne sont rattachés à aucun jeu de la liste.</p>';
  return `<article class="paper" data-ui="panneau"><h1>Tests</h1>${blocs.join('')}${horsJeux}</article>`;
}

// Le panneau central defile a la place de la page : un nouveau rendu du meme ecran garde sa position.
let ecranAffiche = '';

function panneauCentral() {
  return contenu.querySelector(':scope > .paper');
}

function haut() {
  panneauCentral()?.scrollTo(0, 0);
  window.scrollTo(0, 0);
}

function ajuster() {
  const grand = innerWidth >= 1100 && innerHeight >= 560;
  const application = document.querySelector('.app');
  const echelle = Math.max(0.7, Math.min(innerWidth / 1920, innerHeight / 1080));
  document.documentElement.classList.toggle('ecran', grand);
  application.style.zoom = grand ? echelle : '';
  document.documentElement.style.setProperty('--inverse', grand ? 1 / echelle : 1);
  // Manette active : une bande est reservee au bandeau d'aide, sous l'application.
  const bandeau = document.documentElement.classList.contains('manette') ? 24 : 0;
  application.style.height = grand ? `${Math.floor((innerHeight - bandeau) / echelle) - 24}px` : '';
}

addEventListener('resize', ajuster);
ajuster();

// Une icone absente laisse le libelle de la page ; la deposer dans le dossier des images suffit.
document.querySelectorAll('.side img').forEach(image => {
  const verifier = () => image.parentElement.classList.toggle('sans-icone', !image.naturalWidth);
  image.addEventListener('load', verifier);
  image.addEventListener('error', verifier);
  if (image.complete) verifier();
});

// Ecran designe au chat : onglet, puis projet ouvert s'il y en a un.
function ecranCourant() {
  const page = vue.page === 'fiche' ? 'jeux' : vue.page;
  let element = vue.page === 'fiche' ? vue.id : '';
  if (page === 'assets' && typeof etatAssets !== 'undefined') element = etatAssets.projet;
  if (page === 'orchestrateur' && typeof orchestrateur !== 'undefined' && orchestrateur.ouvert?.type === 'tranche') element = `tranche-${orchestrateur.ouvert.cle}`;
  const nom = projets.find(p => p.id === element)?.nom || element.replace('tranche-', 'Tranche ');
  return { id: element ? `${page}/${element}` : page, titre: element ? `${PAGES[page]} : ${nom}` : PAGES[page] };
}

function signalerEcran() {
  window.dispatchEvent(new CustomEvent('ecran'));
}

function afficher() {
  signalerEcran();
  const ecran = `${vue.page}|${vue.id}|${vue.onglet}`;
  const nouvelEcran = ecran !== ecranAffiche;
  const position = ecran === ecranAffiche ? panneauCentral()?.scrollTop : 0;
  ecranAffiche = ecran;
  const actif = contenu.contains(document.activeElement) ? document.activeElement.id : '';
  const page = vue.page === 'fiche' ? 'jeux' : vue.page;
  const groupe = groupeDePage(page);
  dernierePageParGroupe[groupe] = page;
  document.getElementById('titre-page').textContent = PAGES[page] || 'Jeux';
  document.querySelectorAll('.side button[data-groupe]').forEach(b => {
    const actif = b.dataset.groupe === groupe;
    b.classList.toggle('active', actif);
    if (actif) b.setAttribute('aria-current', 'page');
    else b.removeAttribute('aria-current');
  });
  document.querySelectorAll('[data-ui="sous-onglets"] button[data-page]').forEach(b => {
    const courant = b.dataset.groupe === groupe;
    const choisi = courant && b.dataset.page === page;
    b.hidden = !courant;
    b.classList.toggle('active', choisi);
    b.setAttribute('aria-selected', String(choisi));
    if (choisi) b.setAttribute('aria-current', 'page');
    else b.removeAttribute('aria-current');
  });
  if (nouvelEcran && window.Fx?.tab) Fx.tab(contenu, document.querySelector('.side button.active'), document.getElementById('titre-page'));
  const lu = vue.page === 'design' ? 'design' : vue.page === 'fiche' && vue.onglet === 'documents' ? vue.id : '';
  if (lu && document.getElementById('documents')?.dataset.projet === lu) return;
  if (vue.page === 'fiche') contenu.innerHTML = fiche(projets.find(p => p.id === vue.id));
  else if (vue.page === 'tests') contenu.innerHTML = tests();
  else if (vue.page === 'equipe') contenu.innerHTML = pageEquipe();
  else if (vue.page === 'studio') contenu.innerHTML = pageStudio();
  else if (vue.page === 'design') contenu.innerHTML = pageDesign();
  else if (vue.page === 'videos') { if (!document.getElementById('videos-page')) { contenu.innerHTML = pageVideos(); dessinerVideos(); } }
  else if (vue.page === 'radio') { if (!document.getElementById('radio-page')) { contenu.innerHTML = pageRadio(); dessinerRadio(); } }
  else if (vue.page === 'orchestrateur') contenu.innerHTML = pageOrchestrateur();
  else if (vue.page === 'rd') { if (!document.getElementById('rd-page')) { contenu.innerHTML = pageRd(); dessinerRd(); } }
  else if (vue.page === 'consoles') { if (!document.getElementById('consoles-page')) { contenu.innerHTML = pageConsoles(); dessinerConsoles(); } }
  else if (vue.page === 'titrage') { if (!document.getElementById('titrage-page')) { contenu.innerHTML = pageTitrage(); dessinerTitrage(); } }
  else if (vue.page === 'prompts') { if (!document.getElementById('prompts-page')) { contenu.innerHTML = pagePrompts(); dessinerPrompts(); } }
  else if (vue.page === 'planning') { if (!document.getElementById('planning-page')) { contenu.innerHTML = pagePlanning(); dessinerPlanning(); } }
  else if (vue.page === 'miseenpage') { if (!document.getElementById('mep-page')) { contenu.innerHTML = pageMiseEnPage(); dessinerMiseEnPage(); } }
  else if (vue.page === 'manette') contenu.innerHTML = typeof pad !== 'undefined' ? pad.pageReglage() : '';
  else if (vue.page === 'assets') { if (!document.getElementById('assets-page')) contenu.innerHTML = pageAssets(); }
  else {
    const filtre = localStorage.getItem('en_dev') === '1';
    contenu.innerHTML = `<p class="filtre-jeux" data-ui="filtre"><button type="button" data-filtre-dev aria-pressed="${filtre}">En cours de dev</button></p>`
      + `<div class="cards" data-ui="cartes">${projets.filter(p => !filtre || p.en_dev).map(carte).join('')}</div>`;
  }
  contenu.querySelectorAll('[data-image]').forEach(n => { n.style.backgroundImage = `url("/img/${encodeURIComponent(n.dataset.image)}")`; });
  if (actif) document.getElementById(actif)?.focus();
  if (position) panneauCentral()?.scrollTo(0, position);
}

async function lireJson(url, options) {
  const reponse = await fetch(url, options);
  const corps = await reponse.json().catch(() => ({}));
  if (!reponse.ok) throw new Error(corps.erreur || `Erreur ${reponse.status}`);
  return corps;
}

async function chargerRetours(id) {
  const r = retours[id] ||= {};
  try {
    r.liste = await lireJson(`/api/projets/${encodeURIComponent(id)}/retours`);
    r.erreur = '';
  } catch (erreur) {
    r.erreur = erreur.message;
  }
  afficher();
}

async function chargerEquipe() {
  try {
    equipe = await lireJson('/api/equipe');
    afficher();
  } catch (erreur) {
    contenu.innerHTML = '<p class="paper">La page Équipe ne répond pas.</p>';
  }
}

async function ajouterRetour(id) {
  const r = retours[id] ||= {};
  if (r.envoi) return;
  Object.assign(r, { envoi: true, message: '', erreur: '' });
  afficher();
  try {
    await lireJson(`/api/projets/${encodeURIComponent(id)}/retours`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(brouillons[id] || {})
    });
    delete brouillons[id];
    r.message = 'Retour enregistré.';
    r.envoi = false;
    await chargerRetours(id);
  } catch (erreur) {
    Object.assign(r, { envoi: false, erreur: erreur.message });
    afficher();
  }
}

contenu.addEventListener('input', e => {
  const formulaire = e.target.closest('#retour-form');
  if (!formulaire) return;
  brouillons[formulaire.dataset.id] = {
    titre: formulaire.querySelector('#retour-titre').value,
    texte: formulaire.querySelector('#retour-texte').value
  };
});

contenu.addEventListener('submit', e => {
  e.preventDefault();
  if (e.target.id === 'retour-form') ajouterRetour(e.target.dataset.id);
});

async function charger() {
  try {
    projets = await lireJson('/api/projets');
    afficher();
  } catch (erreur) {
    contenu.innerHTML = '<p class="paper">Le serveur du studio ne répond pas.</p>';
  }
}

function placer(etat) {
  (taches[etat.projet] ||= {})[etat.action] = etat;
}

async function suivre(projet, action, tache) {
  try {
    const etat = await lireJson(`/api/taches/${tache}`);
    const connu = taches[projet]?.[action];
    if (connu?.id !== tache) return;
    const change = JSON.stringify(etat) !== JSON.stringify(connu);
    placer(etat);
    if (etat.etat === 'en_cours') {
      if (change) afficher();
      setTimeout(() => suivre(projet, action, tache), 1000);
    } else {
      await charger();
    }
  } catch (erreur) {
    placer({ projet, action, erreur: 'Suivi de la tâche perdu.' });
    afficher();
  }
}

async function reprendreTaches() {
  try {
    for (const etat of await lireJson('/api/taches')) {
      placer(etat);
      if (etat.etat === 'en_cours') suivre(etat.projet, etat.action, etat.id);
    }
    afficher();
  } catch (erreur) {
    console.error(erreur);
  }
}

async function executer(projet, action) {
  if (action === 'lancer' && !executer.direct && window.reserverVram && projets.find(p => p.id === projet)?.reserve_vram) {
    window.reserverVram(projet, {
      lance: tache => { placer({ projet, action, etat: 'en_cours', sortie: '', id: tache }); afficher(); suivre(projet, action, tache); },
      direct: () => { executer.direct = true; executer(projet, action).finally(() => { executer.direct = false; }); }
    });
    return;
  }
  placer({ projet, action, etat: 'en_cours', sortie: '' });
  afficher();
  try {
    const corps = await lireJson(`/api/projets/${encodeURIComponent(projet)}/${action}`, { method: 'POST' });
    taches[projet][action].id = corps.tache;
    suivre(projet, action, corps.tache);
  } catch (erreur) {
    placer({ projet, action, erreur: erreur.message });
    afficher();
  }
}

async function modifierRetour(projet, retour, operation, corps) {
  const r = retours[projet] ||= {};
  r.message = '';
  try {
    await lireJson(`/api/projets/${encodeURIComponent(projet)}/retours/${encodeURIComponent(retour)}/${operation}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(corps)
    });
    if (operation === 'reponses') delete reponses[retour];
    await chargerRetours(projet);
  } catch (erreur) {
    r.erreur = erreur.message;
    afficher();
  }
}

contenu.addEventListener('change', e => {
  const liste = e.target.closest('[data-statut]');
  if (liste) modifierRetour(liste.dataset.projet, liste.dataset.statut, 'statut', { statut: liste.value });
});

contenu.addEventListener('input', e => {
  if (e.target.dataset.reponse) reponses[e.target.dataset.reponse] = e.target.value;
});

contenu.addEventListener('click', e => {
  if (!e.target.closest('[data-filtre-dev]')) return;
  localStorage.setItem('en_dev', localStorage.getItem('en_dev') === '1' ? '' : '1');
  afficher();
});

document.addEventListener('click', e => {
  const cible = e.target.closest('[data-page],[data-groupe],[data-detail],[data-action],[data-onglet],[data-repondre]');
  if (!cible || cible.disabled) return;
  if (cible.dataset.groupe && !cible.dataset.page) {
    const page = dernierePageParGroupe[cible.dataset.groupe] || GROUPES[cible.dataset.groupe]?.[0];
    const bouton = page && document.querySelector(`[data-ui="sous-onglets"] [data-page="${page}"]`);
    if (bouton) bouton.click();
    return;
  }
  if (cible.dataset.repondre) {
    const texte = (reponses[cible.dataset.repondre] || '').trim();
    if (texte) modifierRetour(cible.dataset.projet, cible.dataset.repondre, 'reponses', { texte });
    return;
  }
  if (cible.dataset.action) { executer(cible.dataset.id, cible.dataset.action); return; }
  if (cible.dataset.onglet) {
    vue.onglet = cible.dataset.onglet;
    afficher();
    if (vue.onglet === 'retours') chargerRetours(vue.id);
    if (vue.onglet === 'documents') chargerDocuments(vue.id);
    return;
  }
  vue = cible.dataset.detail ? { page: 'fiche', id: cible.dataset.detail } : { page: cible.dataset.page, id: null };
  afficher();
  if (vue.page === 'fiche') chargerReferences(vue.id);
  if (vue.page === 'design') chargerDocuments('design');
  if (vue.page === 'equipe') chargerEquipe();
  if (vue.page === 'studio') chargerStudio();
  if (vue.page === 'assets') chargerAssets();
  if (vue.page === 'videos') chargerVideos();
  if (vue.page === 'radio') chargerRadio();
  if (vue.page === 'orchestrateur') chargerOrchestrateur();
  if (vue.page === 'rd') chargerRd();
  if (vue.page === 'consoles') chargerConsoles();
  if (vue.page === 'titrage') chargerTitrage();
  if (vue.page === 'prompts') chargerPrompts();
  if (vue.page === 'planning') chargerPlanning();
  if (vue.page === 'miseenpage') chargerMiseEnPage();
  haut();
});

async function afficherVersion() {
  try {
    const v = await lireJson('/api/version');
    if (v.commit) document.getElementById('version').textContent = `Version du ${date(v.date)} (${v.commit})`;
  } catch (erreur) {
    console.error(erreur);
  }
}

afficherVersion();
charger().then(reprendreTaches);
