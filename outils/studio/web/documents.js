const lecteurs = {};
const referencesFiche = {};
const GENRES = { image: 'image', maquette: 'maquette', texte: '' };

function lecteur(projet) {
  return lecteurs[projet] ||= {
    arbre: null, document: null, apercu: null, question: '', resultats: null, message: '', ouverts: new Set(), demande: 0, tout: false
  };
}

function urlDocuments(projet, suite = '') {
  return `/api/documents/${encodeURIComponent(projet)}${suite}`;
}

function boutonDocument(projet, d, texte) {
  return `<button class="link" data-doc="${d.id}" data-genre="${d.genre || 'texte'}" data-projet="${echapper(projet)}">${echapper(texte)}</button>`;
}

function arbreDocuments(projet) {
  const l = lecteur(projet);
  if (l.resultats !== null) {
    if (!l.resultats.length) return '<p>Aucun résultat.</p>';
    return `<p>${l.resultats.length} document(s)</p>` + l.resultats.map(r => `<div class="resultat">${boutonDocument(projet, r, r.chemin)}`
      + r.extraits.map(x => `<p class="muted">${echapper(x)}</p>`).join('') + '</div>').join('');
  }
  if (!l.arbre) return '<p>Lecture des fichiers en cours.</p>';
  const masques = l.arbre.masques
    ? `<p class="muted">${l.arbre.masques} document(s) masqué(s) (outillage et archives) : cochez « Tout le projet » pour les afficher.</p>`
    : '';
  if (!l.arbre.total) return `<p>Aucun document.</p>${masques}`;
  const groupes = l.arbre.groupes.map(g => {
    const cle = echapper(g.nom);
    const lignes = g.documents.map(d => `<li>${boutonDocument(projet, d, d.chemin)}${GENRES[d.genre] ? ` <span class="muted">${GENRES[d.genre]}</span>` : ''}</li>`).join('');
    return `<details data-groupe="${cle}" ${l.ouverts.has(g.nom) ? 'open' : ''}><summary>${cle} (${g.documents.length})</summary><ul>${lignes}</ul></details>`;
  }).join('');
  const resumes = l.arbre.resumes.map(r => `<p class="muted">${echapper(r.dossier)} : ${r.fichiers} fichiers, non détaillé.</p>`).join('');
  return masques + groupes + resumes;
}

function contenuDocument(projet) {
  const l = lecteur(projet);
  if (l.apercu) {
    const a = l.apercu;
    if (a.genre === 'image') {
      return `<p><strong>${echapper(a.chemin)}</strong></p><img class="damier" alt="${echapper(a.chemin)}" src="${urlDocuments(projet, `/${a.id}/image`)}">`;
    }
    return `<p><strong>${echapper(a.chemin)}</strong> <span class="muted">(cadre isolé)</span></p><iframe sandbox="allow-scripts" title="${echapper(a.chemin)}" src="${urlDocuments(projet, `/maquette/${a.id}/`)}"></iframe>`;
  }
  const d = l.document;
  if (!d) return '<p class="muted">Choisissez un document.</p>';
  const liens = { cibles: d.cibles, image: id => urlDocuments(projet, `/${id}/image`) };
  return `<p class="muted">${echapper(d.chemin)}${d.tronque ? ' (début seulement : fichier de plus de 1 Mo)' : ''}</p>`
    + (d.markdown ? markdown(d.texte, liens) : `<pre>${echapper(d.texte)}</pre>`);
}

function blocDocuments(projet) {
  const l = lecteur(projet);
  return `<form class="recherche" data-projet="${echapper(projet)}"><input id="documents-question" value="${echapper(l.question)}" placeholder="Rechercher dans les documents" aria-label="Rechercher dans les documents"><button class="action">Chercher</button>`
    + (projet === 'design' ? '' : `<label><input type="checkbox" id="documents-tout" ${l.tout ? 'checked' : ''}> Tout le projet</label>`)
    + `${l.resultats !== null ? '<button type="button" class="link" data-effacer>Arborescence</button>' : ''}<button type="button" class="link" data-relire>Actualiser</button></form>`
    + (l.message ? `<p class="notice" role="status">${echapper(l.message)}</p>` : '')
    + `<div class="lecteur"><nav class="arbre box">${arbreDocuments(projet)}</nav><section class="page-doc box">${contenuDocument(projet)}</section></div>`;
}

function vueDocuments(projet) {
  return `<div id="documents" data-projet="${echapper(projet)}">${blocDocuments(projet)}</div>`;
}

function pageDesign() {
  return `<article class="paper large" data-ui="panneau"><h1>Design</h1>${vueDocuments('design')}</article>`;
}

function redessiner(projet, ancre) {
  const bloc = document.getElementById('documents');
  if (!bloc || bloc.dataset.projet !== projet) return;
  const actif = document.activeElement?.id;
  const defilement = bloc.querySelector('.arbre')?.scrollTop || 0;
  bloc.innerHTML = blocDocuments(projet);
  bloc.querySelector('.arbre').scrollTop = defilement;
  if (actif) document.getElementById(actif)?.focus();
  if (ancre !== undefined) allerA(bloc.querySelector('.page-doc'), ancre);
}

function ancreDe(texte) {
  return texte.trim().toLowerCase().replace(/[^\p{L}\p{N} _-]/gu, '').replace(/ /g, '-');
}

function allerA(page, ancre) {
  const cible = ancre && [...page.querySelectorAll('h2,h3,h4,h5,h6')].find(t => ancreDe(t.textContent) === ancreDe(ancre));
  if (cible) { cible.scrollIntoView(); requestAnimationFrame(() => pages.montrer(cible)); }
  else page.scrollIntoView({ block: 'nearest' });
}

async function chargerDocuments(projet, actualiser = false) {
  const l = lecteur(projet);
  try {
    const parametres = new URLSearchParams();
    if (actualiser) parametres.set('actualiser', '1');
    if (l.tout) parametres.set('tout', '1');
    l.arbre = await lireJson(urlDocuments(projet, `?${parametres}`));
    if (l.arbre.groupes.length && !l.ouverts.size) l.ouverts.add(l.arbre.groupes[0].nom);
  } catch (erreur) {
    l.message = erreur.message;
  }
  redessiner(projet);
}

async function ouvrirDocument(projet, id, genre = 'texte', ancre = '') {
  const l = lecteur(projet);
  const demande = ++l.demande;
  l.message = '';
  if (genre !== 'texte') {
    const trouve = l.arbre?.groupes.flatMap(g => g.documents).find(d => d.id === id);
    l.apercu = trouve || null;
    redessiner(projet, '');
    return;
  }
  try {
    const d = await lireJson(urlDocuments(projet, `/${id}`));
    if (demande !== l.demande) return;
    Object.assign(l, { document: d, apercu: null });
  } catch (erreur) {
    l.message = 'Document introuvable : actualisez la liste.';
  }
  redessiner(projet, ancre);
}

async function chercher(projet) {
  const l = lecteur(projet);
  if (l.question.trim().length < 2) {
    l.message = 'Saisissez au moins deux caractères.';
    redessiner(projet);
    return;
  }
  try {
    l.resultats = await lireJson(urlDocuments(projet, `/recherche?${new URLSearchParams({ q: l.question, tout: l.tout ? '1' : '' })}`));
    l.message = '';
  } catch (erreur) {
    l.message = erreur.message;
  }
  redessiner(projet);
}

async function chargerReferences(projet) {
  try {
    referencesFiche[projet] = await lireJson(urlDocuments(projet, '/fiche'));
    if (vue.page === 'fiche' && vue.id === projet) afficher();
  } catch (erreur) {
    console.error(erreur);
  }
}

function liensReferences(projet, index) {
  return (referencesFiche[projet]?.actions[index] || [])
    .map(d => ` <button class="link" data-ouvrir="${d.id}" data-projet="${echapper(projet)}">${echapper(d.chemin)}</button>`).join('');
}

contenu.addEventListener('click', e => {
  const cible = e.target.closest('[data-doc],[data-ouvrir],[data-effacer],[data-relire]');
  if (!cible) return;
  e.preventDefault();
  if (cible.dataset.ouvrir) {
    const projet = cible.dataset.projet;
    vue.onglet = 'documents';
    afficher();
    chargerDocuments(projet).then(() => ouvrirDocument(projet, cible.dataset.ouvrir, 'texte', cible.dataset.section || ''));
    return;
  }
  const projet = document.getElementById('documents').dataset.projet;
  const l = lecteur(projet);
  if (cible.dataset.doc) { ouvrirDocument(projet, cible.dataset.doc, cible.dataset.genre, cible.dataset.ancre || ''); return; }
  if (cible.hasAttribute('data-effacer')) { Object.assign(l, { resultats: null, question: '' }); redessiner(projet); return; }
  Object.assign(l, { arbre: null, resultats: null });
  redessiner(projet);
  chargerDocuments(projet, true);
});

contenu.addEventListener('submit', e => {
  if (e.target.classList.contains('recherche')) chercher(e.target.dataset.projet);
});

contenu.addEventListener('input', e => {
  if (e.target.id === 'documents-question') lecteur(document.getElementById('documents').dataset.projet).question = e.target.value;
});

contenu.addEventListener('change', e => {
  if (e.target.id !== 'documents-tout') return;
  const projet = document.getElementById('documents').dataset.projet;
  const l = lecteur(projet);
  l.tout = e.target.checked;
  if (l.resultats !== null) chercher(projet);
  chargerDocuments(projet);
});

contenu.addEventListener('toggle', e => {
  const groupe = e.target.dataset?.groupe;
  if (groupe === undefined) return;
  const ouverts = lecteur(document.getElementById('documents').dataset.projet).ouverts;
  if (e.target.open) ouverts.add(groupe);
  else ouverts.delete(groupe);
}, true);
