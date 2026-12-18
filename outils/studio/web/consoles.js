// Agent Consoles : parcours de connexion guides, etapes et schemas.
const consoles = {
  donnees: null, console: '', parcours: '', etape: 0, note: '',
  erreur: '', statut: '', chargement: false, envoi: false
};

const CONSOLES_RESULTATS = { a_faire: 'à faire', ok: 'validée', bloque: 'bloquée' };
const SVG_NS = 'http://www.w3.org/2000/svg';
const SCHEMA = {
  caseLargeur: 96, caseHauteur: 84, margeX: 100, margeY: 60,
  boiteLargeur: 190, boiteHauteur: 88, colonnes: 12, lignes: 6
};

function pageConsoles() {
  return '<article class="paper consoles" id="consoles-page" data-ui="panneau"><h1>Consoles</h1>'
    + '<p class="consoles-outils"><button type="button" class="link" data-consoles-actualiser>Actualiser</button></p>'
    + '<div class="consoles"><section class="consoles-liste" data-ui="consoles-liste"><h2>Vos consoles</h2>'
    + '<div id="consoles-consoles" class="consoles-consoles">Lecture en cours.</div></section>'
    + '<section class="consoles-parcours" data-ui="consoles-parcours"><h2 id="consoles-titre">Parcours en cours</h2>'
    + '<div id="consoles-corps" class="consoles-corps">Lecture en cours.</div></section></div></article>';
}

function noeudConsoles(nom, classe, texte) {
  const noeud = document.createElement(nom);
  if (classe) noeud.className = classe;
  if (texte !== undefined) noeud.textContent = texte;
  return noeud;
}

function consoleCourante() {
  return (consoles.donnees?.consoles || []).find(c => c.id === consoles.console) || null;
}

function parcoursCourant() {
  return (consoleCourante()?.parcours || []).find(p => p.id === consoles.parcours) || null;
}

function etapeCourante() {
  return parcoursCourant()?.etapes?.[consoles.etape] || null;
}

function premiereEtape(parcours) {
  if (!parcours || !parcours.etapes?.length) return 0;
  const rang = parcours.etapes.findIndex(e => e.resultat === 'a_faire');
  return rang < 0 ? parcours.etapes.length - 1 : rang;
}

function choisirConsole(identifiant) {
  if (identifiant === consoles.console) return;
  consoles.console = identifiant;
  const cible = consoleCourante();
  consoles.parcours = cible?.parcours?.[0]?.id || '';
  consoles.etape = premiereEtape(parcoursCourant());
  consoles.note = etapeCourante()?.note || '';
  consoles.erreur = '';
  consoles.statut = '';
  dessinerConsoles();
}

function allerEtape(rang) {
  const parcours = parcoursCourant();
  if (!parcours) return;
  const cible = Math.max(0, Math.min(parcours.etapes.length - 1, rang));
  if (cible === consoles.etape) return;
  consoles.etape = cible;
  consoles.note = parcours.etapes[cible].note || '';
  consoles.erreur = '';
  consoles.statut = '';
  dessinerConsoles();
}

function dessinerConsolesListe() {
  const zone = document.getElementById('consoles-consoles');
  if (!zone) return;
  zone.textContent = '';
  if (consoles.donnees === null) {
    zone.textContent = consoles.erreur ? 'Consoles indisponibles.' : 'Lecture en cours.';
    return;
  }
  const liste = consoles.donnees.consoles || [];
  if (!liste.length) {
    zone.textContent = 'Aucune console enregistrée.';
    return;
  }
  for (const console of liste) {
    const bouton = noeudConsoles('button', 'consoles-console');
    bouton.type = 'button';
    bouton.dataset.console = console.id;
    bouton.setAttribute('aria-pressed', String(console.id === consoles.console));
    bouton.append(noeudConsoles('strong', '', console.nom || console.id));
    bouton.append(noeudConsoles('span', 'muted', console.etat || 'à configurer'));
    zone.append(bouton);
  }
}

function svgNoeud(nom, attributs) {
  const noeud = document.createElementNS(SVG_NS, nom);
  for (const [cle, valeur] of Object.entries(attributs)) noeud.setAttribute(cle, String(valeur));
  return noeud;
}

function lignesTexte(texte, maximum) {
  const mots = String(texte || '').split(/\s+/).filter(Boolean);
  const lignes = [];
  let ligne = '';
  for (const mot of mots) {
    if (!ligne) ligne = mot;
    else if ((ligne + ' ' + mot).length <= maximum) ligne += ' ' + mot;
    else { lignes.push(ligne); ligne = mot; }
  }
  if (ligne) lignes.push(ligne);
  if (!lignes.length) return [''];
  if (lignes.length > 3) {
    lignes.length = 3;
    lignes[2] = `${lignes[2].slice(0, Math.max(1, maximum - 3))}...`;
  }
  return lignes;
}

function texteSvg(parent, x, y, lignes, classe, taille) {
  const texte = svgNoeud('text', { x, y, 'text-anchor': 'middle', class: classe, 'font-size': taille });
  const interligne = taille * 1.15;
  const debut = y - (lignes.length - 1) * interligne / 2 + taille * 0.35;
  lignes.forEach((ligne, rang) => {
    const morceau = svgNoeud('tspan', { x, y: debut + rang * interligne });
    morceau.textContent = ligne;
    texte.append(morceau);
  });
  parent.append(texte);
}

function centreBoite(boite) {
  return {
    x: SCHEMA.margeX + boite.x * SCHEMA.caseLargeur + SCHEMA.caseLargeur / 2,
    y: SCHEMA.margeY + boite.y * SCHEMA.caseHauteur + SCHEMA.caseHauteur / 2
  };
}

function bordBoite(centre, cible) {
  const dx = cible.x - centre.x;
  const dy = cible.y - centre.y;
  const echelles = [];
  if (dx) echelles.push((SCHEMA.boiteLargeur / 2) / Math.abs(dx));
  if (dy) echelles.push((SCHEMA.boiteHauteur / 2) / Math.abs(dy));
  const facteur = Math.min(...echelles);
  return { x: centre.x + dx * facteur, y: centre.y + dy * facteur };
}

function dessinerSchema(zone, schema) {
  zone.textContent = '';
  const boites = Array.isArray(schema.boites) ? schema.boites : [];
  const fleches = Array.isArray(schema.fleches) ? schema.fleches : [];
  const largeur = SCHEMA.margeX * 2 + SCHEMA.colonnes * SCHEMA.caseLargeur;
  const hauteur = SCHEMA.margeY * 2 + SCHEMA.lignes * SCHEMA.caseHauteur;
  const svg = svgNoeud('svg', {
    viewBox: `0 0 ${largeur} ${hauteur}`, role: 'img', 'aria-label': 'Schéma explicatif'
  });
  const defs = svgNoeud('defs', {});
  const pointe = svgNoeud('marker', {
    id: 'consoles-pointe', viewBox: '0 0 10 10', refX: 9, refY: 5,
    markerWidth: 7, markerHeight: 7, orient: 'auto-start-reverse'
  });
  pointe.append(svgNoeud('path', { d: 'M0,0 L10,5 L0,10 z', fill: '#704b22' }));
  defs.append(pointe);
  svg.append(defs);
  const parId = new Map(boites.map(b => [b.id, b]));
  for (const fleche of fleches) {
    const depart = parId.get(fleche.de);
    const arrivee = parId.get(fleche.vers);
    if (!depart || !arrivee || depart.id === arrivee.id) continue;
    const a = centreBoite(depart);
    const b = centreBoite(arrivee);
    const debut = bordBoite(a, b);
    const fin = bordBoite(b, a);
    svg.append(svgNoeud('line', {
      x1: debut.x, y1: debut.y, x2: fin.x, y2: fin.y,
      stroke: '#704b22', 'stroke-width': 3, 'marker-end': 'url(#consoles-pointe)'
    }));
    if (fleche.texte) {
      texteSvg(svg, (debut.x + fin.x) / 2, (debut.y + fin.y) / 2 - 8,
        lignesTexte(fleche.texte, 18), 'consoles-fleche-texte', 22);
    }
  }
  for (const boite of boites) {
    const centre = centreBoite(boite);
    svg.append(svgNoeud('rect', {
      x: centre.x - SCHEMA.boiteLargeur / 2, y: centre.y - SCHEMA.boiteHauteur / 2,
      width: SCHEMA.boiteLargeur, height: SCHEMA.boiteHauteur,
      rx: 18, ry: 18, fill: '#fff4d8', stroke: '#704b22', 'stroke-width': 3
    }));
    texteSvg(svg, centre.x, centre.y, lignesTexte(boite.texte, 16), 'consoles-boite-texte', 24);
  }
  zone.append(svg);
}

function dessinerConsolesParcours() {
  const titre = document.getElementById('consoles-titre');
  const zone = document.getElementById('consoles-corps');
  if (!titre || !zone) return;
  zone.textContent = '';
  const parcours = parcoursCourant();
  titre.textContent = parcours ? parcours.titre : 'Parcours en cours';
  if (consoles.donnees === null) {
    zone.textContent = consoles.erreur ? 'Parcours indisponible.' : 'Lecture en cours.';
    return;
  }
  if (!parcours) {
    zone.append(noeudConsoles('p', 'muted', 'Aucun parcours pour cette console.'));
    return;
  }
  if (parcours.objectif) zone.append(noeudConsoles('p', 'consoles-objectif', `Objectif : ${parcours.objectif}`));
  const barre = noeudConsoles('div', 'consoles-progression');
  barre.setAttribute('aria-label', 'Progression du parcours');
  parcours.etapes.forEach((etape, rang) => {
    const pas = noeudConsoles('button', `consoles-pas ${etape.resultat}${rang === consoles.etape ? ' encours' : ''}`, String(rang + 1));
    pas.type = 'button';
    pas.dataset.consolesEtape = String(rang);
    pas.setAttribute('aria-label', `Étape ${rang + 1} sur ${parcours.etapes.length} : ${etape.titre} (${CONSOLES_RESULTATS[etape.resultat] || etape.resultat})`);
    pas.title = pas.getAttribute('aria-label');
    if (rang === consoles.etape) pas.setAttribute('aria-current', 'step');
    barre.append(pas);
  });
  zone.append(barre);
  if (window.Fx?.step) {
    const faits = parcours.etapes.findIndex(x => x.resultat !== 'ok');
    const n = faits < 0 ? parcours.etapes.length : faits;
    const cle = `${consoles.console}/${parcours.id}`;
    const avant = consoles.fxCle === cle ? Math.min(consoles.fxFaits, n) : n;
    Fx.step(barre, avant);
    if (n > avant) { void barre.offsetWidth; Fx.step(barre, n); }
    consoles.fxCle = cle;
    consoles.fxFaits = n;
  }
  zone.append(noeudConsoles('p', 'muted', `Étape ${consoles.etape + 1} sur ${parcours.etapes.length}`));
  const etape = etapeCourante();
  if (!etape) return;
  const carte = noeudConsoles('section', `consoles-etape ${etape.resultat}`);
  carte.append(noeudConsoles('div', 'consoles-etape-titre', etape.titre));
  carte.append(noeudConsoles('p', 'consoles-consigne', etape.consigne));
  if (etape.schema) {
    const schema = noeudConsoles('div', 'consoles-schema');
    dessinerSchema(schema, etape.schema);
    carte.append(schema);
  }
  const etiquette = noeudConsoles('label', 'consoles-note-label', 'Note courte (500 caractères au plus)');
  etiquette.htmlFor = 'consoles-note';
  const champ = noeudConsoles('input', 'consoles-note');
  champ.id = 'consoles-note';
  champ.type = 'text';
  champ.maxLength = 500;
  champ.value = consoles.note;
  champ.setAttribute('autocomplete', 'off');
  champ.addEventListener('input', () => { consoles.note = champ.value; });
  carte.append(etiquette, champ);
  const boutons = noeudConsoles('div', 'consoles-boutons');
  const marche = noeudConsoles('button', 'action consoles-marche', 'Ça marche');
  marche.type = 'button';
  marche.dataset.resultat = 'ok';
  const bloque = noeudConsoles('button', 'action consoles-bloque', 'Ça bloque');
  bloque.type = 'button';
  bloque.dataset.resultat = 'bloque';
  const precedent = noeudConsoles('button', 'link', 'Étape précédente');
  precedent.type = 'button';
  precedent.dataset.consolesPrecedent = '1';
  precedent.disabled = consoles.etape <= 0;
  boutons.append(marche, bloque, precedent);
  carte.append(boutons);
  if (consoles.statut) {
    const statut = noeudConsoles('p', 'notice', consoles.statut);
    statut.setAttribute('role', 'status');
    carte.append(statut);
  }
  if (consoles.erreur) {
    const erreur = noeudConsoles('p', 'notice', consoles.erreur);
    erreur.setAttribute('role', 'alert');
    carte.append(erreur);
  }
  zone.append(carte);
}

function dessinerConsoles() {
  dessinerConsolesListe();
  dessinerConsolesParcours();
}

async function chargerConsoles() {
  if (consoles.chargement) return;
  consoles.chargement = true;
  const lien = document.querySelector('[data-consoles-actualiser]');
  window.Fx?.busy?.(lien, true);
  try {
    const donnees = await lireJson('/api/consoles');
    consoles.donnees = donnees;
    const liste = donnees.consoles || [];
    if (!liste.some(c => c.id === consoles.console)) consoles.console = liste[0]?.id || '';
    const cible = consoleCourante();
    if (!(cible?.parcours || []).some(p => p.id === consoles.parcours)) {
      consoles.parcours = cible?.parcours?.[0]?.id || '';
      consoles.etape = premiereEtape(parcoursCourant());
    }
    const parcours = parcoursCourant();
    if (parcours) consoles.etape = Math.min(consoles.etape, parcours.etapes.length - 1);
    consoles.note = etapeCourante()?.note || '';
    consoles.erreur = '';
  } catch (erreur) {
    consoles.erreur = 'Le serveur du studio ne répond pas.';
  }
  consoles.chargement = false;
  window.Fx?.busy?.(document.querySelector('[data-consoles-actualiser].is-busy'), false);
  dessinerConsoles();
}

async function enregistrerEtape(resultat) {
  if (consoles.envoi) return;
  const cible = consoleCourante();
  const parcours = parcoursCourant();
  const etape = etapeCourante();
  if (!cible || !parcours || !etape) return;
  consoles.envoi = true;
  consoles.erreur = '';
  consoles.statut = '';
  try {
    await lireJson('/api/consoles/etape', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        console: cible.id, parcours: parcours.id, etape: etape.id,
        resultat, note: consoles.note
      })
    });
    etape.resultat = resultat;
    etape.note = consoles.note;
    if (resultat === 'ok') {
      const suivant = parcours.etapes.findIndex((x, rang) => rang > consoles.etape && x.resultat === 'a_faire');
      if (suivant >= 0) {
        consoles.etape = suivant;
        consoles.note = parcours.etapes[suivant].note || '';
      }
      consoles.statut = 'Étape validée.';
    } else {
      consoles.statut = 'Étape bloquée : l\'agent la verra.';
    }
  } catch (erreur) {
    consoles.erreur = erreur.message;
  }
  const echec = Boolean(consoles.erreur);
  consoles.envoi = false;
  dessinerConsoles();
  const retour = document.querySelector(resultat === 'ok' ? '.consoles-marche' : '.consoles-bloque');
  if (echec) window.Fx?.error?.(retour);
  else if (resultat === 'ok') window.Fx?.ok?.(retour);
}

contenu.addEventListener('click', e => {
  if (e.target.closest('[data-consoles-actualiser]')) { chargerConsoles(); return; }
  const consoleChoisie = e.target.closest('[data-console]');
  if (consoleChoisie) { choisirConsole(consoleChoisie.dataset.console); return; }
  if (e.target.closest('[data-consoles-precedent]')) { allerEtape(consoles.etape - 1); return; }
  const pas = e.target.closest('[data-consoles-etape]');
  if (pas) { allerEtape(Number(pas.dataset.consolesEtape)); return; }
  const resultat = e.target.closest('[data-resultat]');
  if (resultat) enregistrerEtape(resultat.dataset.resultat);
});
