const etatAssets = { projets: [], destinations: [], projet: '', filtre: '', liste: null, message: '', import: null };
const LICENCES = { connue: 'licence trouvée', a_verifier: 'licence à vérifier', inconnue: 'licence inconnue' };
const AFFICHES_MAX = 100;

function lignesAssets() {
  if (etatAssets.liste === null) return '<p>Lecture des fichiers en cours.</p>';
  const filtre = etatAssets.filtre.toLowerCase();
  const trouves = etatAssets.liste.filter(a => a.chemin.toLowerCase().includes(filtre));
  if (!trouves.length) return '<p>Aucun modèle 3D.</p>';
  const lignes = trouves.slice(0, AFFICHES_MAX).map(a => {
    const id = echapper(a.chemin);
    const image = a.vignette && !a.contenu
      ? `<img loading="lazy" alt="" src="/api/assets/${encodeURIComponent(etatAssets.projet)}/vignette?chemin=${encodeURIComponent(a.chemin)}">`
      : `<span class="sans-image">${a.contenu || 'pas de vignette'}</span>`;
    const reglage = a.reglage || { echelle: 1, rotation: [0, 0, 0] };
    const rotations = ['X', 'Y', 'Z'].map((axe, i) => `<label>${axe} <select data-rotation="${i}">${[0, 90, 180, 270].map(r => `<option ${reglage.rotation[i] === r ? 'selected' : ''}>${r}</option>`).join('')}</select></label>`).join('');
    const actions = a.apercu
      ? `<button class="action" data-asset="voir" data-chemin="${id}">Voir en 3D</button>${a.contenu ? '' : `<button class="action" data-asset="vignette" data-chemin="${id}">Vignette</button>`}`
      : '<span>Aperçu non pris en charge</span>';
    return `<article class="box asset"><div class="vignette">${image}</div><div class="details"><strong>${echapper(a.nom)}</strong>`
      + `<p class="muted">${echapper(a.dossier)} &#183; ${(a.taille / 1024 / 1024).toFixed(2)} Mo &#183; ${new Date(a.date * 1000).toLocaleDateString('fr-FR')}</p>`
      + `<p><span class="pastille licence-${a.licence.statut}">${LICENCES[a.licence.statut]}</span> <span class="muted">${echapper(a.licence.fichier)}</span></p>`
      + `<div class="reglage"><label>Échelle <input type="number" min="0.001" max="1000" step="any" value="${reglage.echelle}" data-echelle></label>${rotations}<button class="link" data-asset="reglage" data-chemin="${id}">Enregistrer le réglage</button></div>`
      + `<p>${actions}${a.licence.statut === 'connue' && etatAssets.destinations.length ? `<button class="link" data-asset="import" data-chemin="${id}">Préparer l'import</button>` : ''}</p></div></article>`;
  }).join('');
  const reste = trouves.length > AFFICHES_MAX ? `<p class="notice">${AFFICHES_MAX} fichiers affichés sur ${trouves.length} : précisez le filtre.</p>` : '';
  return `<p>${trouves.length} fichier(s)</p>${reste}${lignes}`;
}

function pageAssets() {
  const options = etatAssets.projets.map(p => `<option value="${echapper(p.id)}" ${p.id === etatAssets.projet ? 'selected' : ''}>${echapper(p.nom)}</option>`).join('');
  const destinations = etatAssets.destinations.map(d => `<option>${echapper(d)}</option>`).join('');
  const preparation = etatAssets.import
    ? `<section class="notice"><strong>Import préparé, rien n'a été copié.</strong> Destination : ${echapper(etatAssets.import.destination)}<pre>${echapper(etatAssets.import.commande)}</pre>${etatAssets.import.manquants.length ? `<p>Dépendances introuvables : ${echapper(etatAssets.import.manquants.join(', '))}</p>` : ''}</section>`
    : '';
  return `<article class="paper"><h1>Assets 3D</h1><div class="reglage"><label>Jeu <select id="assets-projet">${options}</select></label>`
    + `<label>Filtre <input id="assets-filtre" value="${echapper(etatAssets.filtre)}"></label>`
    + (etatAssets.destinations.length
      ? `<label>Importer vers <select id="assets-destination">${destinations}</select></label>`
      : '<span>Import : aucun jeu du studio ne peut recevoir d\'asset pour l\'instant.</span>')
    + '<button class="link" data-asset="actualiser">Relire les fichiers</button></div>'
    + (etatAssets.message ? `<p class="notice" role="status">${echapper(etatAssets.message)}</p>` : '')
    + preparation + `<div id="assets-liste">${lignesAssets()}</div></article>`;
}

async function lireAssets(actualiser) {
  const projet = etatAssets.projet;
  try {
    const liste = await lireJson(`/api/assets/${encodeURIComponent(projet)}${actualiser ? '?actualiser=1' : ''}`);
    if (projet !== etatAssets.projet) return;
    etatAssets.liste = liste;
  } catch (erreur) {
    etatAssets.liste = [];
    etatAssets.message = erreur.message;
  }
  if (vue.page === 'assets') afficher();
}

async function chargerAssets() {
  try {
    Object.assign(etatAssets, await lireJson('/api/assets'));
    etatAssets.projet ||= etatAssets.projets[0]?.id || '';
    afficher();
    await lireAssets(false);
  } catch (erreur) {
    contenu.innerHTML = '<p class="paper">La page Assets ne répond pas.</p>';
  }
}

async function agirAsset(bouton) {
  const action = bouton.dataset.asset;
  etatAssets.message = '';
  etatAssets.import = null;
  if (action === 'actualiser') {
    etatAssets.liste = null;
    afficher();
    await lireAssets(true);
    return;
  }
  const corps = { chemin: bouton.dataset.chemin };
  if (action === 'reglage') {
    const bloc = bouton.closest('.reglage');
    corps.reglage = {
      echelle: Number(bloc.querySelector('[data-echelle]').value),
      rotation: [...bloc.querySelectorAll('[data-rotation]')].map(s => Number(s.value))
    };
  }
  if (action === 'import') corps.jeu = document.getElementById('assets-destination').value;
  bouton.disabled = true;
  try {
    const reponse = await lireJson(`/api/assets/${encodeURIComponent(etatAssets.projet)}/${action}`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corps)
    });
    if (action === 'import') etatAssets.import = reponse;
    else etatAssets.message = { voir: 'Visionneuse ouverte.', vignette: 'Vignette créée.', reglage: 'Réglage enregistré dans le studio, pas dans le jeu.' }[action];
  } catch (erreur) {
    etatAssets.message = erreur.message;
  }
  await lireAssets(false);
  if (action === 'import') window.scrollTo(0, 0);
}

contenu.addEventListener('click', e => {
  const bouton = e.target.closest('[data-asset]');
  if (bouton && !bouton.disabled) agirAsset(bouton);
});

contenu.addEventListener('change', e => {
  if (e.target.id !== 'assets-projet') return;
  Object.assign(etatAssets, { projet: e.target.value, liste: null, message: '', import: null });
  afficher();
  lireAssets(false);
});

contenu.addEventListener('input', e => {
  if (e.target.id !== 'assets-filtre') return;
  etatAssets.filtre = e.target.value;
  document.getElementById('assets-liste').innerHTML = lignesAssets();
});
