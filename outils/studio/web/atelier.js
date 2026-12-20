// Onglet Assets : trouver, ouvrir (3D ou 2D), enregistrer une variante, la retrouver. Remplace assets.js.
const etatAssets = {
  projets: [], destinations: [], projet: '', categorie: '3d', texte: '', licence: '', dossier: '', format: '', tout: false,
  page: 1, parPage: 8, filtres: false, donnees: null, variantes: [], asset: null, message: '', demande: 0, versions: null,
  versionAsset: null, versionPage: 1, versionMulti: true
};
const editeur = { reglage: null, camera: null, section: 'vue', nom: '', variante: '', modele: null, image: null, pause: false, temps: 0, erreur: '', import: null, planche: null, joue: false, demande: 0 };
const LICENCES = { libre: 'licence libre confirmée', restreint: 'usage restreint', a_verifier: 'licence à vérifier', inconnue: 'licence inconnue' };
const ONGLETS = { '3d': '3D', '2d': '2D', son: 'Sons', variantes: 'Mes variantes', versions: 'Versions' };
const TEINTES = { '#ffffff': 'origine', '#ff8a80': 'rouge', '#ffd180': 'orange', '#ffff8d': 'jaune', '#b9f6ca': 'vert', '#82b1ff': 'bleu', '#d1a3ff': 'violet', '#808080': 'sombre' };
const CAMERA = () => ({ azimut: 30, elevation: 18, zoom: 1 });
const PREVISUALISABLES = ['glb', 'gltf'];

const apiAtelier = suite => `/api/atelier/${encodeURIComponent(etatAssets.projet)}${suite}`;
const urlMedia = a => `/api/assets/${encodeURIComponent(etatAssets.projet)}/fichier/${a.id}`;
const envoyer = (url, corps, methode = 'POST') => lireJson(url, { method: methode, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corps) });
const chargerModele = a => Atelier3D.charger(apiAtelier(`/modele/${a.id}`), uri => apiAtelier(`/modele/${a.id}/dependance?uri=${encodeURIComponent(uri)}`));
const reglage3d = () => ({ teinte: '#ffffff', echelle: 1, rotation: [0, 0, 0], animation: '', vitesse: 1 });
const bouton = (action, texte, plus = '') => `<button type="button" class="action" data-at="${action}" ${plus}>${texte}</button>`;
const option = (valeur, texte, choisie) => `<option value="${echapper(valeur)}" ${valeur === choisie ? 'selected' : ''}>${echapper(texte)}</option>`;

function pageAssets() {
  return '<article class="paper" id="assets-page" data-ui="panneau"><p>Lecture des fichiers en cours.</p></article>';
}

// Miniatures 3D : un seul contexte hors ecran, un modele a la fois.
const miniatures = { cache: new Map(), file: Promise.resolve(), vue: null };

function miniature(image) {
  const { id, reglage } = image.dataset;
  const cle = `${etatAssets.projet}|${id}|${reglage || ''}`;
  if (miniatures.cache.has(cle)) { image.src = miniatures.cache.get(cle); image.hidden = false; return; }
  miniatures.file = miniatures.file.then(async () => {
    if (!image.isConnected) return;
    try {
      if (!miniatures.vue) {
        const toile = document.createElement('canvas');
        toile.width = 240;
        toile.height = 180;
        miniatures.vue = new Atelier3D.Vue(toile);
      }
      miniatures.vue.montrer(await chargerModele({ id }));
      miniatures.vue.dessiner(reglage ? JSON.parse(reglage) : reglage3d(), CAMERA(), 0, false);
      miniatures.cache.set(cle, miniatures.vue.toile.toDataURL());
      image.src = miniatures.cache.get(cle);
      image.hidden = false;
    } catch (erreur) {
      image.parentElement.dataset.vide = 'aperçu impossible';
    }
  });
}

function apercuCarte(a, reglage) {
  if (a.categorie === '2d') return `<span class="at-image damier"><img loading="lazy" alt="" src="${urlMedia(a)}"></span>`;
  if (a.categorie === 'son') return '<span class="at-image" data-vide="son"></span>';
  if (PREVISUALISABLES.includes(a.extension) && !a.contenu) return `<span class="at-image"><img alt="" hidden data-mini data-id="${a.id}" data-reglage="${reglage ? echapper(JSON.stringify(reglage)) : ''}"></span>`;
  if (a.vignette && !a.contenu) return `<span class="at-image"><img loading="lazy" alt="" src="/api/assets/${encodeURIComponent(etatAssets.projet)}/vignette?chemin=${encodeURIComponent(a.chemin)}"></span>`;
  return `<span class="at-image" data-vide="${echapper(a.contenu || `format ${a.extension}`)}"></span>`;
}

function carteAtelier(a) {
  const media = a.categorie === 'son';
  const corps = `<strong title="${echapper(a.chemin)}">${echapper(a.nom)}</strong><span class="pastille licence-${a.licence.statut}">${LICENCES[a.licence.statut]}</span>`;
  if (media) return `<article class="at-carte"><audio controls preload="none" src="${urlMedia(a)}"></audio>${corps}</article>`;
  return `<button type="button" class="at-carte" data-at="ouvrir" data-id="${a.id}">${apercuCarte(a)}${corps}</button>`;
}

function carteVariante(v) {
  const image = v.categorie === '2d'
    ? `<span class="at-image damier"><img alt="" src="${apiAtelier(`/variantes/${v.id}/copie`)}?v=${v.date}"></span>`
    : apercuCarte({ id: v.asset, categorie: '3d', extension: v.chemin.split('.').pop().toLowerCase(), contenu: '' }, v.reglage);
  return `<button type="button" class="at-carte" data-at="variante" data-id="${v.id}">${image}<strong>${echapper(v.nom)}</strong><span>${echapper(v.chemin.split('/').pop())}</span></button>`;
}

function listeAssets() {
  const e = etatAssets;
  if (e.categorie === 'variantes') {
    const debut = (e.page - 1) * e.parPage;
    return e.variantes.length ? e.variantes.slice(debut, debut + e.parPage).map(carteVariante).join('') : '<p>Aucune variante enregistrée pour ce jeu.</p>';
  }
  if (!e.donnees) return '<p>Lecture des fichiers en cours.</p>';
  return e.donnees.total ? e.donnees.elements.map(carteAtelier).join('') : '<p>Aucun fichier ne correspond.</p>';
}

function pagination() {
  const e = etatAssets;
  const total = e.categorie === 'variantes' ? e.variantes.length : e.donnees?.total || 0;
  const pages = Math.max(1, Math.ceil(total / e.parPage));
  return `${bouton('page', 'Précédent', `data-pas="-1" ${e.page > 1 ? '' : 'disabled'}`)}<span>${total} élément(s), page ${e.page} sur ${pages}</span>${bouton('page', 'Suivant', `data-pas="1" ${e.page < pages ? '' : 'disabled'}`)}`;
}

function carteVersion(nom, v) {
  const image = v.apercu
    ? `<img loading="lazy" alt="" src="/api/versions-assets/${encodeURIComponent(nom)}/${v.indice}/apercu">`
    : '<span class="sans-image">pas d\'aperçu</span>';
  const date = v.date ? new Date(v.date).toLocaleString('fr-FR', { dateStyle: 'short', timeStyle: 'short' }) : 'date inconnue';
  return `<figure class="version"><div class="vignette">${image}</div><figcaption><strong>${echapper(v.modele)}</strong>`
    + `<span>${echapper(date)}</span><span class="muted">${echapper(v.source)}</span></figcaption></figure>`;
}

const VERSIONS_PAR_PAGE = 12;

function listeVersions() {
  const d = etatAssets.versions;
  if (!d) return '<p>Lecture des versions en cours.</p>';
  if (d.erreur) return `<p class="notice">${echapper(d.erreur)}</p>`;
  if (!d.assets.length) return '<p>Aucune version relevée (fichier de DESIGN absent ou vide).</p>';
  const e = etatAssets;
  const plusieurs = d.assets.filter(a => a.versions.length > 1).length;
  const releve = d.releve ? new Date(d.releve * 1000).toLocaleString('fr-FR', { dateStyle: 'short', timeStyle: 'short' }) : 'inconnu';
  const visibles = d.assets.filter(a => !e.versionMulti || a.versions.length > 1);
  const resume = `<p class="muted">${d.assets.length} assets, dont ${plusieurs} avec plusieurs versions &#183; relevé de DESIGN du ${echapper(releve)}</p>`;
  if (!visibles.length) return resume + '<p class="muted">Aucun asset avec plusieurs versions.</p>';
  const pages = Math.max(1, Math.ceil(visibles.length / VERSIONS_PAR_PAGE));
  e.versionPage = Math.max(1, Math.min(e.versionPage, pages));
  const debut = (e.versionPage - 1) * VERSIONS_PAR_PAGE;
  if (!visibles.some(a => a.nom === e.versionAsset)) e.versionAsset = visibles[debut].nom;
  const puces = visibles.slice(debut, debut + VERSIONS_PAR_PAGE).map(a => {
    const active = a.nom === e.versionAsset;
    return `<button type="button" class="at-versions-puce${active ? ' on' : ''}" data-at="version-asset" data-nom="${echapper(a.nom)}" aria-pressed="${active}">`
      + `<span>${echapper(a.nom)}</span><b>${a.versions.length}</b></button>`;
  }).join('');
  const choisie = visibles.find(a => a.nom === e.versionAsset);
  return resume
    + `<div class="at-versions-corps"><div class="at-versions-rail"><div class="at-versions-puces">${puces}</div>`
    + `<div class="at-versions-pager">${bouton('version-page', '&#9664;', `data-pas="-1" ${e.versionPage > 1 ? '' : 'disabled'}`)}`
    + `<span>${e.versionPage} / ${pages}</span>${bouton('version-page', '&#9654;', `data-pas="1" ${e.versionPage < pages ? '' : 'disabled'}`)}</div></div>`
    + `<div class="at-versions-detail"><h3 title="${echapper(choisie.nom)}">${echapper(choisie.nom)} (${choisie.versions.length} versions)</h3>`
    + `<div class="versions-rangee">${choisie.versions.map(v => carteVersion(choisie.nom, v)).join('')}</div></div></div>`;
}

async function lireVersions() {
  try {
    etatAssets.versions = await lireJson('/api/versions-assets');
  } catch (erreur) {
    etatAssets.versions = { erreur: erreur.message, assets: [] };
  }
  if (etatAssets.categorie === 'versions') afficherAssets();
}

function catalogue() {
  const e = etatAssets;
  const comptes = e.donnees?.comptes || {};
  const onglets = Object.entries(ONGLETS).map(([cle, nom]) => {
    const n = cle === 'variantes' ? e.variantes.length : comptes[cle];
    return bouton('categorie', `${nom}${n === undefined ? '' : ` (${n})`}`, `role="tab" aria-selected="${cle === e.categorie}" data-categorie="${cle}"`);
  }).join('');
  if (e.categorie === 'versions') {
    return `<div class="at-barre" role="tablist">${onglets}</div>`
      + `<div class="at-barre"><span>Les versions d'un même asset, côte à côte, de la plus ancienne à la plus récente.</span>`
      + `<button type="button" class="action at-versions-filtre${e.versionMulti ? ' on' : ''}" data-at="version-filtre" aria-pressed="${e.versionMulti}">Plusieurs versions seulement</button>`
      + `${bouton('actualiser', 'Actualiser')}</div>`
      + `<div class="at-versions" id="assets-versions">${listeVersions()}</div>`;
  }
  const filtres = e.filtres && e.categorie !== 'variantes'
    ? `<div class="at-barre at-filtres"><label>Licence <select id="at-licence">${option('', 'toutes', e.licence)}${Object.entries(LICENCES).map(([c, n]) => option(c, n, e.licence)).join('')}</select></label>`
      + `<label>Format <select id="at-format">${option('', 'tous', e.format)}${(e.donnees?.formats || []).map(f => option(f, f, e.format)).join('')}</select></label>`
      + `<label>Dossier <select id="at-dossier">${option('', 'tous', e.dossier)}${(e.donnees?.dossiers || []).map(d => option(d, d, e.dossier)).join('')}</select></label>`
      + `<label><input type="checkbox" id="at-tout" ${e.tout ? 'checked' : ''}> Tout le projet</label>${bouton('actualiser', 'Actualiser')}</div>`
    : '';
  const actifs = [e.licence, e.format, e.dossier, e.tout].filter(Boolean).length;
  return `<div class="at-barre" role="tablist">${onglets}</div>`
    + `<div class="at-barre"><select id="assets-projet" aria-label="Jeu">${e.projets.map(p => option(p.id, p.nom, e.projet)).join('')}</select>`
    + (e.categorie === 'variantes' ? '' : `<input id="assets-filtre" aria-label="Rechercher" placeholder="Rechercher un nom ou un dossier" value="${echapper(e.texte)}">${bouton('filtres', `Filtres${actifs ? ` (${actifs})` : ''}`, `aria-expanded="${e.filtres}"`)}`)
    + `</div>${filtres}`
    + (e.message ? `<p class="at-message" role="status">${echapper(e.message)}</p>` : '')
    + `<div class="at-grille" id="assets-liste">${listeAssets()}</div><div class="at-barre at-pages" id="at-pages">${pagination()}</div>`;
}

const champ = (cle, nom, valeur, mini, maxi, pas) => `<label>${nom}<input type="number" id="at-${cle.replace('.', '-')}" data-champ="${cle}" min="${mini}" max="${maxi}" step="${pas}" value="${valeur}"></label>`;

function teintes() {
  const r = editeur.reglage;
  return `<div class="at-teintes">${Object.entries(TEINTES).map(([c, n]) => `<button type="button" data-at="teinte" data-teinte="${c}" style="background:${c}" title="${n}" aria-label="Teinte ${n}" aria-pressed="${r.teinte === c}"></button>`).join('')}</div>`
    + `<label>Couleur libre<input type="color" id="at-couleur" data-champ="teinte" value="${r.teinte}"></label>`;
}

function sections() {
  const a = etatAssets.asset;
  const e = editeur;
  const r = e.reglage;
  const liste = [];
  if (a.categorie === '3d') {
    liste.push(['vue', 'Vue', `<div class="at-croix">${bouton('tourner', 'Gauche', 'data-azimut="-15"')}${bouton('tourner', 'Droite', 'data-azimut="15"')}${bouton('tourner', 'Haut', 'data-elevation="10"')}${bouton('tourner', 'Bas', 'data-elevation="-10"')}${bouton('zoom', 'Zoom +', 'data-zoom="1.25"')}${bouton('zoom', 'Zoom -', 'data-zoom="0.8"')}${bouton('recentrer', 'Recentrer')}</div><p>Souris : glisser pour tourner, molette pour zoomer.</p>`]);
    const animations = e.modele?.animations || [];
    liste.push(['animation', `Animations (${animations.length})`, animations.length
      ? `<label>Animation<select id="at-animation" data-champ="animation">${option('', 'pose de départ', r.animation)}${animations.map(x => option(x.nom, x.nom, r.animation)).join('')}</select></label>${champ('vitesse', 'Vitesse', r.vitesse, 0, 4, 0.25)}${bouton('pause', e.pause ? 'Reprendre' : 'Pause')}`
      : '<p>Ce modèle ne contient pas d\'animation.</p>']);
    liste.push(['taille', 'Échelle et orientation', champ('echelle', 'Échelle', r.echelle, 0.01, 100, 0.1) + ['X', 'Y', 'Z'].map((axe, i) => champ(`rotation.${i}`, `Rotation ${axe}`, r.rotation[i], -360, 360, 15)).join('') + '<p id="at-mesures"></p>']);
  } else {
    const c = r.recadrage;
    liste.push(['recadrage', 'Recadrage', `<div class="at-deux">${champ('recadrage.x', 'Gauche', c.x, 0, 100000, 1)}${champ('recadrage.y', 'Haut', c.y, 0, 100000, 1)}${champ('recadrage.l', 'Largeur', c.l, 1, 100000, 1)}${champ('recadrage.h', 'Hauteur', c.h, 1, 100000, 1)}</div>${bouton('entiere', 'Image entière')}<p>Souris : glisser sur l'image d'origine.</p>`]);
    liste.push(['taille', 'Taille de la copie', `${champ('largeur', 'Largeur', r.largeur, 1, 4096, 1)}${champ('hauteur', 'Hauteur', r.hauteur, 1, 4096, 1)}<div class="at-croix">${bouton('facteur', '&#247;2', 'data-facteur="0.5"')}${bouton('facteur', '&#215;1', 'data-facteur="1"')}${bouton('facteur', '&#215;2', 'data-facteur="2"')}</div>`]);
  }
  liste.push(['teinte', 'Teinte', teintes()]);
  if (a.categorie === '2d') {
    const p = e.planche;
    liste.push(['planche', 'Planche animée', `<div class="at-deux">${champ('planche.colonnes', 'Colonnes', p.colonnes, 1, 256, 1)}${champ('planche.lignes', 'Lignes', p.lignes, 1, 256, 1)}${champ('planche.images', 'Images', p.images, 1, 65536, 1)}${champ('planche.ips', 'Par seconde', p.ips, 1, 60, 1)}</div><div class="at-croix">${bouton('jouer', e.joue ? 'Arrêter' : 'Jouer')}${bouton('planche', 'Enregistrer le découpage')}</div>`]);
  }
  const l = a.licence;
  const chemin = echapper(a.chemin);
  let jeu = '';
  if (a.categorie === '3d') {
    jeu = `<div class="at-croix">${a.apercu ? bouton('godot', 'Voir dans Godot', 'data-route="voir"') + bouton('godot', 'Réglage Godot', 'data-route="reglage" title="Échelle et rotation arrondies à 90 degrés, pour la visionneuse Godot"') : ''}${a.apercu && !PREVISUALISABLES.includes(a.extension) && !a.contenu ? bouton('godot', 'Vignette Godot', 'data-route="vignette"') : ''}</div>`;
    if (l.statut === 'libre' && etatAssets.destinations.length) jeu += `<label>Importer vers<select id="assets-destination">${etatAssets.destinations.map(d => option(d, d, '')).join('')}</select></label>${bouton('import', 'Préparer l\'import')}`;
    if (e.import) jeu += `<p>Rien n'a été copié. Destination : ${echapper(e.import.destination)}${e.import.manquants.length ? `. Introuvables : ${echapper(e.import.manquants.join(', '))}` : ''}</p>${bouton('copier', 'Copier la commande')}`;
  }
  liste.push(['fichier', 'Fichier et licence', `<p title="${chemin}" class="at-court">${chemin}</p><p>${poids(a.taille)}, ${new Date(a.date * 1000).toLocaleDateString('fr-FR')}</p><p><span class="pastille licence-${l.statut}">${LICENCES[l.statut]}</span> ${echapper(l.fichier)}</p>${l.extrait ? `<p class="at-court">« ${echapper(l.extrait)} »</p>` : ''}${jeu}`]);
  return liste.map(([cle, titre, corps]) => `<section class="at-section"><button type="button" class="at-titre" data-at="section" data-section="${cle}" aria-expanded="${e.section === cle}">${titre}</button>${e.section === cle ? `<div class="at-corps">${corps}</div>` : ''}</section>`).join('');
}

function ficheEditeur() {
  const a = etatAssets.asset;
  const e = editeur;
  const scene = a.categorie === '3d'
    ? '<div class="at-scene" id="at-scene"></div>'
    : '<div class="at-scene at-scene2d"><figure><figcaption>Original</figcaption><canvas id="at-origine" class="damier"></canvas></figure><figure><figcaption id="at-titre-copie">Copie</figcaption><canvas id="at-resultat" class="damier"></canvas></figure></div>';
  return `<div class="at-barre">${bouton('fermer', 'Retour à la liste', 'data-asset="fermer"')}<h2 title="${echapper(a.chemin)}">${echapper(a.nom)}</h2></div>`
    + `<div class="at-editeur"><div class="at-gauche">${scene}<p class="at-message" id="at-message" role="status">${echapper(e.erreur || etatAssets.message)}</p></div>`
    + (e.reglage ? `<div class="at-panneau">${sections()}<div class="at-enregistrer"><input id="at-nom" aria-label="Nom de la variante" maxlength="60" placeholder="Nom de la variante" value="${echapper(e.nom)}">`
      + `<div class="at-croix">${bouton('enregistrer', e.variante ? 'Mettre à jour' : a.categorie === '2d' ? 'Exporter une copie' : 'Enregistrer la variante')}`
      + (e.variante ? bouton('nouvelle', 'Enregistrer à part') + bouton('supprimer', 'Supprimer') : '')
      + (e.variante && a.categorie === '2d' ? `<a class="action" href="${apiAtelier(`/variantes/${e.variante}/copie`)}?telecharger=1" download>Télécharger le PNG</a>` : '')
      + '</div></div></div>' : '') + '</div>';
}

let toile3d = null;
let vue3d = null;

function afficherAssets() {
  const page = document.getElementById('assets-page');
  if (vue.page !== 'assets' || !page) return;
  signalerEcran();
  const actif = document.activeElement?.id;
  page.innerHTML = etatAssets.asset ? ficheEditeur() : catalogue();
  if (actif) document.getElementById(actif)?.focus();
  if (!etatAssets.asset) {
    page.querySelectorAll('[data-mini]').forEach(miniature);
    ajusterGrille();
    return;
  }
  if (etatAssets.asset.categorie === '2d') dessiner2d();
  else if (toile3d && vue3d?.modele) document.getElementById('at-scene').append(toile3d);
}

// Autant de cartes que la place le permet : la page ne defile jamais.
function ajusterGrille() {
  const grille = document.getElementById('assets-liste');
  if (!grille || !grille.clientHeight) return;
  const colonnes = Math.max(1, Math.floor((grille.clientWidth + 8) / 158));
  const rangees = Math.max(1, Math.floor((grille.clientHeight + 8) / 168));
  grille.style.gridTemplateColumns = `repeat(${colonnes},minmax(0,1fr))`;
  grille.style.gridTemplateRows = `repeat(${rangees},minmax(0,1fr))`;
  const nombre = Math.min(60, colonnes * rangees);
  if (nombre === etatAssets.parPage) return;
  etatAssets.page = Math.floor((etatAssets.page - 1) * etatAssets.parPage / nombre) + 1;
  etatAssets.parPage = nombre;
  lireAssets();
}

async function lireAssets(actualiser = false, listeSeule = false) {
  const e = etatAssets;
  const demande = ++e.demande;
  const categorie = e.categorie === 'variantes' ? '3d' : e.categorie;
  const parametres = new URLSearchParams({ categorie, texte: e.texte, licence: e.licence, dossier: e.dossier, format: e.format, page: e.categorie === 'variantes' ? 1 : e.page, par_page: e.parPage });
  if (actualiser) parametres.set('actualiser', '1');
  if (e.tout) parametres.set('tout', '1');
  try {
    const [donnees, variantes] = await Promise.all([lireJson(apiAtelier(`?${parametres}`)), lireJson(apiAtelier('/variantes'))]);
    if (demande !== e.demande) return;
    e.donnees = donnees;
    e.variantes = variantes.variantes;
    if (e.categorie !== 'variantes') e.page = donnees.page;
    else e.page = Math.min(e.page, Math.max(1, Math.ceil(e.variantes.length / e.parPage)));
  } catch (erreur) {
    if (demande !== e.demande) return;
    e.donnees = { total: 0, page: 1, pages: 1, elements: [], comptes: {} };
    e.message = erreur.message;
    listeSeule = false;
  }
  if (e.asset) return;
  const liste = document.getElementById('assets-liste');
  if (listeSeule && liste) {
    liste.innerHTML = listeAssets();
    liste.querySelectorAll('[data-mini]').forEach(miniature);
    document.getElementById('at-pages').innerHTML = pagination();
  } else afficherAssets();
}

async function chargerAssets() {
  try {
    Object.assign(etatAssets, await lireJson('/api/assets'));
    etatAssets.projet ||= etatAssets.projets[0]?.id || '';
    afficherAssets();
    if (!etatAssets.asset && etatAssets.categorie !== 'versions') await lireAssets();
  } catch (erreur) {
    contenu.innerHTML = '<p class="paper">La page Assets ne répond pas.</p>';
  }
}

function recommencer(changement) {
  Object.assign(etatAssets, { donnees: null, page: 1, message: '', asset: null, versionAsset: null, versionPage: 1 }, changement);
  if (etatAssets.categorie === 'versions') etatAssets.versions = null;
  afficherAssets();
  if (etatAssets.categorie === 'versions') { lireVersions(); return; }
  lireAssets();
}

async function ouvrir(asset, variante = null) {
  const demande = ++editeur.demande;
  etatAssets.asset = asset;
  etatAssets.message = '';
  Object.assign(editeur, { reglage: null, camera: CAMERA(), section: asset.categorie === '3d' ? 'vue' : 'recadrage', nom: variante?.nom || '', variante: variante?.id || '', modele: null, image: null, pause: false, temps: 0, erreur: '', import: null, joue: false });
  const planche = asset.categorie === '2d' && asset.reglage?.colonnes ? asset.reglage : {};
  editeur.planche = { colonnes: 1, lignes: 1, images: 1, ips: 8, ...planche };
  afficherAssets();
  try {
    if (asset.categorie === '3d') {
      if (!PREVISUALISABLES.includes(asset.extension) || asset.contenu) {
        editeur.reglage = reglage3d();
        editeur.section = 'fichier';
        throw new Error(asset.contenu ? `Rien à afficher : ${asset.contenu}.` : `Le format ${asset.extension} ne s'affiche pas dans la page : utilisez la visionneuse Godot.`);
      }
      const modele = await chargerModele(asset);
      if (demande !== editeur.demande) return;
      if (!vue3d) {
        toile3d = document.createElement('canvas');
        toile3d.setAttribute('aria-label', 'Aperçu 3D du modèle');
        vue3d = new Atelier3D.Vue(toile3d);
      }
      vue3d.montrer(modele);
      editeur.modele = modele;
      editeur.reglage = variante ? structuredClone(variante.reglage) : reglage3d();
      afficherAssets();
      mesures();
      requestAnimationFrame(boucle3d);
    } else {
      const image = new Image();
      image.src = urlMedia(asset);
      await image.decode();
      if (demande !== editeur.demande) return;
      const l = image.naturalWidth || 256;
      const h = image.naturalHeight || 256;
      editeur.image = image;
      editeur.reglage = variante ? structuredClone(variante.reglage) : { recadrage: { x: 0, y: 0, l, h }, teinte: '#ffffff', largeur: Math.min(l, 4096), hauteur: Math.min(h, 4096) };
      afficherAssets();
    }
  } catch (erreur) {
    if (demande !== editeur.demande) return;
    if (vue3d) vue3d.modele = null;
    editeur.reglage ||= asset.categorie === '3d' ? reglage3d() : null;
    editeur.erreur = erreur.message || 'Ce fichier ne peut pas être affiché.';
    afficherAssets();
  }
}

function mesures() {
  const bloc = document.getElementById('at-mesures');
  if (!bloc || !editeur.modele) return;
  const { min, max } = editeur.modele.boite;
  const [l, h, p] = [0, 1, 2].map(i => ((max[i] - min[i]) * editeur.reglage.echelle).toFixed(2));
  bloc.textContent = `Dimensions : ${l} x ${h} x ${p} m (L x H x P)`;
}

let precedent = 0;

function boucle3d(instant) {
  if (!toile3d?.isConnected || !vue3d.modele) { precedent = 0; return; }
  if (precedent && !editeur.pause) editeur.temps += (instant - precedent) / 1000 * editeur.reglage.vitesse;
  precedent = instant;
  vue3d.dessiner(editeur.reglage, editeur.camera, editeur.temps);
  requestAnimationFrame(boucle3d);
}

function teinter(trait, largeur, hauteur, teinte) {
  if (teinte === '#ffffff') return;
  const points = trait.getImageData(0, 0, largeur, hauteur);
  const facteurs = [1, 3, 5].map(i => parseInt(teinte.slice(i, i + 2), 16) / 255);
  for (let i = 0; i < points.data.length; i += 4) for (let c = 0; c < 3; c++) points.data[i + c] *= facteurs[c];
  trait.putImageData(points, 0, 0);
}

let animationPlanche = 0;

function dessiner2d() {
  cancelAnimationFrame(animationPlanche);
  const origine = document.getElementById('at-origine');
  const resultat = document.getElementById('at-resultat');
  const { image, reglage: r, planche: p } = editeur;
  if (!origine || !image || !r) return;
  const l = image.naturalWidth || 256;
  const h = image.naturalHeight || 256;
  origine.width = l;
  origine.height = h;
  const fond = origine.getContext('2d');
  fond.drawImage(image, 0, 0, l, h);
  const c = r.recadrage;
  fond.lineWidth = Math.max(1, l / 200);
  fond.strokeStyle = '#ff2d55';
  fond.strokeRect(c.x, c.y, c.l, c.h);
  if (editeur.joue) {
    const cl = Math.max(1, Math.floor(l / p.colonnes));
    const ch = Math.max(1, Math.floor(h / p.lignes));
    const total = Math.max(1, Math.min(p.images, p.colonnes * p.lignes));
    resultat.width = cl;
    resultat.height = ch;
    const trait = resultat.getContext('2d');
    const depart = performance.now();
    const tracer = instant => {
      if (!resultat.isConnected) return;
      const n = Math.floor(Math.max(0, instant - depart) / 1000 * p.ips) % total;
      trait.clearRect(0, 0, cl, ch);
      trait.drawImage(image, (n % p.colonnes) * cl, Math.floor(n / p.colonnes) * ch, cl, ch, 0, 0, cl, ch);
      document.getElementById('at-titre-copie').textContent = `Image ${n + 1} sur ${total}, ${cl} x ${ch}`;
      animationPlanche = requestAnimationFrame(tracer);
    };
    animationPlanche = requestAnimationFrame(tracer);
    return;
  }
  const valide = c.x + c.l <= l && c.y + c.h <= h && r.largeur >= 1 && r.hauteur >= 1;
  resultat.width = valide ? r.largeur : 1;
  resultat.height = valide ? r.hauteur : 1;
  const trait = resultat.getContext('2d', { willReadFrequently: true });
  trait.imageSmoothingEnabled = r.largeur < c.l;
  if (valide) {
    trait.drawImage(image, c.x, c.y, c.l, c.h, 0, 0, r.largeur, r.hauteur);
    teinter(trait, r.largeur, r.hauteur, r.teinte);
  }
  document.getElementById('at-titre-copie').textContent = valide ? `Copie : ${r.largeur} x ${r.hauteur} px` : 'Le recadrage sort de l\'image';
}

function poids(octets) {
  return octets < 1024 * 1024 ? `${Math.ceil(octets / 1024)} Ko` : `${(octets / 1024 / 1024).toFixed(2)} Mo`;
}

function dire(texte) {
  etatAssets.message = texte;
  editeur.erreur = '';
  const bloc = document.getElementById('at-message');
  if (bloc) bloc.textContent = texte;
}

async function enregistrer(variante) {
  const a = etatAssets.asset;
  const nom = editeur.nom.trim() || `${a.nom.replace(/\.[^.]+$/, '')} ${etatAssets.variantes.filter(v => v.chemin === a.chemin).length + 1}`.slice(-60);
  const retour = await envoyer(apiAtelier('/variantes'), { asset: a.id, nom, reglage: editeur.reglage, variante });
  editeur.variante = retour.id;
  editeur.nom = retour.nom;
  etatAssets.variantes = (await lireJson(apiAtelier('/variantes'))).variantes;
  etatAssets.message = retour.copie ? 'Copie PNG exportée dans les données du studio ; l\'original est intact.' : 'Variante enregistrée dans « Mes variantes » ; l\'original est intact.';
  editeur.erreur = '';
  afficherAssets();
  mesures();
}

async function agirAsset(cible) {
  const d = cible.dataset;
  const e = editeur;
  const rafraichir = () => { afficherAssets(); mesures(); };
  switch (d.at) {
    case 'categorie': recommencer({ categorie: d.categorie, dossier: '', format: '' }); break;
    case 'filtres': etatAssets.filtres = !etatAssets.filtres; afficherAssets(); break;
    case 'actualiser':
      if (etatAssets.categorie === 'versions') { etatAssets.versions = null; afficherAssets(); await lireVersions(); break; }
      etatAssets.donnees = null; afficherAssets(); await lireAssets(true); break;
    case 'page': etatAssets.page += Number(d.pas); if (etatAssets.categorie === 'variantes') afficherAssets(); else await lireAssets(); break;
    case 'version-asset': etatAssets.versionAsset = d.nom; afficherAssets(); break;
    case 'version-page': etatAssets.versionPage += Number(d.pas); etatAssets.versionAsset = null; afficherAssets(); break;
    case 'version-filtre': etatAssets.versionMulti = !etatAssets.versionMulti; etatAssets.versionPage = 1; afficherAssets(); break;
    case 'ouvrir': await ouvrir(etatAssets.donnees.elements.find(a => a.id === d.id)); break;
    case 'variante': {
      const v = etatAssets.variantes.find(x => x.id === d.id);
      try {
        await ouvrir(await lireJson(apiAtelier(`/asset/${v.asset}`)), v);
      } catch (erreur) {
        etatAssets.message = erreur.message;
        afficherAssets();
      }
      break;
    }
    case 'fermer': e.demande++; etatAssets.asset = null; etatAssets.message = ''; afficherAssets(); await lireAssets(); break;
    case 'section': e.section = e.section === d.section ? '' : d.section; rafraichir(); break;
    case 'tourner': e.camera.azimut += Number(d.azimut || 0); e.camera.elevation = Math.max(-89, Math.min(89, e.camera.elevation + Number(d.elevation || 0))); break;
    case 'zoom': e.camera.zoom = Math.max(0.1, Math.min(8, e.camera.zoom * Number(d.zoom))); break;
    case 'recentrer': e.camera = CAMERA(); break;
    case 'pause': e.pause = !e.pause; rafraichir(); break;
    case 'teinte': e.reglage.teinte = d.teinte; rafraichir(); break;
    case 'entiere': e.reglage.recadrage = { x: 0, y: 0, l: e.image.naturalWidth, h: e.image.naturalHeight }; rafraichir(); break;
    case 'facteur': e.reglage.largeur = Math.max(1, Math.min(4096, Math.round(e.reglage.recadrage.l * d.facteur))); e.reglage.hauteur = Math.max(1, Math.min(4096, Math.round(e.reglage.recadrage.h * d.facteur))); rafraichir(); break;
    case 'jouer': e.joue = !e.joue; rafraichir(); break;
    case 'copier': navigator.clipboard.writeText(e.import.commande).then(() => dire('Commande copiée.'), () => dire('Copie refusée par le navigateur.')); break;
    default: await appeler(cible);
  }
}

async function appeler(cible) {
  const a = etatAssets.asset;
  const e = editeur;
  const projet = `/api/assets/${encodeURIComponent(etatAssets.projet)}`;
  cible.disabled = true;
  try {
    if (cible.dataset.at === 'enregistrer') await enregistrer(e.variante);
    else if (cible.dataset.at === 'nouvelle') { e.nom = e.nom === etatAssets.variantes.find(v => v.id === e.variante)?.nom ? '' : e.nom; await enregistrer(''); }
    else if (cible.dataset.at === 'supprimer') {
      await envoyer(apiAtelier(`/variantes/${e.variante}`), {}, 'DELETE');
      recommencer({ categorie: 'variantes', message: 'Variante supprimée.' });
    } else if (cible.dataset.at === 'planche') {
      await envoyer(`${projet}/planche`, { id: a.id, planche: e.planche });
      a.reglage = { ...e.planche };
      dire('Découpage enregistré dans le studio, pas dans le jeu.');
    } else if (cible.dataset.at === 'import') {
      e.import = await envoyer(`${projet}/import`, { chemin: a.chemin, jeu: document.getElementById('assets-destination').value });
      afficherAssets();
    } else if (cible.dataset.at === 'godot') {
      const route = cible.dataset.route;
      const corps = { chemin: a.chemin };
      if (route === 'reglage') corps.reglage = { echelle: e.reglage.echelle, rotation: e.reglage.rotation.map(v => ((Math.round(v / 90) % 4 + 4) % 4) * 90) };
      await envoyer(`${projet}/${route}`, corps);
      dire({ voir: 'Visionneuse Godot ouverte.', vignette: 'Vignette créée.', reglage: 'Réglage Godot enregistré dans le studio, pas dans le jeu.' }[route]);
    }
  } catch (erreur) {
    dire(erreur.message);
  }
  cible.disabled = false;
}

contenu.addEventListener('click', e => {
  const cible = e.target.closest('#assets-page [data-at]');
  if (cible && !cible.disabled) agirAsset(cible);
});

contenu.addEventListener('change', e => {
  const t = e.target;
  if (!t.closest('#assets-page')) return;
  if (t.id === 'assets-projet') recommencer({ projet: t.value, dossier: '', format: '' });
  else if (t.id === 'at-tout') recommencer({ tout: t.checked });
  else if (['at-licence', 'at-format', 'at-dossier'].includes(t.id)) recommencer({ [t.id.slice(3)]: t.value });
});

let attenteFiltre = 0;

contenu.addEventListener('input', e => {
  const t = e.target;
  if (t.id === 'assets-filtre') {
    etatAssets.texte = t.value;
    etatAssets.page = 1;
    clearTimeout(attenteFiltre);
    attenteFiltre = setTimeout(() => lireAssets(false, true), 250);
    return;
  }
  if (t.id === 'at-nom') { editeur.nom = t.value; return; }
  const cle = t.dataset.champ;
  if (!cle || !editeur.reglage) return;
  const [groupe, sous] = cle.split('.');
  let valeur = t.value;
  if (t.type === 'number') {
    valeur = Number(t.value);
    if (t.value === '' || valeur < Number(t.min) || valeur > Number(t.max)) return;
    if (editeur.image) valeur = Math.round(valeur);
  }
  if (groupe === 'planche') editeur.planche[sous] = valeur;
  else if (sous === undefined) editeur.reglage[groupe] = valeur;
  else editeur.reglage[groupe][sous] = valeur;
  if (groupe === 'recadrage' && (sous === 'l' || sous === 'h')) {
    editeur.reglage[sous === 'l' ? 'largeur' : 'hauteur'] = Math.max(1, Math.min(4096, valeur));
    const autre = document.getElementById(sous === 'l' ? 'at-largeur' : 'at-hauteur');
    if (autre) autre.value = valeur;
  }
  if (groupe === 'animation') editeur.temps = 0;
  if (editeur.image) dessiner2d();
  else mesures();
});

// Souris : rotation et zoom du modele, trace du recadrage.
let glisse = null;

function pointImage(e, toile) {
  const r = toile.getBoundingClientRect();
  const borne = (v, maxi) => Math.max(0, Math.min(maxi, Math.round(v)));
  return [borne((e.clientX - r.left) / r.width * toile.width, toile.width), borne((e.clientY - r.top) / r.height * toile.height, toile.height)];
}

contenu.addEventListener('pointerdown', e => {
  if (e.target === toile3d) glisse = { x: e.clientX, y: e.clientY };
  else if (e.target.id === 'at-origine') glisse = { origine: pointImage(e, e.target) };
  else return;
  e.preventDefault();
});

addEventListener('pointermove', e => {
  if (!glisse) return;
  if (glisse.origine) {
    const toile = document.getElementById('at-origine');
    if (!toile) return;
    const [x, y] = pointImage(e, toile);
    const [x0, y0] = glisse.origine;
    if (x === x0 || y === y0) return;
    const r = editeur.reglage;
    r.recadrage = { x: Math.min(x, x0), y: Math.min(y, y0), l: Math.abs(x - x0), h: Math.abs(y - y0) };
    r.largeur = Math.min(4096, r.recadrage.l);
    r.hauteur = Math.min(4096, r.recadrage.h);
    for (const [cle, valeur] of Object.entries({ ...Object.fromEntries(Object.entries(r.recadrage).map(([c, v]) => [`recadrage-${c}`, v])), largeur: r.largeur, hauteur: r.hauteur })) {
      const champSaisi = document.getElementById(`at-${cle}`);
      if (champSaisi) champSaisi.value = valeur;
    }
    dessiner2d();
    return;
  }
  editeur.camera.azimut += (e.clientX - glisse.x) * 0.5;
  editeur.camera.elevation = Math.max(-89, Math.min(89, editeur.camera.elevation + (e.clientY - glisse.y) * 0.5));
  glisse = { x: e.clientX, y: e.clientY };
});

addEventListener('pointerup', () => { glisse = null; });

contenu.addEventListener('wheel', e => {
  if (e.target !== toile3d) return;
  e.preventDefault();
  editeur.camera.zoom = Math.max(0.1, Math.min(8, editeur.camera.zoom * (e.deltaY < 0 ? 1.1 : 0.9)));
}, { passive: false });

let attenteTaille = 0;
new ResizeObserver(() => {
  clearTimeout(attenteTaille);
  attenteTaille = setTimeout(ajusterGrille, 150);
}).observe(contenu);
