// Onglet Titrage : repertoire des polices generees par Qwen, modification et reutilisation.
const titrage = {
  donnees: null, erreur: '', chargement: false, police: null, titre: '', fond: 'sombre',
  demandes: null, demandesErreur: '', action: '', form: { texte: '', direction: '', nom: '' },
  statut: '', envoi: false, confirmation: null, envoiEtat: false, chargementBadge: false
};

const TITRAGE_ETATS = { a_faire: 'à faire', fait: 'fait', abandonne: 'abandonné' };
const TITRAGE_TYPES = {
  nouveau_titre: 'Nouveau titre',
  modifier_police: 'Modifier la police',
  nouvelle_police: 'Nouvelle police',
  regenerer_police: 'Régénérer la police'
};
const TITRAGE_ETATS_POLICE = { a_valider: 'à valider', validee: 'validée', invalidee: 'invalidée' };

function pageTitrage() {
  return '<article class="paper titrage" id="titrage-page" data-ui="panneau"><h1>Titrage</h1>'
    + '<div id="titrage-corps" class="titrage-corps">Lecture en cours.</div></article>';
}

function noeudTitrage(nom, classe, texte) {
  const noeud = document.createElement(nom);
  if (classe) noeud.className = classe;
  if (texte !== undefined) noeud.textContent = texte;
  return noeud;
}

function etatPolice(police) {
  return police.etat || 'a_valider';
}

function policesParEtat(etat) {
  return (titrage.donnees?.polices || []).filter(p => etatPolice(p) === etat);
}

function nombreAValider() {
  if (typeof titrage.donnees?.a_valider === 'number') return titrage.donnees.a_valider;
  return policesParEtat('a_valider').length;
}

function majPastilleTitrage(nombre) {
  const bouton = document.querySelector('[data-ui="sous-onglets"] [data-page="titrage"]');
  if (!bouton) return;
  let pastille = bouton.querySelector('.titrage-a-valider');
  if (!nombre) {
    if (pastille) pastille.remove();
    return;
  }
  if (!pastille) {
    pastille = noeudTitrage('span', 'pastille titrage-a-valider');
    pastille.style.position = 'absolute';
    pastille.style.bottom = '2px';
    pastille.style.right = '2px';
    pastille.style.background = '#d8321c';
    pastille.style.color = '#fff';
    pastille.style.boxShadow = '0 0 0 2px #011a37';
    pastille.style.pointerEvents = 'none';
    bouton.append(pastille);
  }
  pastille.textContent = String(nombre);
  pastille.setAttribute('aria-label', `${nombre} police${nombre > 1 ? 's' : ''} à valider`);
}

async function chargerBadgeTitrage() {
  if (titrage.chargementBadge) return;
  titrage.chargementBadge = true;
  try {
    const donnees = await lireJson('/api/titrages');
    const polices = Array.isArray(donnees?.polices) ? donnees.polices : [];
    const nombre = typeof donnees?.a_valider === 'number'
      ? donnees.a_valider
      : polices.filter(p => etatPolice(p) === 'a_valider').length;
    majPastilleTitrage(nombre);
  } catch (erreur) {
    console.error(erreur);
  }
  titrage.chargementBadge = false;
}

function policeCourante() {
  return (titrage.donnees?.polices || []).find(p => p.numero === titrage.police) || null;
}

function titreCourant() {
  return (policeCourante()?.titres || []).find(t => t.cle === titrage.titre) || null;
}

function imageTitre(titre, hauteur) {
  const image = noeudTitrage('img');
  image.src = titre.image;
  image.alt = '';
  image.loading = 'lazy';
  image.style.maxWidth = '100%';
  image.style.height = `${hauteur}px`;
  image.style.objectFit = 'contain';
  image.style.pointerEvents = 'none';
  return image;
}

function exemplesPolice(police) {
  const zone = noeudTitrage('div');
  zone.style.display = 'flex';
  zone.style.flexWrap = 'wrap';
  zone.style.gap = '6px';
  zone.style.margin = '6px 0';
  const presents = (police.titres || []).filter(t => t.present);
  if (!presents.length) {
    zone.append(noeudTitrage('span', 'muted', 'Aucune image disponible'));
    return zone;
  }
  for (const titre of presents.slice(0, 3)) {
    const image = imageTitre(titre, 64);
    image.style.border = '1px solid #bd8f47';
    image.style.borderRadius = '4px';
    image.style.background = titrage.fond === 'sombre' ? '#10151c' : '#f6f0e2';
    image.title = titre.texte || titre.cle;
    zone.append(image);
  }
  if (presents.length > 3) {
    zone.append(noeudTitrage('span', 'muted', `+ ${presents.length - 3} autres titres`));
  }
  return zone;
}

function carteValidation(police) {
  const carte = noeudTitrage('article', 'card');
  carte.style.textAlign = 'left';
  const nom = noeudTitrage('strong', '', police.nom || `Police ${police.numero}`);
  nom.style.fontSize = '24px';
  carte.append(nom);
  if (police.direction) {
    const direction = noeudTitrage('p', 'muted', police.direction);
    direction.style.fontStyle = 'italic';
    carte.append(direction);
  }
  carte.append(exemplesPolice(police));
  carte.append(noeudTitrage('p', 'muted',
    `${police.nombre} titre${police.nombre > 1 ? 's' : ''} · ${TITRAGE_ETATS_POLICE[etatPolice(police)] || etatPolice(police)}`));
  const actions = noeudTitrage('p');
  actions.style.display = 'flex';
  actions.style.flexWrap = 'wrap';
  actions.style.gap = '10px';
  actions.style.marginTop = '8px';
  const valider = noeudTitrage('button', 'action', 'Valider');
  valider.type = 'button';
  valider.dataset.titrageValider = String(police.numero);
  valider.disabled = titrage.envoiEtat;
  valider.style.fontSize = '18px';
  valider.style.padding = '10px 26px';
  const invalider = noeudTitrage('button', 'action', 'Invalider');
  invalider.type = 'button';
  invalider.dataset.titrageInvalider = String(police.numero);
  invalider.disabled = titrage.envoiEtat;
  invalider.style.fontSize = '18px';
  invalider.style.padding = '10px 26px';
  actions.append(valider, invalider);
  carte.append(actions);
  if (titrage.confirmation?.police === police.numero) {
    const boite = noeudTitrage('div', 'box');
    boite.style.marginTop = '8px';
    boite.append(noeudTitrage('p', '',
      `Confirmer l'invalidation de « ${police.nom || `Police ${police.numero}`} » ? `
      + "Elle disparaîtra de l'onglet et une régénération sera demandée à DESIGN."));
    const etiquette = noeudTitrage('label', '', 'Motif (facultatif, 300 caractères au plus)');
    etiquette.htmlFor = 'titrage-motif';
    const champ = noeudTitrage('input');
    champ.id = 'titrage-motif';
    champ.type = 'text';
    champ.maxLength = 300;
    champ.value = titrage.confirmation.motif || '';
    champ.setAttribute('autocomplete', 'off');
    boite.append(etiquette, champ);
    const boutons = noeudTitrage('p');
    const confirmer = noeudTitrage('button', 'action', "Confirmer l'invalidation");
    confirmer.type = 'button';
    confirmer.dataset.titrageConfirmer = String(police.numero);
    confirmer.disabled = titrage.envoiEtat;
    const annuler = noeudTitrage('button', 'link', 'Annuler');
    annuler.type = 'button';
    annuler.dataset.titrageAnnuler = '1';
    boutons.append(confirmer, annuler);
    boite.append(boutons);
    carte.append(boite);
  }
  return carte;
}

function carteRepertoire(police) {
  const carte = noeudTitrage('button', 'card');
  carte.type = 'button';
  carte.dataset.titragePolice = String(police.numero);
  carte.style.textAlign = 'left';
  carte.append(noeudTitrage('strong', '', police.nom || `Police ${police.numero}`));
  const direction = noeudTitrage('span', 'muted', police.direction || '');
  direction.style.display = 'block';
  direction.style.whiteSpace = 'nowrap';
  direction.style.overflow = 'hidden';
  direction.style.textOverflow = 'ellipsis';
  carte.append(direction);
  const exemple = (police.titres || []).find(t => t.cle === police.exemple);
  if (exemple?.present) carte.append(imageTitre(exemple, 170));
  else carte.append(noeudTitrage('span', 'muted', exemple ? `${exemple.texte} (image manquante)` : 'Aucun titre'));
  carte.append(noeudTitrage('span', 'muted', `${police.nombre} titre${police.nombre > 1 ? 's' : ''}`));
  return carte;
}

function sectionAValiderTitrage() {
  const aValider = policesParEtat('a_valider');
  const details = noeudTitrage('details');
  if (aValider.length) details.open = true;
  const resume = noeudTitrage('summary', '', `À valider (${aValider.length})`);
  resume.style.fontWeight = 'bold';
  resume.style.fontSize = '24px';
  resume.style.cursor = 'pointer';
  details.append(resume);
  if (!aValider.length) {
    details.append(noeudTitrage('p', 'muted', 'Aucune police à valider.'));
  } else {
    const cartes = noeudTitrage('div', 'titrage-cartes');
    for (const police of aValider) cartes.append(carteValidation(police));
    details.append(cartes);
  }
  return details;
}

function sectionRepertoireTitrage() {
  const section = noeudTitrage('section');
  section.append(noeudTitrage('h2', '', 'Répertoire'));
  const validees = policesParEtat('validee');
  if (!validees.length) {
    section.append(noeudTitrage('p', 'muted', 'Aucune police validée.'));
    return section;
  }
  const cartes = noeudTitrage('div', 'titrage-cartes');
  for (const police of validees) cartes.append(carteRepertoire(police));
  section.append(cartes);
  return section;
}

function dessinerTitrageEntree(zone) {
  if (titrage.statut) {
    const statut = noeudTitrage('p', 'notice', titrage.statut);
    statut.setAttribute('role', 'status');
    zone.append(statut);
  }
  if (titrage.erreur) {
    const erreur = noeudTitrage('p', 'notice', titrage.erreur);
    erreur.setAttribute('role', 'alert');
    zone.append(erreur);
  }
  const polices = titrage.donnees?.polices || [];
  if (!polices.length && !titrage.erreur) {
    zone.append(noeudTitrage('p', 'muted', 'Aucune police générée.'));
  }
  zone.append(sectionAValiderTitrage());
  zone.append(sectionRepertoireTitrage());
  zone.append(sectionDemandesTitrage());
}

function formulaireTitrage(police) {
  if (!titrage.action) return null;
  const formulaire = noeudTitrage('form');
  formulaire.id = 'titrage-form';
  if (titrage.action === 'titre') {
    const etiquette = noeudTitrage('label', '', 'Nouveau texte (60 caractères au plus)');
    etiquette.htmlFor = 'titrage-texte';
    const champ = noeudTitrage('input');
    champ.id = 'titrage-texte';
    champ.type = 'text';
    champ.maxLength = 60;
    champ.value = titrage.form.texte;
    champ.setAttribute('autocomplete', 'off');
    formulaire.append(etiquette, champ);
  } else if (titrage.action === 'police') {
    const etiquette = noeudTitrage('label', '', 'Nouvelle direction artistique (600 caractères au plus)');
    etiquette.htmlFor = 'titrage-direction';
    const champ = noeudTitrage('textarea');
    champ.id = 'titrage-direction';
    champ.maxLength = 600;
    champ.value = titrage.form.direction;
    formulaire.append(etiquette, champ);
  } else {
    const etiquetteNom = noeudTitrage('label', '', 'Nom de la nouvelle police (120 caractères au plus)');
    etiquetteNom.htmlFor = 'titrage-nom';
    const nom = noeudTitrage('input');
    nom.id = 'titrage-nom';
    nom.type = 'text';
    nom.maxLength = 120;
    nom.value = titrage.form.nom;
    nom.setAttribute('autocomplete', 'off');
    const etiquetteDirection = noeudTitrage('label', '', 'Direction artistique (600 caractères au plus)');
    etiquetteDirection.htmlFor = 'titrage-direction';
    const direction = noeudTitrage('textarea');
    direction.id = 'titrage-direction';
    direction.maxLength = 600;
    direction.value = titrage.form.direction;
    formulaire.append(etiquetteNom, nom, etiquetteDirection, direction);
  }
  const envoyer = noeudTitrage('button', 'action', 'Envoyer la demande');
  envoyer.type = 'submit';
  envoyer.disabled = titrage.envoi;
  formulaire.append(envoyer);
  return formulaire;
}

function panneauTitre(titre) {
  const panneau = noeudTitrage('section', 'box');
  const entete = noeudTitrage('p');
  const nom = noeudTitrage('strong', '', titre.texte || titre.cle);
  nom.style.fontSize = '22px';
  entete.append(nom);
  panneau.append(entete);
  if (titre.present) {
    const image = imageTitre(titre, 260);
    image.style.display = 'block';
    image.style.margin = '8px auto';
    image.style.padding = '8px';
    image.style.background = titrage.fond === 'sombre' ? '#10151c' : '#f6f0e2';
    panneau.append(image);
  } else {
    panneau.append(noeudTitrage('p', 'notice', `Image manquante : ${titre.texte || titre.cle}`));
  }
  panneau.append(noeudTitrage('pre', '', titre.prompt || ''));
  const boutons = noeudTitrage('p');
  const copier = noeudTitrage('button', 'action', 'Copier le prompt');
  copier.type = 'button';
  copier.dataset.titrageCopier = titre.cle;
  const fermer = noeudTitrage('button', 'link', 'Fermer');
  fermer.type = 'button';
  fermer.dataset.titrageFermer = '1';
  boutons.append(copier, fermer);
  panneau.append(boutons);
  return panneau;
}

function descriptionDemande(demande) {
  if (demande.type === 'nouveau_titre') return `Police ${demande.police} : « ${demande.texte || ''} »`;
  if (demande.type === 'modifier_police') return `Police ${demande.police} : ${demande.direction || ''}`;
  if (demande.type === 'regenerer_police') {
    const motif = demande.motif ? ` — Motif : ${demande.motif}` : '';
    return `Police ${demande.police} : ${demande.nom || ''}${motif}`;
  }
  return `${demande.nom || ''} : ${demande.direction || ''}`;
}

function sectionDemandesTitrage() {
  const section = noeudTitrage('section');
  section.append(noeudTitrage('h2', '', 'Demandes'));
  const zone = noeudTitrage('div');
  if (titrage.demandes === null) {
    zone.textContent = titrage.demandesErreur ? 'Demandes indisponibles.' : 'Lecture en cours.';
  } else if (!titrage.demandes.length) {
    zone.textContent = 'Aucune demande.';
  } else {
    const liste = noeudTitrage('ul');
    for (const demande of titrage.demandes) {
      const element = noeudTitrage('li');
      const entete = noeudTitrage('p');
      entete.append(noeudTitrage('strong', '', TITRAGE_TYPES[demande.type] || demande.type));
      entete.append(noeudTitrage('span', 'muted',
        ` · ${TITRAGE_ETATS[demande.etat] || demande.etat} · ${demande.date || ''}`));
      element.append(entete);
      element.append(noeudTitrage('p', '', descriptionDemande(demande)));
      liste.append(element);
    }
    zone.append(liste);
  }
  section.append(zone);
  return section;
}

function dessinerTitragePolice(zone, police) {
  const retour = noeudTitrage('button', 'back', '← Toutes les polices');
  retour.type = 'button';
  retour.dataset.titrageRetour = '1';
  zone.append(retour);
  const nom = noeudTitrage('strong', '', police.nom || `Police ${police.numero}`);
  nom.style.fontSize = '28px';
  zone.append(nom);
  if (police.direction) zone.append(noeudTitrage('p', 'muted', police.direction));
  const actions = noeudTitrage('p');
  for (const [cle, libelle] of [
    ['titre', 'Écrire un nouveau titre avec cette police'],
    ['police', 'Modifier cette police'],
    ['nouvelle', 'Créer une police à partir de celle-ci']
  ]) {
    const bouton = noeudTitrage('button', 'action', libelle);
    bouton.type = 'button';
    bouton.dataset.titrageAction = cle;
    actions.append(bouton);
  }
  zone.append(actions);
  const formulaire = formulaireTitrage(police);
  if (formulaire) zone.append(formulaire);
  if (titrage.statut) {
    const statut = noeudTitrage('p', 'notice', titrage.statut);
    statut.setAttribute('role', 'status');
    zone.append(statut);
  }
  if (titrage.erreur) {
    const erreur = noeudTitrage('p', 'notice', titrage.erreur);
    erreur.setAttribute('role', 'alert');
    zone.append(erreur);
  }
  const bascule = noeudTitrage('button', 'link', titrage.fond === 'sombre' ? 'Fond clair' : 'Fond sombre');
  bascule.type = 'button';
  bascule.dataset.titrageFond = '1';
  bascule.setAttribute('aria-pressed', String(titrage.fond === 'clair'));
  zone.append(bascule);
  const grille = noeudTitrage('div');
  grille.style.display = 'grid';
  grille.style.gridTemplateColumns = 'repeat(auto-fill,minmax(200px,1fr))';
  grille.style.gap = '10px';
  grille.style.padding = '12px';
  grille.style.borderRadius = '8px';
  grille.style.background = titrage.fond === 'sombre' ? '#10151c' : '#f6f0e2';
  grille.style.color = titrage.fond === 'sombre' ? '#fadba4' : '#011a37';
  for (const titre of police.titres || []) {
    const bouton = noeudTitrage('button');
    bouton.type = 'button';
    bouton.dataset.titrageTitre = titre.cle;
    bouton.style.display = 'flex';
    bouton.style.flexDirection = 'column';
    bouton.style.alignItems = 'center';
    bouton.style.gap = '6px';
    bouton.style.padding = '8px';
    bouton.style.background = 'transparent';
    bouton.style.border = '1px solid currentColor';
    bouton.style.borderRadius = '6px';
    bouton.style.color = 'inherit';
    if (titre.present) bouton.append(imageTitre(titre, 90));
    else bouton.append(noeudTitrage('span', '', `${titre.texte || titre.cle} (image manquante)`));
    bouton.append(noeudTitrage('span', '', titre.texte || titre.cle));
    bouton.setAttribute('aria-label', `${titre.texte || titre.cle}${titre.present ? '' : ', image manquante'}`);
    grille.append(bouton);
  }
  zone.append(grille);
  const courant = titreCourant();
  if (courant) zone.append(panneauTitre(courant));
  zone.append(sectionDemandesTitrage());
}

function dessinerTitrage() {
  const zone = document.getElementById('titrage-corps');
  if (!zone) return;
  zone.textContent = '';
  if (titrage.donnees === null) {
    zone.textContent = titrage.erreur ? 'Titrages indisponibles.' : 'Lecture en cours.';
    return;
  }
  const police = policeCourante();
  if (!police) {
    titrage.police = null;
    titrage.titre = '';
    titrage.action = '';
    dessinerTitrageEntree(zone);
    return;
  }
  dessinerTitragePolice(zone, police);
}

async function chargerTitrage() {
  if (titrage.chargement) return;
  titrage.chargement = true;
  try {
    const donnees = await lireJson('/api/titrages');
    titrage.donnees = donnees && Array.isArray(donnees.polices)
      ? donnees
      : { polices: [], a_valider: 0, erreur: '' };
    titrage.erreur = typeof titrage.donnees.erreur === 'string' ? titrage.donnees.erreur : '';
    majPastilleTitrage(nombreAValider());
  } catch (erreur) {
    titrage.donnees = { polices: [], a_valider: 0, erreur: '' };
    titrage.erreur = 'Le serveur du studio ne répond pas.';
    majPastilleTitrage(0);
  }
  try {
    titrage.demandes = await lireJson('/api/titrages/demandes');
    titrage.demandesErreur = '';
  } catch (erreur) {
    titrage.demandes = [];
    titrage.demandesErreur = erreur.message;
  }
  titrage.chargement = false;
  if (titrage.police !== null && !policeCourante()) {
    titrage.police = null;
    titrage.titre = '';
  }
  if (titrage.titre && !titreCourant()) titrage.titre = '';
  dessinerTitrage();
}

async function chargerDemandesTitrage() {
  try {
    titrage.demandes = await lireJson('/api/titrages/demandes');
    titrage.demandesErreur = '';
  } catch (erreur) {
    titrage.demandes = [];
    titrage.demandesErreur = erreur.message;
  }
  dessinerTitrage();
}

function ouvrirActionTitrage(action) {
  const police = policeCourante();
  if (!police) return;
  titrage.action = action;
  titrage.statut = '';
  titrage.erreur = '';
  titrage.form = {
    texte: '',
    direction: police.direction || '',
    nom: `Copie de ${police.nom || `police ${police.numero}`}`
  };
  dessinerTitrage();
}

async function envoyerDemandeTitrage() {
  if (titrage.envoi) return;
  const police = policeCourante();
  if (!police) return;
  const valeur = identifiant => document.getElementById(identifiant)?.value || '';
  let corps;
  if (titrage.action === 'titre') {
    titrage.form.texte = valeur('titrage-texte');
    corps = { type: 'nouveau_titre', police: police.numero, texte: titrage.form.texte.trim() };
  } else if (titrage.action === 'police') {
    titrage.form.direction = valeur('titrage-direction');
    corps = { type: 'modifier_police', police: police.numero, direction: titrage.form.direction.trim() };
  } else {
    titrage.form.nom = valeur('titrage-nom');
    titrage.form.direction = valeur('titrage-direction');
    corps = {
      type: 'nouvelle_police',
      nom: titrage.form.nom.trim(),
      direction: titrage.form.direction.trim()
    };
  }
  titrage.envoi = true;
  titrage.erreur = '';
  titrage.statut = '';
  dessinerTitrage();
  try {
    await lireJson('/api/titrages/demande', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(corps)
    });
    titrage.statut = 'Demande envoyée à DESIGN';
    titrage.action = '';
    titrage.form = { texte: '', direction: '', nom: '' };
    titrage.envoi = false;
    await chargerDemandesTitrage();
    return;
  } catch (erreur) {
    titrage.erreur = erreur.message;
  }
  titrage.envoi = false;
  dessinerTitrage();
}

async function changerEtatPolice(numero, etat, motif) {
  if (titrage.envoiEtat) return;
  titrage.envoiEtat = true;
  titrage.erreur = '';
  titrage.statut = '';
  dessinerTitrage();
  try {
    await lireJson('/api/titrages/police/etat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ police: numero, etat, motif })
    });
    titrage.statut = etat === 'validee'
      ? 'Police validée.'
      : 'Police invalidée : régénération demandée à DESIGN.';
    titrage.confirmation = null;
    titrage.envoiEtat = false;
    if (titrage.police === numero && etat === 'invalidee') {
      titrage.police = null;
      titrage.titre = '';
    }
    await chargerTitrage();
    return;
  } catch (erreur) {
    titrage.erreur = erreur.message;
    titrage.envoiEtat = false;
    dessinerTitrage();
  }
}

async function copierPromptTitrage(cle) {
  const titre = (policeCourante()?.titres || []).find(t => t.cle === cle);
  if (!titre) return;
  titrage.erreur = '';
  try {
    await navigator.clipboard.writeText(titre.prompt || '');
    titrage.statut = 'Prompt copié.';
  } catch (erreur) {
    titrage.erreur = 'Copie impossible : sélectionnez le prompt à la main.';
  }
  dessinerTitrage();
}

contenu.addEventListener('click', e => {
  if (e.target.closest('[data-titrage-retour]')) {
    titrage.police = null;
    titrage.titre = '';
    titrage.action = '';
    titrage.statut = '';
    titrage.erreur = '';
    dessinerTitrage();
    return;
  }
  const carte = e.target.closest('[data-titrage-police]');
  if (carte) {
    titrage.police = Number(carte.dataset.titragePolice);
    titrage.titre = '';
    titrage.action = '';
    titrage.statut = '';
    titrage.erreur = '';
    dessinerTitrage();
    return;
  }
  const titre = e.target.closest('[data-titrage-titre]');
  if (titre) {
    titrage.titre = titrage.titre === titre.dataset.titrageTitre ? '' : titre.dataset.titrageTitre;
    titrage.statut = '';
    dessinerTitrage();
    return;
  }
  if (e.target.closest('[data-titrage-fond]')) {
    titrage.fond = titrage.fond === 'sombre' ? 'clair' : 'sombre';
    dessinerTitrage();
    return;
  }
  const action = e.target.closest('[data-titrage-action]');
  if (action) { ouvrirActionTitrage(action.dataset.titrageAction); return; }
  const valider = e.target.closest('[data-titrage-valider]');
  if (valider) {
    changerEtatPolice(Number(valider.dataset.titrageValider), 'validee', '');
    return;
  }
  const invalider = e.target.closest('[data-titrage-invalider]');
  if (invalider) {
    titrage.confirmation = { police: Number(invalider.dataset.titrageInvalider), motif: '' };
    titrage.statut = '';
    titrage.erreur = '';
    dessinerTitrage();
    return;
  }
  if (e.target.closest('[data-titrage-annuler]')) {
    titrage.confirmation = null;
    dessinerTitrage();
    return;
  }
  const confirmer = e.target.closest('[data-titrage-confirmer]');
  if (confirmer) {
    const numero = Number(confirmer.dataset.titrageConfirmer);
    const champ = document.getElementById('titrage-motif');
    const motif = champ ? champ.value : (titrage.confirmation?.motif || '');
    changerEtatPolice(numero, 'invalidee', motif.trim());
    return;
  }
  if (e.target.closest('[data-titrage-fermer]')) { titrage.titre = ''; dessinerTitrage(); return; }
  const copier = e.target.closest('[data-titrage-copier]');
  if (copier) copierPromptTitrage(copier.dataset.titrageCopier);
});

contenu.addEventListener('submit', e => {
  if (e.target.id !== 'titrage-form') return;
  e.preventDefault();
  envoyerDemandeTitrage();
});

contenu.addEventListener('input', e => {
  if (e.target.id === 'titrage-texte') titrage.form.texte = e.target.value;
  else if (e.target.id === 'titrage-direction') titrage.form.direction = e.target.value;
  else if (e.target.id === 'titrage-nom') titrage.form.nom = e.target.value;
  else if (e.target.id === 'titrage-motif' && titrage.confirmation) {
    titrage.confirmation.motif = e.target.value;
  }
});

setInterval(() => {
  if (document.hidden) return;
  if (typeof vue !== 'undefined' && vue.page === 'titrage') chargerTitrage();
  else chargerBadgeTitrage();
}, 30000);

chargerBadgeTitrage();
