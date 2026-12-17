const contenu = document.getElementById('content');
const taches = {};
const retours = {};
const brouillons = {};
let equipe = null;
let projets = [];
let vue = { page: 'jeux', id: null };

function esc(valeur) {
  return String(valeur).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function date(iso) {
  return iso ? new Date(iso).toLocaleDateString('fr-FR') : '';
}

function liste(titre, elements) {
  if (!elements.length) return '';
  return `<section class="box"><h2>${titre} (${elements.length})</h2><ul>${elements.map(x => `<li>${esc(x)}</li>`).join('')}</ul></section>`;
}

function manuels(sections) {
  return sections.map(s => `<h3>${esc(s.titre)}</h3><pre>${esc(s.texte)}</pre>`).join('');
}

function boutons(p, classe) {
  const enTest = taches[p.id]?.action === 'tester' && taches[p.id].etat === 'en_cours';
  return `<button class="${classe}" data-action="lancer" data-id="${esc(p.id)}" ${p.peut_lancer ? '' : 'disabled'}>&#9654; Lancer</button>`
    + `<button class="action" data-action="tester" data-id="${esc(p.id)}" ${p.peut_tester && !enTest ? '' : 'disabled'}>&#9879; Tester</button>`;
}

function resultat(id) {
  const t = taches[id];
  if (!t) return '';
  let titre = t.action === 'tester' ? 'Tests' : 'Lancement';
  if (t.erreur) return `<section class="notice result" role="status"><strong>${titre}</strong><br>${esc(t.erreur)}</section>`;
  if (t.etat === 'en_cours') titre += ' : en cours';
  else if (t.expiree) titre += ' : arrêtés, délai dépassé';
  else titre += t.code_retour === 0 ? ' : terminé sans erreur (code 0)' : ` : échec (code ${t.code_retour})`;
  return `<section class="notice result" role="status"><strong>${titre}</strong>${t.tronquee ? '<p class="muted">Fin de la sortie seulement</p>' : ''}<pre>${esc(t.sortie || '')}</pre></section>`;
}

function carte(p) {
  const e = p.etat;
  const infos = [
    e.dernier_commit ? `Dernier commit : ${date(e.dernier_commit)}` : '',
    e.actions.length ? `Actions ouvertes : ${e.actions.length}` : '',
    e.tests_manuels.length ? `Tests manuels : ${e.tests_manuels.length}` : '',
    e.dossier_present ? '' : 'Dossier introuvable'
  ].filter(Boolean).map(x => `<p>${esc(x)}</p>`).join('');
  return `<article class="card"><h2>${esc(p.nom)}</h2><div class="art" role="img" aria-label="Illustration d'ambiance" data-image="${esc(p.image)}"></div>`
    + `<div>${boutons(p, 'launch')}</div>${resultat(p.id)}${infos}<button class="link" data-detail="${esc(p.id)}">Voir la fiche &#8594;</button></article>`;
}

function ongletRetours(p) {
  const b = brouillons[p.id] || {};
  const r = retours[p.id] || {};
  const elements = (r.liste || []).slice().reverse().map(n => `<article class="box retour"><strong>${esc(n.titre)}</strong>`
    + `<p class="muted">${esc(n.date.replace('T', ' '))} &#183; ${esc(n.statut)}</p><p>${esc(n.texte)}</p>`
    + n.reponses.map(m => `<p><strong>${m.role === 'assistant' ? 'Réponse' : 'Vous'} :</strong> ${esc(m.texte)}</p>`).join('')
    + '</article>').join('');
  return `<form id="retour-form" data-id="${esc(p.id)}"><label for="retour-titre">Titre</label><input id="retour-titre" maxlength="64" value="${esc(b.titre || '')}">`
    + `<label for="retour-texte">Votre retour</label><textarea id="retour-texte" required maxlength="8000">${esc(b.texte || '')}</textarea>`
    + `<button class="action" ${r.envoi ? 'disabled' : ''}>Enregistrer le retour</button></form>`
    + (r.message ? `<p class="notice" role="status">${esc(r.message)}</p>` : '')
    + (r.erreur ? `<p class="notice" role="alert">${esc(r.erreur)}</p>` : '')
    + (r.liste && !elements ? '<p>Aucun retour pour le moment.</p>' : elements);
}

function pageEquipe() {
  if (!equipe) return '<article class="paper"><h1>Équipe</h1><p>Lecture en cours.</p></article>';
  const blocs = equipe.map(a => {
    const activite = a.activite
      ? `<p><strong>${esc(a.activite.etat || '')}</strong> : ${esc(a.activite.tache || '')} <span class="muted">(depuis ${esc(a.activite.depuis || '')})</span></p>`
      : '<p>Aucune activité déclarée.</p>';
    return `<section class="box"><h2>${esc(a.agent.toUpperCase())}</h2><p>${esc(a.role)}</p><h3>Tâche déclarée</h3>${activite}`
      + (a.actions.length ? `<h3>Actions ouvertes (${a.actions.length})</h3><ul>${a.actions.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : '')
      + '</section>';
  });
  return `<article class="paper"><h1>Équipe</h1><div class="columns">${blocs.join('')}</div></article>`;
}

function fiche(p) {
  const e = p.etat;
  const description = [p.moteur, p.dossier, e.dernier_commit ? `dernier commit le ${date(e.dernier_commit)}` : ''].filter(Boolean);
  const onglet = vue.onglet === 'retours' ? 'retours' : 'apercu';
  const entete = `<article class="paper"><button class="back" data-page="jeux">&#8592; Retour aux jeux</button><h1>${esc(p.nom)}</h1>`
    + `<div class="onglets" role="tablist">${[['apercu', 'Aperçu'], ['retours', 'Retours']].map(([cle, nom]) => `<button class="action" role="tab" aria-selected="${cle === onglet}" data-onglet="${cle}">${nom}</button>`).join('')}</div>`;
  if (onglet === 'retours') return `${entete}${ongletRetours(p)}</article>`;
  return entete
    + `<p>${description.map(esc).join(' &#183; ')}</p>${p.note ? `<p class="muted">${esc(p.note)}</p>` : ''}`
    + '<h2>Modes de jeu</h2><div class="box">Solo : à définir &#183; Écran scindé : à définir &#183; À distance (ZeroTier) : à définir &#183; Plus de joueurs : à définir</div>'
    + `<p>${boutons(p, 'action')}</p>${resultat(p.id)}`
    + `<div class="columns">${liste('Actions ouvertes', e.actions)}${liste('À faire', e.a_faire)}</div>`
    + (e.tests_manuels.length ? `<h2>Tests manuels</h2>${manuels(e.tests_manuels)}` : '')
    + '</article>';
}

function tests() {
  const blocs = projets.filter(p => p.etat.tests_manuels.length || p.peut_tester).map(p =>
    `<h2>${esc(p.nom)}</h2><p><button class="action" data-action="tester" data-id="${esc(p.id)}" ${p.peut_tester && taches[p.id]?.etat !== 'en_cours' ? '' : 'disabled'}>&#9879; Tester</button>`
    + `<button class="link" data-detail="${esc(p.id)}">Voir la fiche &#8594;</button></p>${resultat(p.id)}${manuels(p.etat.tests_manuels)}`);
  return `<article class="paper"><h1>Tests</h1>${blocs.join('')}</article>`;
}

function afficher() {
  const actif = contenu.contains(document.activeElement) ? document.activeElement.id : '';
  const page = vue.page === 'fiche' ? 'jeux' : vue.page;
  document.querySelectorAll('.tab').forEach(b => b.classList.toggle('active', b.dataset.page === page));
  if (vue.page === 'fiche') contenu.innerHTML = fiche(projets.find(p => p.id === vue.id));
  else if (vue.page === 'tests') contenu.innerHTML = tests();
  else if (vue.page === 'equipe') contenu.innerHTML = pageEquipe();
  else contenu.innerHTML = `<div class="cards">${projets.map(carte).join('')}</div>`;
  contenu.querySelectorAll('[data-image]').forEach(n => { n.style.backgroundImage = `url("/img/${encodeURIComponent(n.dataset.image)}")`; });
  if (actif) document.getElementById(actif)?.focus();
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
  ajouterRetour(e.target.dataset.id);
});

async function charger() {
  try {
    const reponse = await fetch('/api/projets');
    if (!reponse.ok) throw new Error(reponse.status);
    projets = await reponse.json();
    afficher();
  } catch (erreur) {
    contenu.innerHTML = '<p class="paper">Le serveur du studio ne répond pas.</p>';
  }
}

async function suivre(projet, tache) {
  try {
    const reponse = await fetch(`/api/taches/${tache}`);
    if (!reponse.ok) throw new Error(reponse.status);
    const etat = await reponse.json();
    if (taches[projet]?.id !== tache) return;
    const change = JSON.stringify(etat) !== JSON.stringify(taches[projet]);
    taches[projet] = etat;
    if (etat.etat === 'en_cours') {
      if (change) afficher();
      setTimeout(() => suivre(projet, tache), 1000);
    } else {
      await charger();
    }
  } catch (erreur) {
    taches[projet] = { action: taches[projet].action, erreur: 'Suivi de la tâche perdu.' };
    afficher();
  }
}

async function executer(projet, action) {
  taches[projet] = { action, etat: 'en_cours', sortie: '' };
  afficher();
  try {
    const reponse = await fetch(`/api/projets/${encodeURIComponent(projet)}/${action}`, { method: 'POST' });
    const corps = await reponse.json();
    if (!reponse.ok) throw new Error(corps.erreur);
    taches[projet].id = corps.tache;
    suivre(projet, corps.tache);
  } catch (erreur) {
    taches[projet] = { action, erreur: erreur.message };
    afficher();
  }
}

document.addEventListener('click', e => {
  const cible = e.target.closest('[data-page],[data-detail],[data-action],[data-onglet]');
  if (!cible || cible.disabled) return;
  if (cible.dataset.action) { executer(cible.dataset.id, cible.dataset.action); return; }
  if (cible.dataset.onglet) {
    vue.onglet = cible.dataset.onglet;
    afficher();
    if (vue.onglet === 'retours') chargerRetours(vue.id);
    return;
  }
  vue = cible.dataset.detail ? { page: 'fiche', id: cible.dataset.detail } : { page: cible.dataset.page, id: null };
  afficher();
  if (vue.page === 'equipe') chargerEquipe();
  window.scrollTo(0, 0);
});

charger();
