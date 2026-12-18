const etatAssets = {
  projets: [], destinations: [], projet: '', categorie: '3d', filtre: '', tout: false, page: 1,
  donnees: null, message: '', import: null, apercu: null, demande: 0, versions: null
};
const LICENCES = { libre: 'licence libre confirmée', restreint: 'usage restreint', a_verifier: 'licence à vérifier', inconnue: 'licence inconnue' };
const ONGLETS = { '3d': '3D', '2d': '2D', son: 'Sons' };

function urlMedia(a) {
  return `/api/assets/${encodeURIComponent(etatAssets.projet)}/fichier/${a.id}`;
}

function carte3d(a) {
  const id = echapper(a.chemin);
  const image = a.vignette && !a.contenu
    ? `<img loading="lazy" alt="" src="/api/assets/${encodeURIComponent(etatAssets.projet)}/vignette?chemin=${encodeURIComponent(a.chemin)}">`
    : `<span class="sans-image">${a.contenu || 'pas de vignette'}</span>`;
  const reglage = a.reglage || { echelle: 1, rotation: [0, 0, 0] };
  const rotations = ['X', 'Y', 'Z'].map((axe, i) => `<label>${axe} <select data-rotation="${i}">${[0, 90, 180, 270].map(r => `<option ${reglage.rotation[i] === r ? 'selected' : ''}>${r}</option>`).join('')}</select></label>`).join('');
  const actions = a.apercu
    ? `<button class="action" data-asset="voir" data-chemin="${id}">Voir en 3D</button>${a.contenu ? '' : `<button class="action" data-asset="vignette" data-chemin="${id}">Vignette</button>`}`
    : '<span>Aperçu non pris en charge</span>';
  return {
    image: `<div class="vignette">${image}</div>`,
    corps: `<div class="reglage"><label>Échelle <input type="number" min="0.001" max="1000" step="any" value="${reglage.echelle}" data-echelle></label>${rotations}<button class="link" data-asset="reglage" data-chemin="${id}">Enregistrer le réglage</button></div>`
      + `<p>${actions}${a.licence.statut === 'libre' && etatAssets.destinations.length ? `<button class="link" data-asset="import" data-chemin="${id}">Préparer l'import</button>` : ''}</p>`
  };
}

function carte2d(a) {
  return {
    image: `<div class="vignette damier"><img loading="lazy" alt="" data-mesure="${a.extension}" src="${urlMedia(a)}"></div>`,
    corps: `<p data-infos></p><p><button class="action" data-asset="apercu" data-id="${a.id}">Agrandir / animer</button></p>`
  };
}

function carteSon(a) {
  return { image: '', corps: `<audio controls preload="metadata" src="${urlMedia(a)}"></audio><p data-infos></p>` };
}

function carteAsset(a) {
  const { image, corps } = { '3d': carte3d, '2d': carte2d, son: carteSon }[a.categorie](a);
  return `<article class="box asset">${image}<div class="details"><strong>${echapper(a.nom)}</strong>`
    + `<p class="muted">${echapper(a.dossier)} &#183; ${poids(a.taille)} &#183; ${new Date(a.date * 1000).toLocaleDateString('fr-FR')}</p>`
    + `<p><span class="pastille licence-${a.licence.statut}">${LICENCES[a.licence.statut]}</span> <span class="muted">${echapper(a.licence.fichier)}</span></p>`
    + (a.licence.extrait ? `<p class="muted extrait">« ${echapper(a.licence.extrait)} »</p>` : '')
    + `${corps}</div></article>`;
}

function poids(octets) {
  return octets < 1024 * 1024 ? `${Math.ceil(octets / 1024)} Ko` : `${(octets / 1024 / 1024).toFixed(2)} Mo`;
}

function lignesAssets() {
  const d = etatAssets.donnees;
  if (!d) return '<p>Lecture des fichiers en cours.</p>';
  const masques = d.masques
    ? `<p class="muted">${d.masques} fichier(s) masqué(s) (documentation, archives, extensions, tests, captures) : cochez « Tout le projet » pour les afficher.</p>`
    : '';
  if (!d.total) return `<p>Aucun fichier.</p>${masques}`;
  const pagination = d.pages > 1
    ? `<p class="reglage"><button class="action" data-asset="page" data-page-asset="${d.page - 1}" ${d.page > 1 ? '' : 'disabled'}>Précédent</button> page ${d.page} sur ${d.pages} <button class="action" data-asset="page" data-page-asset="${d.page + 1}" ${d.page < d.pages ? '' : 'disabled'}>Suivant</button></p>`
    : '';
  return `<p>${d.total} fichier(s)</p>${masques}${pagination}${d.elements.map(carteAsset).join('')}${pagination}`;
}

function panneauPlanche() {
  const a = etatAssets.apercu;
  if (!a) return '';
  const r = a.reglage || { colonnes: 1, lignes: 1, ips: 8 };
  const champ = (cle, nom, maximum) => `<label>${nom} <input type="number" min="1" max="${maximum}" value="${r[cle]}" data-planche="${cle}"></label>`;
  const images = r.images && r.images !== r.colonnes * r.lignes ? r.images : '';
  return `<section class="box" id="planche"><strong>${echapper(a.nom)}</strong> <button class="link" data-asset="fermer">Fermer</button>`
    + `<div class="reglage">${champ('colonnes', 'Colonnes', 256)}${champ('lignes', 'Lignes', 256)}<label>Nombre d'images <input type="number" min="1" value="${images}" placeholder="${r.colonnes * r.lignes}" data-planche="images"></label>${champ('ips', 'Images par seconde', 60)}`
    + `<label>Zoom <select id="planche-zoom">${[1, 2, 4, 8].map(z => `<option value="${z}" ${z === 2 ? 'selected' : ''}>&#215;${z}</option>`).join('')}</select></label>`
    + '<button class="action" data-asset="jouer">Jouer</button><button class="action" data-asset="arreter">Planche entière</button>'
    + '<button class="link" data-asset="planche">Enregistrer le réglage</button></div>'
    + '<p class="muted" id="planche-infos"></p><div class="planche-vue"><canvas class="damier"></canvas></div></section>';
}

function carteVersion(nom, v) {
  const image = v.apercu
    ? `<img loading="lazy" alt="" src="/api/versions-assets/${encodeURIComponent(nom)}/${v.indice}/apercu">`
    : '<span class="sans-image">pas d\'aperçu</span>';
  const date = v.date ? new Date(v.date).toLocaleString('fr-FR', { dateStyle: 'short', timeStyle: 'short' }) : 'date inconnue';
  return `<figure class="version"><div class="vignette">${image}</div><figcaption><strong>${echapper(v.modele)}</strong>`
    + `<span>${echapper(date)}</span><span class="muted">${echapper(v.source)}</span></figcaption></figure>`;
}

function listeVersions() {
  const d = etatAssets.versions;
  if (!d) return '<p>Lecture des versions en cours.</p>';
  if (d.erreur) return `<p class="notice">${echapper(d.erreur)}</p>`;
  if (!d.assets.length) return '<p>Aucune version relevée (fichier de DESIGN absent ou vide).</p>';
  const plusieurs = d.assets.filter(a => a.versions.length > 1);
  const section = a => `<h3${a.versions.length > 1 ? '' : ' data-pli-replie'}>${echapper(a.nom)} (${a.versions.length})</h3>`
    + `<div class="versions-rangee">${a.versions.map(v => carteVersion(a.nom, v)).join('')}</div>`;
  const releve = d.releve ? new Date(d.releve * 1000).toLocaleString('fr-FR', { dateStyle: 'short', timeStyle: 'short' }) : 'inconnu';
  return `<p class="muted">${d.assets.length} assets, dont ${plusieurs.length} avec plusieurs versions &#183; relevé de DESIGN du ${echapper(releve)}</p>`
    + d.assets.map(section).join('');
}

async function lireVersions() {
  try {
    etatAssets.versions = await lireJson('/api/versions-assets');
  } catch (erreur) {
    etatAssets.versions = { erreur: erreur.message, assets: [] };
  }
  if (etatAssets.categorie === 'versions') afficherAssets();
}

function pageAssets() {
  const e = etatAssets;
  const options = e.projets.map(p => `<option value="${echapper(p.id)}" ${p.id === e.projet ? 'selected' : ''}>${echapper(p.nom)}</option>`).join('');
  const comptes = e.donnees?.comptes;
  const onglets = Object.entries(ONGLETS).map(([cle, nom]) => `<button class="action" role="tab" aria-selected="${cle === e.categorie}" data-asset="categorie" data-categorie="${cle}">${nom}${comptes ? ` (${comptes[cle]})` : ''}</button>`).join('')
    + `<button class="action" role="tab" aria-selected="${e.categorie === 'versions'}" data-asset="categorie" data-categorie="versions">Versions</button>`;
  if (e.categorie === 'versions') {
    return `<article class="paper" id="assets-page"><h1>Assets</h1><div class="onglets" role="tablist">${onglets}</div>`
      + '<div class="reglage"><span>Les versions d\'un même asset, côte à côte, de la plus ancienne à la plus récente.</span>'
      + '<button class="link" data-asset="actualiser">Actualiser</button></div>' + listeVersions() + '</article>';
  }
  let destinations = '';
  if (e.categorie === '3d') {
    destinations = e.destinations.length
      ? `<label>Importer vers <select id="assets-destination">${e.destinations.map(d => `<option>${echapper(d)}</option>`).join('')}</select></label>`
      : '<span>Import : aucun jeu du studio ne peut recevoir d\'asset pour l\'instant.</span>';
  }
  const preparation = e.import
    ? `<section class="notice"><strong>Import préparé, rien n'a été copié.</strong> Destination : ${echapper(e.import.destination)}<pre>${echapper(e.import.commande)}</pre>${e.import.manquants.length ? `<p>Dépendances introuvables : ${echapper(e.import.manquants.join(', '))}</p>` : ''}</section>`
    : '';
  return `<article class="paper" id="assets-page"><h1>Assets</h1><div class="onglets" role="tablist">${onglets}</div>`
    + `<div class="reglage"><label>Jeu <select id="assets-projet">${options}</select></label>`
    + `<label>Filtre <input id="assets-filtre" value="${echapper(e.filtre)}"></label><label><input type="checkbox" id="assets-tout" ${e.tout ? 'checked' : ''}> Tout le projet</label>${destinations}`
    + '<button class="link" data-asset="actualiser">Actualiser</button></div>'
    + (e.message ? `<p class="notice" role="status">${echapper(e.message)}</p>` : '')
    + preparation + panneauPlanche() + `<section data-pli-bloc="Liste des assets"><strong>Liste des assets</strong><div id="assets-liste">${lignesAssets()}</div></section></article>`;
}

function afficherAssets() {
  if (vue.page !== 'assets') return;
  signalerEcran();
  const actif = document.activeElement?.id;
  const position = panneauCentral()?.id === 'assets-page' ? panneauCentral().scrollTop : 0;
  contenu.innerHTML = pageAssets();
  if (actif) document.getElementById(actif)?.focus();
  if (position) panneauCentral().scrollTo(0, position);
  if (etatAssets.apercu) dessinerPlanche(false);
}

async function lireAssets(actualiser = false, listeSeule = false) {
  const demande = ++etatAssets.demande;
  const parametres = new URLSearchParams({ categorie: etatAssets.categorie, filtre: etatAssets.filtre, page: etatAssets.page });
  if (actualiser) parametres.set('actualiser', '1');
  if (etatAssets.tout) parametres.set('tout', '1');
  try {
    const donnees = await lireJson(`/api/assets/${encodeURIComponent(etatAssets.projet)}?${parametres}`);
    if (demande !== etatAssets.demande) return;
    etatAssets.donnees = donnees;
    etatAssets.page = donnees.page;
  } catch (erreur) {
    if (demande !== etatAssets.demande) return;
    etatAssets.donnees = { total: 0, page: 1, pages: 1, elements: [], comptes: null };
    etatAssets.message = erreur.message;
    listeSeule = false;
  }
  const liste = document.getElementById('assets-liste');
  if (listeSeule && liste) liste.innerHTML = lignesAssets();
  else afficherAssets();
}

async function chargerAssets() {
  try {
    Object.assign(etatAssets, await lireJson('/api/assets'));
    etatAssets.projet ||= etatAssets.projets[0]?.id || '';
    afficherAssets();
    await lireAssets();
  } catch (erreur) {
    contenu.innerHTML = '<p class="paper">La page Assets ne répond pas.</p>';
  }
}

function recommencer(changement) {
  Object.assign(etatAssets, { donnees: null, page: 1, message: '', import: null, apercu: null }, changement);
  afficherAssets();
  if (etatAssets.categorie === 'versions') { lireVersions(); return; }
  lireAssets();
}

function saisiePlanche() {
  const valeur = {};
  document.querySelectorAll('#planche [data-planche]').forEach(c => { if (c.dataset.planche !== 'images' || c.value) valeur[c.dataset.planche] = Math.round(Number(c.value)); });
  return valeur;
}

let boucle = 0;
let joue = false;

function dessinerPlanche(jouer) {
  const bloc = document.getElementById('planche');
  if (!bloc) return;
  joue = jouer;
  cancelAnimationFrame(boucle);
  const toile = bloc.querySelector('canvas');
  const image = new Image();
  image.onload = () => {
    if (!toile.isConnected) return;
    cancelAnimationFrame(boucle);
    const depart = performance.now();
    const tracer = maintenant => {
      if (!toile.isConnected) return;
      const { colonnes, lignes, ips, images } = saisiePlanche();
      const cases = colonnes * lignes;
      const total = Math.min(Math.max(images || cases, 1), cases);
      document.querySelector('#planche [data-planche="images"]').placeholder = cases;
      const zoom = Number(document.getElementById('planche-zoom').value);
      const valide = colonnes >= 1 && lignes >= 1 && ips >= 1;
      const anime = joue && valide;
      const largeur = anime ? Math.max(1, Math.floor(image.naturalWidth / colonnes)) : image.naturalWidth || 256;
      const hauteur = anime ? Math.max(1, Math.floor(image.naturalHeight / lignes)) : image.naturalHeight || 256;
      if (toile.width !== largeur || toile.height !== hauteur) { toile.width = largeur; toile.height = hauteur; }
      toile.style.width = `${largeur * zoom}px`;
      const trait = toile.getContext('2d');
      trait.clearRect(0, 0, largeur, hauteur);
      const numero = anime ? Math.floor(Math.max(0, maintenant - depart) / 1000 * ips) % total : 0;
      const x = anime ? (numero % colonnes) * largeur : 0;
      const y = anime ? Math.floor(numero / colonnes) * hauteur : 0;
      trait.drawImage(image, x, y, largeur, hauteur, 0, 0, largeur, hauteur);
      const inexact = valide && (image.naturalWidth % colonnes || image.naturalHeight % lignes);
      document.getElementById('planche-infos').textContent = (anime ? `Image ${numero + 1} sur ${total}, ${largeur} x ${hauteur}` : 'Planche entière')
        + (inexact ? ' - le découpage ne tombe pas juste' : '');
      boucle = requestAnimationFrame(tracer);
    };
    boucle = requestAnimationFrame(tracer);
  };
  image.src = urlMedia(etatAssets.apercu);
}

function transparente(image) {
  const toile = document.createElement('canvas');
  toile.width = image.naturalWidth;
  toile.height = image.naturalHeight;
  const trait = toile.getContext('2d', { willReadFrequently: true });
  trait.drawImage(image, 0, 0);
  const points = trait.getImageData(0, 0, toile.width, toile.height).data;
  for (let i = 3; i < points.length; i += 4) if (points[i] < 255) return true;
  return false;
}

contenu.addEventListener('load', e => {
  const image = e.target;
  if (!image.dataset?.mesure) return;
  const infos = image.closest('.asset').querySelector('[data-infos]');
  if (!image.naturalWidth) { infos.textContent = 'Dimensions non déclarées'; return; }
  const alpha = image.dataset.mesure !== 'jpg' && transparente(image);
  infos.textContent = `${image.naturalWidth} x ${image.naturalHeight} px, ${alpha ? 'avec' : 'sans'} transparence`;
}, true);

contenu.addEventListener('loadedmetadata', e => {
  const infos = e.target.closest('.asset')?.querySelector('[data-infos]');
  if (infos && Number.isFinite(e.target.duration)) infos.textContent = `Durée : ${e.target.duration.toFixed(2)} s`;
}, true);

contenu.addEventListener('error', e => {
  const infos = e.target.closest?.('.asset')?.querySelector('[data-infos]');
  if (infos) infos.textContent = 'Fichier illisible par le navigateur';
}, true);

async function agirAsset(bouton) {
  const action = bouton.dataset.asset;
  if (action === 'categorie') { recommencer({ categorie: bouton.dataset.categorie }); return; }
  if (action === 'jouer' || action === 'arreter') { dessinerPlanche(action === 'jouer'); return; }
  if (action === 'fermer') { etatAssets.apercu = null; afficherAssets(); return; }
  if (action === 'apercu') {
    etatAssets.apercu = etatAssets.donnees.elements.find(a => a.id === bouton.dataset.id);
    etatAssets.message = '';
    afficherAssets();
    requestAnimationFrame(() => pages.montrer(document.getElementById('planche')));
    return;
  }
  if (action === 'page') {
    etatAssets.page = Number(bouton.dataset.pageAsset);
    await lireAssets();
    haut();
    return;
  }
  if (action === 'planche') {
    const planche = saisiePlanche();
    try {
      await lireJson(`/api/assets/${encodeURIComponent(etatAssets.projet)}/planche`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ id: etatAssets.apercu.id, planche })
      });
      etatAssets.apercu.reglage = planche;
      etatAssets.message = 'Réglage enregistré dans le studio, pas dans le jeu.';
      afficherAssets();
      dessinerPlanche(true);
    } catch (erreur) {
      cancelAnimationFrame(boucle);
      document.getElementById('planche-infos').textContent = erreur.message;
    }
    return;
  }
  etatAssets.message = '';
  etatAssets.import = null;
  if (action === 'actualiser') {
    if (etatAssets.categorie === 'versions') { etatAssets.versions = null; afficherAssets(); await lireVersions(); return; }
    etatAssets.donnees = null;
    etatAssets.apercu = null;
    afficherAssets();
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
  await lireAssets();
  if (action === 'import') haut();
}

contenu.addEventListener('click', e => {
  const bouton = e.target.closest('[data-asset]');
  if (bouton && !bouton.disabled) agirAsset(bouton);
});

contenu.addEventListener('change', e => {
  if (e.target.id === 'assets-projet') recommencer({ projet: e.target.value });
  if (e.target.id === 'assets-tout') recommencer({ tout: e.target.checked });
});

let attenteFiltre = 0;

contenu.addEventListener('input', e => {
  if (e.target.id !== 'assets-filtre') return;
  etatAssets.filtre = e.target.value;
  etatAssets.page = 1;
  clearTimeout(attenteFiltre);
  attenteFiltre = setTimeout(() => lireAssets(false, true), 250);
});
