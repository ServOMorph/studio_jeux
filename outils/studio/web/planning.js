const planning = {
  donnees: null,
  erreur: '',
  chargement: false
};

const PLANNING_ORDRE = ['en-cours', 'com-sv', 'en-attente-de-moi', 'a-faire', 'boite-d-entree', 'cap', 'termine'];
const PLANNING_JOUR = /\b(lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche)\b/i;

function pagePlanning() {
  return '<article class="paper planning" id="planning-page" data-ui="panneau"><h1>Planning</h1>'
    + '<div id="planning-contenu" class="planning-contenu">Lecture en cours.</div></article>';
}

function noeudPlanning(nom, classe, texte) {
  const noeud = document.createElement(nom);
  if (classe) noeud.className = classe;
  if (texte !== undefined) noeud.textContent = texte;
  return noeud;
}

function ajouterRiche(parent, texte) {
  const source = String(texte ?? '');
  const motif = /`([^`]+)`|\*\*([^*]+)\*\*/g;
  let dernier = 0;
  let trouve;
  while ((trouve = motif.exec(source)) !== null) {
    if (trouve.index > dernier) parent.append(document.createTextNode(source.slice(dernier, trouve.index)));
    if (trouve[1] !== undefined) parent.append(noeudPlanning('code', '', trouve[1]));
    else parent.append(noeudPlanning('strong', '', trouve[2]));
    dernier = trouve.index + trouve[0].length;
  }
  if (dernier < source.length) parent.append(document.createTextNode(source.slice(dernier)));
  return parent;
}

function estSousTitreJour(ligne) {
  const texte = String(ligne).trim();
  if (!texte || texte.startsWith('- ')) return false;
  if (PLANNING_JOUR.test(texte)) return true;
  return /:\s*\S[^.]*$/.test(texte);
}

function clePlanning(section) {
  if (section.cle) return section.cle;
  return String(section.titre || '')
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
}

function sectionsPlanning(sections) {
  return (Array.isArray(sections) ? sections : [])
    .map((section, rang) => ({ section, rang, ordre: PLANNING_ORDRE.indexOf(clePlanning(section)) }))
    .sort((a, b) => {
      const oa = a.ordre < 0 ? PLANNING_ORDRE.length + a.rang : a.ordre;
      const ob = b.ordre < 0 ? PLANNING_ORDRE.length + b.rang : b.ordre;
      return oa - ob;
    })
    .map(entree => entree.section);
}

function sectionPlanning(section) {
  const bloc = noeudPlanning('section', 'planning-section');
  const cle = clePlanning(section);
  bloc.dataset.planningCle = cle;
  bloc.append(noeudPlanning('h2', '', section.titre || ''));
  const texte = String(section.texte || '');
  for (const brute of texte.split('\n')) {
    const ligne = brute.trim();
    if (!ligne) continue;
    if (cle === 'a-faire' && estSousTitreJour(ligne)) {
      const titre = noeudPlanning('h3', 'planning-jour');
      ajouterRiche(titre, ligne);
      bloc.append(titre);
      continue;
    }
    if (ligne.startsWith('|')) {
      bloc.append(noeudPlanning('div', 'planning-table', ligne));
      continue;
    }
    const paragraphe = noeudPlanning('p');
    ajouterRiche(paragraphe, ligne);
    bloc.append(paragraphe);
  }
  const elements = Array.isArray(section.elements) ? section.elements : [];
  if (elements.length) {
    const liste = noeudPlanning('ul', 'planning-liste');
    for (const element of elements) {
      const item = noeudPlanning('li');
      ajouterRiche(item, element);
      liste.append(item);
    }
    bloc.append(liste);
  }
  if (!bloc.querySelector('p, .planning-table, h3, li')) bloc.append(noeudPlanning('p', 'muted', 'Aucun élément.'));
  return bloc;
}

function entetePlanning(donnees) {
  const entete = noeudPlanning('div', 'planning-entete');
  const modifie = donnees?.modifie ? new Date(donnees.modifie) : null;
  const texteDate = modifie && !Number.isNaN(modifie.getTime()) ? modifie.toLocaleString('fr-FR') : (donnees?.modifie || '');
  const date = noeudPlanning('p', 'planning-date muted', texteDate ? `Dernière modification : ${texteDate}` : 'Date de modification inconnue');
  const jauge = noeudPlanning('div', 'planning-jauge');
  const lignes = Number.isFinite(Number(donnees?.lignes)) ? Number(donnees.lignes) : 0;
  const plafond = Number.isFinite(Number(donnees?.plafond)) && Number(donnees.plafond) > 0 ? Number(donnees.plafond) : 150;
  jauge.setAttribute('role', 'progressbar');
  jauge.setAttribute('aria-valuemin', '0');
  jauge.setAttribute('aria-valuemax', String(plafond));
  jauge.setAttribute('aria-valuenow', String(lignes));
  const barre = noeudPlanning('span', 'planning-jauge-barre');
  barre.style.width = `${Math.max(0, Math.min(100, lignes / plafond * 100))}%`;
  jauge.append(barre);
  const compte = noeudPlanning('span', 'planning-jauge-texte', `${lignes} lignes sur ${plafond}`);
  const actualiser = noeudPlanning('button', 'action planning-actualiser', 'Actualiser');
  actualiser.type = 'button';
  actualiser.dataset.planningActualiser = '1';
  actualiser.disabled = planning.chargement;
  entete.append(date, jauge, compte, actualiser);
  return entete;
}

function dessinerPlanning() {
  const zone = document.getElementById('planning-contenu');
  if (!zone) return;
  zone.textContent = '';
  if (planning.donnees === null) {
    zone.append(noeudPlanning('p', 'muted', planning.erreur || 'Lecture en cours.'));
    return;
  }
  zone.append(entetePlanning(planning.donnees));
  if (planning.erreur) {
    const erreur = noeudPlanning('p', 'notice', planning.erreur);
    erreur.setAttribute('role', 'alert');
    zone.append(erreur);
  }
  const sections = sectionsPlanning(planning.donnees.sections);
  if (!sections.length && !planning.erreur) zone.append(noeudPlanning('p', 'muted', 'Aucune section dans la roadmap.'));
  for (const section of sections) zone.append(sectionPlanning(section));
}

async function chargerPlanning() {
  if (planning.chargement) return;
  planning.chargement = true;
  try {
    const donnees = await lireJson('/api/planning');
    planning.donnees = {
      modifie: typeof donnees?.modifie === 'string' ? donnees.modifie : '',
      lignes: Number.isFinite(Number(donnees?.lignes)) ? Number(donnees.lignes) : 0,
      plafond: Number.isFinite(Number(donnees?.plafond)) ? Number(donnees.plafond) : 150,
      sections: Array.isArray(donnees?.sections) ? donnees.sections : [],
      erreur: typeof donnees?.erreur === 'string' ? donnees.erreur : ''
    };
    planning.erreur = typeof donnees?.erreur === 'string' ? donnees.erreur : '';
  } catch (erreur) {
    planning.donnees = { modifie: '', lignes: 0, plafond: 150, sections: [] };
    planning.erreur = 'Le serveur du studio ne répond pas.';
  }
  planning.chargement = false;
  dessinerPlanning();
}

contenu.addEventListener('click', e => {
  if (e.target.closest('[data-planning-actualiser]')) chargerPlanning();
});

setInterval(() => {
  if (document.hidden) return;
  if (typeof vue !== 'undefined' && vue.page === 'planning') chargerPlanning();
}, 60000);
