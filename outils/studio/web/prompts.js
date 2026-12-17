const prompts = {
  donnees: null,
  erreur: '',
  chargement: false,
  modele: '',
  valeurs: {},
  statut: '',
  envoi: false,
  edition: null,
  confirmationSuppression: false
};

function pagePrompts() {
  return '<article class="paper prompts" id="prompts-page" data-ui="panneau"><h1>Prompts</h1>'
    + '<div class="prompts-grille">'
    + '<section class="prompts-modeles"><h2>Modèles</h2>'
    + '<div id="prompts-modeles" class="prompts-modeles-liste">Lecture en cours.</div></section>'
    + '<section class="prompts-composeur"><div id="prompts-composeur">Lecture en cours.</div></section>'
    + '</div></article>';
}

function noeudPrompts(nom, classe, texte) {
  const noeud = document.createElement(nom);
  if (classe) noeud.className = classe;
  if (texte !== undefined) noeud.textContent = texte;
  return noeud;
}

function modelePromptCourant() {
  return (prompts.donnees?.modeles || []).find(m => m.id === prompts.modele) || null;
}

function initialiserValeursPrompt(modele) {
  const valeurs = {};
  for (const champ of modele.champs || []) {
    valeurs[champ.cle] = typeof champ.defaut === 'string' ? champ.defaut : '';
  }
  return valeurs;
}

function composerTextePrompt(modele, valeurs) {
  const champs = {};
  for (const champ of modele.champs || []) champs[champ.cle] = champ;
  const inconnus = [];
  const texte = String(modele.gabarit || '').replace(/\{\{([A-Za-z0-9_-]+)\}\}/g, (tout, cle) => {
    if (Object.prototype.hasOwnProperty.call(champs, cle)) {
      const brut = valeurs?.[cle];
      if (typeof brut === 'string' && brut.trim()) return brut;
      return champs[cle].defaut || '';
    }
    if (!inconnus.includes(cle)) inconnus.push(cle);
    return tout;
  });
  return { texte, inconnus };
}

function choisirModelePrompt(identifiant) {
  const modele = (prompts.donnees?.modeles || []).find(m => m.id === identifiant);
  if (!modele) return;
  prompts.modele = modele.id;
  prompts.valeurs = initialiserValeursPrompt(modele);
  prompts.edition = null;
  prompts.confirmationSuppression = false;
  prompts.statut = '';
  prompts.erreur = '';
  dessinerPrompts();
}

function carteModelePrompt(modele) {
  const carte = noeudPrompts('button', 'prompts-carte');
  carte.type = 'button';
  carte.dataset.promptsModele = modele.id;
  carte.setAttribute('aria-pressed', String(modele.id === prompts.modele));
  carte.append(noeudPrompts('strong', '', modele.nom || modele.id));
  carte.append(noeudPrompts('span', 'muted', modele.destinataire || 'Destinataire non précisé'));
  carte.append(noeudPrompts('span', 'muted', modele.description || ''));
  return carte;
}

function champPrompt(modele, champ) {
  const bloc = noeudPrompts('div', 'prompts-champ');
  const etiquette = noeudPrompts('label', '', champ.libelle || champ.cle);
  const identifiant = `prompts-champ-${champ.cle}`;
  etiquette.htmlFor = identifiant;
  bloc.append(etiquette);
  if (champ.aide) bloc.append(noeudPrompts('p', 'muted', champ.aide));
  const zone = noeudPrompts(champ.long ? 'textarea' : 'input');
  zone.id = identifiant;
  zone.dataset.promptsChamp = champ.cle;
  zone.setAttribute('autocomplete', 'off');
  if (!champ.long) zone.type = 'text';
  zone.value = prompts.valeurs?.[champ.cle] ?? '';
  bloc.append(zone);
  return bloc;
}

function majApercuPrompt() {
  const modele = modelePromptCourant();
  if (!modele) return;
  const resultat = composerTextePrompt(modele, prompts.valeurs);
  const apercu = document.getElementById('prompts-apercu');
  if (apercu) apercu.textContent = resultat.texte;
  const compte = document.getElementById('prompts-nb-caracteres');
  if (compte) {
    const nombre = resultat.texte.length;
    compte.textContent = `${nombre} caractère${nombre > 1 ? 's' : ''}`;
  }
  const inconnus = document.getElementById('prompts-inconnus');
  if (inconnus) {
    if (resultat.inconnus.length) {
      inconnus.hidden = false;
      inconnus.textContent = `Emplacement${resultat.inconnus.length > 1 ? 's' : ''} inconnu${resultat.inconnus.length > 1 ? 's' : ''} : ${resultat.inconnus.map(c => `{{${c}}}`).join(', ')}`;
    } else {
      inconnus.hidden = true;
      inconnus.textContent = '';
    }
  }
}

function sectionHistoriquePrompt() {
  const details = noeudPrompts('details', 'prompts-historique');
  details.open = Boolean(prompts.historiqueOuvert);
  details.addEventListener('toggle', () => { prompts.historiqueOuvert = details.open; });
  const historique = prompts.donnees?.historique || [];
  details.append(noeudPrompts('summary', '', `Historique (${historique.length})`));
  if (!historique.length) {
    details.append(noeudPrompts('p', 'muted', 'Aucun prompt composé pour le moment.'));
    return details;
  }
  const liste = noeudPrompts('div', 'prompts-historique-liste');
  for (const entree of historique.slice().reverse()) {
    const bouton = noeudPrompts('button', 'prompts-historique-item');
    bouton.type = 'button';
    bouton.dataset.promptsHistorique = entree.id;
    const modele = (prompts.donnees.modeles || []).find(m => m.id === entree.modele);
    bouton.append(noeudPrompts('strong', '', modele ? modele.nom : entree.modele));
    bouton.append(noeudPrompts('span', 'muted', (entree.date || '').replace('T', ' ')));
    const extrait = String(entree.texte || '').replace(/\s+/g, ' ').trim();
    bouton.append(noeudPrompts('span', '', extrait.slice(0, 110) + (extrait.length > 110 ? '…' : '')));
    liste.append(bouton);
  }
  details.append(liste);
  return details;
}

function formulairePrompt(modele) {
  const section = noeudPrompts('section');
  section.append(noeudPrompts('h2', '', modele.nom || modele.id));
  if (modele.destinataire) section.append(noeudPrompts('p', 'muted', `Destinataire : ${modele.destinataire}`));
  if (modele.description) section.append(noeudPrompts('p', '', modele.description));
  for (const champ of modele.champs || []) section.append(champPrompt(modele, champ));
  const apercuTitre = noeudPrompts('h3', '', 'Aperçu');
  const compte = noeudPrompts('p', 'muted');
  compte.id = 'prompts-nb-caracteres';
  const inconnus = noeudPrompts('p', 'notice');
  inconnus.id = 'prompts-inconnus';
  inconnus.setAttribute('role', 'status');
  inconnus.hidden = true;
  const apercu = noeudPrompts('pre', 'prompts-apercu');
  apercu.id = 'prompts-apercu';
  section.append(apercuTitre, compte, inconnus, apercu);

  const actions = noeudPrompts('div', 'prompts-actions');
  const copier = noeudPrompts('button', 'action prompts-copier', 'Copier le prompt');
  copier.type = 'button';
  copier.dataset.promptsCopier = '1';
  copier.disabled = prompts.envoi;
  const nouveau = noeudPrompts('button', 'action', 'Enregistrer comme nouveau modèle');
  nouveau.type = 'button';
  nouveau.dataset.promptsNouveau = '1';
  const modifier = noeudPrompts('button', 'action', 'Modifier ce modèle');
  modifier.type = 'button';
  modifier.dataset.promptsModifier = '1';
  actions.append(copier, nouveau, modifier);
  section.append(actions);

  if (prompts.confirmationSuppression) {
    const boite = noeudPrompts('div', 'box');
    boite.append(noeudPrompts('p', '', `Supprimer le modèle « ${modele.nom || modele.id} » ? Cette action est définitive.`));
    const boutons = noeudPrompts('p');
    const confirmer = noeudPrompts('button', 'action', 'Confirmer la suppression');
    confirmer.type = 'button';
    confirmer.dataset.promptsConfirmerSuppression = '1';
    confirmer.disabled = prompts.envoi;
    const annuler = noeudPrompts('button', 'link', 'Annuler');
    annuler.type = 'button';
    annuler.dataset.promptsAnnulerSuppression = '1';
    boutons.append(confirmer, annuler);
    boite.append(boutons);
    section.append(boite);
  } else {
    const supprimer = noeudPrompts('button', 'link', 'Supprimer ce modèle');
    supprimer.type = 'button';
    supprimer.dataset.promptsSupprimer = '1';
    section.append(supprimer);
  }

  section.append(sectionHistoriquePrompt());
  return section;
}

function champsDepuisGabarit(gabarit, anciens) {
  const connus = {};
  for (const champ of anciens || []) connus[champ.cle] = champ;
  const champs = [];
  const vus = new Set();
  const motif = /\{\{([A-Za-z0-9_-]+)\}\}/g;
  let trouve;
  while ((trouve = motif.exec(String(gabarit || ''))) !== null) {
    const cle = trouve[1];
    if (vus.has(cle)) continue;
    vus.add(cle);
    const ancien = connus[cle];
    champs.push(ancien
      ? { ...ancien, cle }
      : { cle, libelle: cle, aide: '', defaut: '', long: false });
  }
  return champs;
}

function editeurPrompt() {
  const edition = prompts.edition;
  const section = noeudPrompts('section', 'prompts-editeur');
  section.append(noeudPrompts('h2', '', edition.id ? 'Modifier le modèle' : 'Nouveau modèle'));
  const formulaire = noeudPrompts('form');
  formulaire.id = 'prompts-editeur-form';

  const champs = [
    ['nom', 'Nom du modèle (120 caractères au plus)', edition.nom, 120, false],
    ['destinataire', 'Destinataire (200 caractères au plus)', edition.destinataire, 200, false],
    ['description', 'Description en une ligne (600 caractères au plus)', edition.description, 600, false],
    ['gabarit', 'Gabarit du prompt (8 000 caractères au plus, emplacements {{cle}})', edition.gabarit, 8000, true]
  ];
  for (const [cle, libelle, valeur, maximum, long] of champs) {
    const etiquette = noeudPrompts('label', '', libelle);
    const identifiant = `prompts-edition-${cle}`;
    etiquette.htmlFor = identifiant;
    const zone = noeudPrompts(long ? 'textarea' : 'input');
    zone.id = identifiant;
    zone.dataset.promptsEdition = cle;
    zone.setAttribute('autocomplete', 'off');
    if (!long) zone.type = 'text';
    zone.maxLength = maximum;
    zone.value = valeur || '';
    if (long) zone.style.minHeight = '180px';
    formulaire.append(etiquette, zone);
    if (cle === 'gabarit') {
      const compte = noeudPrompts('p', 'muted', `${String(zone.value).length} / ${maximum} caractères`);
      compte.id = 'prompts-gabarit-compte';
      formulaire.append(compte);
    }
  }
  formulaire.append(noeudPrompts('p', 'muted',
    'Les champs du formulaire sont déduits des emplacements {{cle}} présents dans le gabarit. Les réglages des emplacements déjà connus sont conservés.'));
  const boutons = noeudPrompts('p', 'prompts-actions');
  const enregistrer = noeudPrompts('button', 'action', 'Enregistrer le modèle');
  enregistrer.type = 'submit';
  enregistrer.disabled = prompts.envoi;
  const annuler = noeudPrompts('button', 'link', 'Annuler');
  annuler.type = 'button';
  annuler.dataset.promptsAnnulerEdition = '1';
  boutons.append(enregistrer, annuler);
  formulaire.append(boutons);
  section.append(formulaire);
  return section;
}

function dessinerPrompts() {
  const zoneModeles = document.getElementById('prompts-modeles');
  const zoneComposeur = document.getElementById('prompts-composeur');
  if (!zoneModeles || !zoneComposeur) return;
  zoneModeles.textContent = '';
  zoneComposeur.textContent = '';
  if (prompts.donnees === null) {
    zoneModeles.textContent = prompts.erreur ? 'Modèles indisponibles.' : 'Lecture en cours.';
    zoneComposeur.textContent = prompts.erreur ? 'Modèles indisponibles.' : 'Lecture en cours.';
    return;
  }
  const modeles = prompts.donnees.modeles || [];
  if (!modeles.length) zoneModeles.append(noeudPrompts('p', 'muted', 'Aucun modèle.'));
  for (const modele of modeles) zoneModeles.append(carteModelePrompt(modele));

  if (prompts.statut) {
    const statut = noeudPrompts('p', 'notice', prompts.statut);
    statut.setAttribute('role', 'status');
    zoneComposeur.append(statut);
  }
  if (prompts.erreur) {
    const erreur = noeudPrompts('p', 'notice', prompts.erreur);
    erreur.setAttribute('role', 'alert');
    zoneComposeur.append(erreur);
  }
  if (prompts.edition) {
    zoneComposeur.append(editeurPrompt());
    return;
  }
  const modele = modelePromptCourant();
  if (!modele) {
    zoneComposeur.append(noeudPrompts('p', 'muted', 'Choisissez un modèle à gauche pour composer un prompt.'));
    return;
  }
  zoneComposeur.append(formulairePrompt(modele));
  majApercuPrompt();
}

async function chargerPrompts() {
  if (prompts.chargement) return;
  prompts.chargement = true;
  try {
    const donnees = await lireJson('/api/prompts');
    prompts.donnees = {
      modeles: Array.isArray(donnees?.modeles) ? donnees.modeles : [],
      historique: Array.isArray(donnees?.historique) ? donnees.historique : []
    };
    prompts.erreur = '';
  } catch (erreur) {
    prompts.donnees = { modeles: [], historique: [] };
    prompts.erreur = 'Le serveur du studio ne répond pas.';
  }
  prompts.chargement = false;
  const liste = prompts.donnees.modeles;
  let modele = modelePromptCourant();
  if (!modele) {
    modele = liste[0] || null;
    prompts.modele = modele ? modele.id : '';
    prompts.valeurs = modele ? initialiserValeursPrompt(modele) : {};
    prompts.edition = null;
  } else {
    const valeurs = prompts.valeurs || {};
    for (const champ of modele.champs || []) {
      if (typeof valeurs[champ.cle] !== 'string') {
        valeurs[champ.cle] = typeof champ.defaut === 'string' ? champ.defaut : '';
      }
    }
    prompts.valeurs = valeurs;
  }
  dessinerPrompts();
}

function copierTextePrompt(texte) {
  const repli = () => {
    const zone = document.createElement('textarea');
    zone.value = texte;
    zone.setAttribute('readonly', '');
    zone.style.position = 'fixed';
    zone.style.left = '-9999px';
    document.body.append(zone);
    zone.focus();
    zone.select();
    zone.setSelectionRange(0, zone.value.length);
    let ok = false;
    try { ok = document.execCommand('copy'); } catch (erreur) { ok = false; }
    zone.remove();
    return ok;
  };
  if (navigator.clipboard?.writeText) {
    return navigator.clipboard.writeText(texte).then(() => true).catch(() => repli());
  }
  return Promise.resolve(repli());
}

async function copierPrompt() {
  if (prompts.envoi) return;
  const modele = modelePromptCourant();
  if (!modele) return;
  prompts.envoi = true;
  prompts.erreur = '';
  prompts.statut = '';
  dessinerPrompts();
  try {
    const resultat = await lireJson('/api/prompts/composer', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ modele: modele.id, valeurs: prompts.valeurs })
    });
    const copie = await copierTextePrompt(resultat.texte || '');
    await chargerPrompts();
    prompts.statut = copie ? 'Copié' : 'Copie impossible : sélectionnez l’aperçu à la main.';
    if (!copie) prompts.erreur = 'La copie automatique a échoué.';
  } catch (erreur) {
    prompts.erreur = erreur.message;
  }
  prompts.envoi = false;
  dessinerPrompts();
}

function ouvrirEditionNouveauPrompt() {
  const modele = modelePromptCourant();
  if (!modele) return;
  prompts.edition = {
    id: null,
    nom: `${modele.nom || modele.id} — copie`,
    destinataire: modele.destinataire || '',
    description: modele.description || '',
    gabarit: modele.gabarit || '',
    champs: (modele.champs || []).map(c => ({ ...c }))
  };
  prompts.statut = '';
  prompts.erreur = '';
  prompts.confirmationSuppression = false;
  dessinerPrompts();
}

function ouvrirEditionModelePrompt() {
  const modele = modelePromptCourant();
  if (!modele) return;
  prompts.edition = {
    id: modele.id,
    nom: modele.nom || '',
    destinataire: modele.destinataire || '',
    description: modele.description || '',
    gabarit: modele.gabarit || '',
    champs: (modele.champs || []).map(c => ({ ...c }))
  };
  prompts.statut = '';
  prompts.erreur = '';
  prompts.confirmationSuppression = false;
  dessinerPrompts();
}

async function enregistrerModelePrompt() {
  if (prompts.envoi || !prompts.edition) return;
  const lire = identifiant => document.getElementById(identifiant)?.value || '';
  const nom = lire('prompts-edition-nom').trim();
  const destinataire = lire('prompts-edition-destinataire').trim();
  const description = lire('prompts-edition-description').trim();
  const gabarit = lire('prompts-edition-gabarit');
  prompts.edition = {
    ...prompts.edition,
    nom,
    destinataire,
    description,
    gabarit
  };
  const corps = {
    nom,
    destinataire,
    description,
    gabarit,
    champs: champsDepuisGabarit(gabarit, prompts.edition.champs)
  };
  if (prompts.edition.id) corps.id = prompts.edition.id;
  prompts.envoi = true;
  prompts.erreur = '';
  prompts.statut = '';
  dessinerPrompts();
  try {
    const resultat = await lireJson('/api/prompts/modele', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(corps)
    });
    const identifiant = resultat?.modele?.id || prompts.edition.id;
    prompts.envoi = false;
    const donnees = await lireJson('/api/prompts');
    prompts.donnees = {
      modeles: Array.isArray(donnees?.modeles) ? donnees.modeles : [],
      historique: Array.isArray(donnees?.historique) ? donnees.historique : []
    };
    const modele = (prompts.donnees.modeles || []).find(m => m.id === identifiant);
    prompts.modele = modele ? modele.id : prompts.modele;
    prompts.valeurs = modele ? initialiserValeursPrompt(modele) : prompts.valeurs;
    prompts.edition = null;
    prompts.statut = 'Modèle enregistré.';
  } catch (erreur) {
    prompts.erreur = erreur.message;
    prompts.envoi = false;
  }
  dessinerPrompts();
}

async function supprimerModelePrompt() {
  if (prompts.envoi) return;
  const modele = modelePromptCourant();
  if (!modele) return;
  prompts.envoi = true;
  prompts.erreur = '';
  prompts.statut = '';
  dessinerPrompts();
  try {
    await lireJson('/api/prompts/modele/supprimer', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id: modele.id })
    });
    prompts.envoi = false;
    prompts.confirmationSuppression = false;
    prompts.modele = '';
    prompts.valeurs = {};
    await chargerPrompts();
    prompts.statut = 'Modèle supprimé.';
  } catch (erreur) {
    prompts.erreur = erreur.message;
    prompts.envoi = false;
  }
  dessinerPrompts();
}

function rechargerHistoriquePrompt(identifiant) {
  const entree = (prompts.donnees?.historique || []).find(e => e.id === identifiant);
  if (!entree) return;
  const modele = (prompts.donnees.modeles || []).find(m => m.id === entree.modele);
  if (!modele) {
    prompts.erreur = "Le modèle d'origine de ce prompt n'existe plus.";
    prompts.statut = '';
    dessinerPrompts();
    return;
  }
  prompts.modele = modele.id;
  prompts.valeurs = initialiserValeursPrompt(modele);
  for (const [cle, valeur] of Object.entries(entree.valeurs || {})) {
    if (typeof valeur === 'string') prompts.valeurs[cle] = valeur;
  }
  prompts.edition = null;
  prompts.confirmationSuppression = false;
  prompts.statut = 'Valeurs rechargées depuis l’historique.';
  prompts.erreur = '';
  dessinerPrompts();
}

contenu.addEventListener('click', e => {
  const carte = e.target.closest('[data-prompts-modele]');
  if (carte) { choisirModelePrompt(carte.dataset.promptsModele); return; }
  if (e.target.closest('[data-prompts-copier]')) { copierPrompt(); return; }
  if (e.target.closest('[data-prompts-nouveau]')) { ouvrirEditionNouveauPrompt(); return; }
  if (e.target.closest('[data-prompts-modifier]')) { ouvrirEditionModelePrompt(); return; }
  if (e.target.closest('[data-prompts-annuler-edition]')) {
    prompts.edition = null;
    prompts.erreur = '';
    prompts.statut = '';
    dessinerPrompts();
    return;
  }
  if (e.target.closest('[data-prompts-supprimer]')) {
    prompts.confirmationSuppression = true;
    prompts.statut = '';
    prompts.erreur = '';
    dessinerPrompts();
    return;
  }
  if (e.target.closest('[data-prompts-annuler-suppression]')) {
    prompts.confirmationSuppression = false;
    dessinerPrompts();
    return;
  }
  if (e.target.closest('[data-prompts-confirmer-suppression]')) { supprimerModelePrompt(); return; }
  const historique = e.target.closest('[data-prompts-historique]');
  if (historique) rechargerHistoriquePrompt(historique.dataset.promptsHistorique);
});

contenu.addEventListener('input', e => {
  const champ = e.target.closest('[data-prompts-champ]');
  if (champ) {
    prompts.valeurs[champ.dataset.promptsChamp] = champ.value;
    majApercuPrompt();
    return;
  }
  if (e.target.id === 'prompts-edition-gabarit') {
    const compte = document.getElementById('prompts-gabarit-compte');
    if (compte) compte.textContent = `${e.target.value.length} / 8000 caractères`;
  }
});

contenu.addEventListener('submit', e => {
  if (e.target.id !== 'prompts-editeur-form') return;
  e.preventDefault();
  enregistrerModelePrompt();
});

setInterval(() => {
  if (document.hidden) return;
  if (typeof vue !== 'undefined' && vue.page === 'prompts' && !prompts.edition) chargerPrompts();
}, 30000);
