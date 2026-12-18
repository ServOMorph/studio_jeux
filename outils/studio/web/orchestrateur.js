// Trois niveaux : ensemble, detail d'un element, document source. Chaque niveau est demande au clic.
const orchestrateur = { ensemble: null, ouvert: null, detail: null, source: null, demande: 0,
  quotas: null, consigne: 'normal', quotasOuvert: false, quotasDate: 0, demandeQuotas: 0,
  vitesses: null, vitessesOuvert: false, vitessesDate: 0, vitessesErreur: '', vitesseEnvoi: false,
  demandeVitesses: 0, groupesOuverts: {},
  permanents: null, permanentsOuvert: true, permanentsDate: 0, demandePermanents: 0, permanentsOuverts: {} };

const nonDisponible = '<p class="muted">non disponible</p>';

const VITESSES = [
  ['stop', 'Stop'],
  ['ralenti', 'Ralenti'],
  ['normal', 'Normal'],
  ['boost', 'Boost'],
  ['repere', 'Repère 5 h']
];
const RYTHMES = [
  ['stop', 'Stop', "Finir l'étape en cours et attendre."],
  ['ralenti', 'Ralentir', 'Un seul codeur, pas de contrôle réel coûteux.'],
  ['normal', 'Accélérer', 'Rythme normal, consigne par défaut.'],
  ['boost', 'Booster', 'Parallélisme maximal permis.'],
  ['repere', 'Suivre le repère 5 h', 'Suit la barre blanche du quota 5 h.']
];
const SERVICES_QUOTAS = [['claude', 'Claude'], ['opencode', 'opencode'], ['codex', 'Codex']];
const MESURES_QUOTAS = [['5h', '5 h'], ['semaine', 'Semaine'], ['fable', 'Fable'], ['mois', 'Mois']];

function trouveRythme(valeur) {
  return RYTHMES.find(r => r[0] === valeur);
}

function textePourcent(valeur) {
  return typeof valeur === 'number' && Number.isFinite(valeur) ? `${valeur} %` : 'inconnu';
}

function texteRemise(valeur) {
  return typeof valeur === 'string' && valeur.length ? valeur : 'inconnu';
}

function texteReleve(quotas) {
  const releve = quotas?.releve;
  if (typeof releve === 'string' && releve.trim()) {
    const date = new Date(releve);
    if (!Number.isNaN(date.getTime())) return date.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
    return releve;
  }
  if (typeof releve === 'number' && Number.isFinite(releve)) {
    const date = new Date(releve < 1e12 ? releve * 1000 : releve);
    if (!Number.isNaN(date.getTime())) return date.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
  }
  if (typeof quotas?.ageSecondes === 'number' && Number.isFinite(quotas.ageSecondes)) {
    return `il y a ${Math.round(quotas.ageSecondes)} s`;
  }
  return 'inconnu';
}

function blocQuota(service) {
  const nom = service?.nom || 'inconnu';
  const niveau = typeof service?.niveau === 'string' && service.niveau.trim() ? service.niveau : 'inconnu';
  const erreur = service?.erreur ? `<span class="orc-quota-erreur">${echapper(service.erreur)}</span>` : '';
  const echec = niveau.toUpperCase() === 'ECHEC';
  const mesures = echec ? '' : `<span class="orc-quotas-mesures">${MESURES_QUOTAS.map(([cle, libelle]) => {
    const mesure = service?.mesures?.[cle];
    const pourcent = textePourcent(mesure?.pourcent);
    const remise = texteRemise(mesure?.remise_a_zero);
    return `<span class="orc-mesure"><strong>${echapper(libelle)}</strong> : ${echapper(pourcent)} (remise à zéro : ${echapper(remise)})</span>`;
  }).join('')}</span>`;
  return `<div class="orc-quotas-service"><strong>${echapper(nom)}</strong><span class="pastille orc-niveau">${echapper(niveau)}</span>${erreur}${mesures}</div>`;
}

function contenuQuotas() {
  const q = orchestrateur.quotas;
  if (!q) return '<p class="muted orc-quotas-info">Lecture des quotas en cours.</p>';
  if (q.erreur) return '<p class="muted orc-quotas-info">Quotas indisponibles.</p>';
  const courant = trouveRythme(orchestrateur.consigne);
  const parNom = Object.fromEntries((q.services || []).map(s => [s.nom, s]));
  const lignes = SERVICES_QUOTAS.map(([cle, nom]) => blocQuota({ ...(parNom[cle] || { nom }), nom }));
  const perime = q.perime ? ' <strong class="orc-perime">(périmé)</strong>' : '';
  return `<div class="orc-quotas-corps">`
    + `<p class="orc-quotas-info">Consigne générale : <strong>${courant ? echapper(courant[1]) : 'inconnu'}</strong> — ${echapper(courant ? courant[2] : 'Consigne inconnue.')}</p>`
    + `<p class="orc-quotas-info">Dernier relevé : ${echapper(texteReleve(q))}${perime}</p>`
    + `${lignes.join('')}</div>`;
}

function panneauQuotas() {
  const ouvert = orchestrateur.quotasOuvert;
  const q = orchestrateur.quotas;
  const resume = q && !q.erreur ? `Relevé ${texteReleve(q)}${q.perime ? ' (périmé)' : ''}` : '';
  return `<section class="orc-quotas"><button class="orc-ligne orc-quotas-tete" data-orc="quotas" aria-expanded="${ouvert}">`
    + `<strong>Quotas</strong><span class="orc-texte">${echapper(resume || 'Claude, opencode, Codex')} — consigne : ${echapper((trouveRythme(orchestrateur.consigne) || ['', 'inconnu'])[1])}</span>`
    + `<span class="orc-etat">${ouvert ? 'Replier' : 'Déplier'}</span></button>${ouvert ? contenuQuotas() : ''}</section>`;
}

function libelleVitesse(valeur) {
  return (VITESSES.find(v => v[0] === valeur) || ['', 'inconnu'])[1];
}

function boutonsVitesses(propre, cible, cle, avecHerite) {
  const attributs = cle ? ` data-cle="${echapper(cle)}"` : '';
  const boutons = VITESSES.map(([valeur, libelle]) => {
    const actif = propre === valeur;
    return `<button class="action orc-vitesse orc-v-${valeur}" data-orc="vitesse" data-cible="${cible}"${attributs} data-valeur="${valeur}" aria-pressed="${actif}" ${orchestrateur.vitesseEnvoi ? 'disabled' : ''}>${libelle}</button>`;
  }).join('');
  const herite = avecHerite
    ? `<button class="action orc-vitesse orc-v-herite" data-orc="vitesse" data-cible="${cible}"${attributs} data-valeur="herite" aria-pressed="${propre === 'herite'}" ${orchestrateur.vitesseEnvoi ? 'disabled' : ''}>hérite</button>`
    : '';
  return `<span class="orc-vitesses-boutons">${boutons}${herite}</span>`;
}

function texteRepere5h(r) {
  const jauge = typeof r?.jauge === 'number' && Number.isFinite(r.jauge) ? r.jauge : null;
  const repere = typeof r?.repere === 'number' && Number.isFinite(r.repere) ? r.repere : null;
  if (jauge === null || repere === null) return 'Repère 5 h indisponible';
  const phrase = r.rythme === 'stop' ? 'au-dessus du repère : attendre'
    : r.rythme === 'ralenti' ? 'au rythme' : 'on peut accélérer';
  return `Jauge ${Math.round(jauge)} %, repère ${Math.round(repere)} % : ${phrase}`;
}

function barreRepere5h(r) {
  const jauge = typeof r?.jauge === 'number' && Number.isFinite(r.jauge) ? Math.max(0, Math.min(100, r.jauge)) : 0;
  const repere = typeof r?.repere === 'number' && Number.isFinite(r.repere) ? Math.max(0, Math.min(100, r.repere)) : 0;
  const texte = texteRepere5h(r) + (r?.frais === false ? ' (relevé périmé)' : '');
  return `<div class="orc-repere"><span class="orc-repere-barre" role="img" aria-label="${echapper(texte)}">`
    + `<span class="orc-repere-jauge" style="width:${jauge}%"></span>`
    + `<span class="orc-repere-trait" style="left:${repere}%"></span></span>`
    + `<span class="orc-repere-texte">${echapper(texte)}</span></div>`;
}

function ligneGeneralVitesses(v) {
  if (v.pilote) {
    const etat = v.pilote.perime ? 'relevé absent ou périmé' : `niveau ${v.pilote.niveau}`;
    return `<div class="orc-vit-ligne orc-vit-general"><strong>Tout le studio</strong>`
      + `<span class="orc-vitesses-boutons"><button class="action orc-vitesse orc-v-${echapper(v.general)}" aria-pressed="true" disabled>${echapper(libelleVitesse(v.general))}</button></span>`
      + `<span class="orc-texte">Donné par Tableau de bord (${echapper(etat)}) ; les réglages par groupe et par agent ne peuvent que ralentir.</span>`
      + barreRepere5h(v.repere5h) + '</div>';
  }
  return `<div class="orc-vit-ligne orc-vit-general"><strong>Tout le studio</strong>`
    + boutonsVitesses(v.general, 'general', '', false) + barreRepere5h(v.repere5h) + '</div>';
}

function ligneAgentVitesse(a, groupes) {
  const nomGroupe = groupes.find(g => g.id === a.groupe)?.nom || '';
  const origine = a.origine === 'groupe' ? `groupe ${nomGroupe}` : a.origine;
  const effectif = `<span class="orc-vit-heritee orc-v-${a.consigne}">Effectif : <strong>${libelleVitesse(a.consigne)}</strong> (${echapper(origine)})</span>`;
  const options = ['<option value="">Aucun groupe</option>'].concat(groupes.map(g =>
    `<option value="${echapper(g.id)}"${a.groupe === g.id ? ' selected' : ''}>${echapper(g.nom)}</option>`)).join('');
  const menu = `<select class="orc-vit-menu" data-orc="vitdeplacer" data-cle="${a.alias}" aria-label="Groupe de ${echapper(a.nom)}">${options}</select>`;
  return `<div class="orc-vit-agent"><strong>${echapper(a.nom)}</strong>`
    + boutonsVitesses(a.propre, 'agent', a.alias, true) + effectif + menu + '</div>';
}

function carteGroupeVitesses(v, g) {
  const ouvert = Boolean(orchestrateur.groupesOuverts[g.id]);
  const propre = g.consigne;
  const effectif = propre === 'herite' ? v.general : propre;
  const herite = propre === 'herite'
    ? `<span class="orc-vit-heritee orc-v-${effectif}">Hérite du général : <strong>${libelleVitesse(effectif)}</strong></span>` : '';
  const membres = g.agents.map(alias => v.agents.find(a => a.alias === alias)).filter(Boolean);
  const lignes = membres.length
    ? membres.map(a => ligneAgentVitesse(a, v.groupes)).join('')
    : '<p class="muted orc-vit-vide">Aucun agent.</p>';
  return `<section class="orc-vit-groupe"><div class="orc-vit-groupe-tete">`
    + `<button class="link orc-vit-plier" data-orc="vitgroupe" data-cle="${echapper(g.id)}" aria-expanded="${ouvert}">${ouvert ? '▾' : '▸'} ${echapper(g.nom)}</button>`
    + boutonsVitesses(propre, 'groupe', g.id, true) + herite + '</div>'
    + (ouvert ? `<div class="orc-vit-membres">${lignes}`
      + `<div class="orc-vit-actions"><button class="link" data-orc="vitrenommer" data-cle="${echapper(g.id)}">Renommer</button>`
      + `<button class="link" data-orc="vitsupprimer" data-cle="${echapper(g.id)}">Supprimer</button></div></div>` : '')
    + '</section>';
}

function carteSansGroupe(v) {
  const groupes = new Set(v.groupes.flatMap(g => g.agents));
  const libres = v.agents.filter(a => !groupes.has(a.alias));
  if (!libres.length) return '';
  return `<section class="orc-vit-groupe"><div class="orc-vit-groupe-tete"><strong class="orc-vit-sans">Sans groupe</strong></div>`
    + libres.map(a => ligneAgentVitesse(a, v.groupes)).join('') + '</section>';
}

function contenuVitesses() {
  const v = orchestrateur.vitesses;
  if (!v) return '<p class="muted orc-quotas-info">Lecture des vitesses en cours.</p>';
  if (v.erreur) return nonDisponible;
  const erreur = orchestrateur.vitessesErreur
    ? `<p class="orc-quota-erreur" role="alert">${echapper(orchestrateur.vitessesErreur)}</p>` : '';
  return `<div class="orc-vitesses-corps"><p class="orc-vit-aide">Un clic règle la vitesse ; « hérite » suit le groupe ou le studio.</p>`
    + ligneGeneralVitesses(v)
    + `<div class="orc-vit-cartes">${v.groupes.map(g => carteGroupeVitesses(v, g)).join('')}${carteSansGroupe(v)}</div>`
    + `<p class="orc-vit-creation"><button class="action orc-vit-creer" data-orc="vitcreer" ${orchestrateur.vitesseEnvoi ? 'disabled' : ''}>+ groupe</button></p>`
    + `${erreur}</div>`;
}

function panneauVitesses() {
  const ouvert = orchestrateur.vitessesOuvert;
  const v = orchestrateur.vitesses;
  const resume = v && !v.erreur ? `Général : ${libelleVitesse(v.general)}` : 'Par groupe et par agent';
  return `<section class="orc-vitesses"><button class="orc-ligne orc-vitesses-tete" data-orc="vitesses" aria-expanded="${ouvert}">`
    + `<strong>Vitesses</strong><span class="orc-texte">${echapper(resume)}</span>`
    + `<span class="orc-etat">${ouvert ? 'Replier' : 'Déplier'}</span></button>${ouvert ? contenuVitesses() : ''}</section>`;
}

function pointPermanent(etat) {
  const nom = etat === 'en réserve' ? 'reserve' : etat;
  return `<span class="orc-permanent-point orc-permanent-${nom}" aria-hidden="true"></span>`;
}

function lignePermanente(a) {
  const ouvert = Boolean(orchestrateur.permanentsOuverts[a.id]);
  const alerte = a.signal ? `<span class="orc-permanent-alerte">${echapper(a.signal)}</span>` : '';
  const tache = a.tache ? echapper(a.tache) : 'Aucune tâche déclarée.';
  const depuis = a.depuis ? `depuis ${echapper(a.depuis)}` : 'activité inconnue';
  const detail = ouvert
    ? `<div class="orc-permanent-detail"><p><strong>Rôle :</strong> ${echapper(a.role || 'inconnu')}</p>`
      + `<p><strong>Dossier :</strong> ${echapper(a.dossier || 'inconnu')}</p></div>`
    : '';
  return `<div class="orc-permanent-item"><button class="orc-ligne orc-permanent" data-orc="permanent" data-cle="${echapper(a.id)}" aria-expanded="${ouvert}">`
    + `<span class="orc-permanent-tete">${pointPermanent(a.etat)}<strong>${echapper(a.nom || a.id)}</strong>`
    + `<span class="orc-permanent-role" title="${echapper(a.role)}">${echapper(a.role || 'Rôle inconnu.')}</span></span>`
    + `<span class="orc-permanent-meta">${echapper(a.modele || 'modèle inconnu')} · ${libelleVitesse(a.vitesse)} · ${depuis}</span>`
    + `<span class="orc-permanent-tache">${tache}</span>${alerte}</button>${detail}</div>`;
}

function contenuPermanents() {
  const p = orchestrateur.permanents;
  if (!p) return '<p class="muted orc-quotas-info">Lecture des agents permanents en cours.</p>';
  if (p.erreur) return nonDisponible;
  if (!Array.isArray(p.agents) || !p.agents.length) {
    return `<p class="muted orc-quotas-info">${echapper(p.message || 'Aucun agent permanent.')}</p>`;
  }
  const avertissement = p.message ? `<p class="muted orc-quotas-info">${echapper(p.message)}</p>` : '';
  return `<div class="orc-permanents-corps">${avertissement}${p.agents.map(lignePermanente).join('')}</div>`;
}

function panneauPermanents() {
  const ouvert = orchestrateur.permanentsOuvert;
  const p = orchestrateur.permanents;
  const liste = p && !p.erreur && Array.isArray(p.agents) ? p.agents : [];
  const actifs = liste.filter(a => a.actif).length;
  const travail = liste.filter(a => a.etat === 'travaille').length;
  const resume = liste.length ? `${actifs} actifs sur ${liste.length}, ${travail} au travail` : 'Agents qui tournent en permanence';
  return `<section class="orc-permanents" data-repere="permanents"><button class="orc-ligne orc-permanents-tete" data-orc="permanents" aria-expanded="${ouvert}">`
    + `<strong>Agents permanents</strong><span class="orc-texte">${echapper(resume)}</span>`
    + `<span class="orc-etat">${ouvert ? 'Replier' : 'Déplier'}</span></button>${ouvert ? contenuPermanents() : ''}</section>`;
}

function tableauElements(liste, vide) {
  if (!liste) return nonDisponible;
  if (!liste.length) return `<p class="muted">${vide}</p>`;
  return `<ul>${liste.map(x => `<li>${marqueurs(x)}</li>`).join('')}</ul>`;
}

function liensSource(documents) {
  return `<p>${documents.map(d => `<button class="action" data-orc="source" data-cle="${echapper(d.cle)}">Voir le document : ${echapper(d.nom)}</button>`).join('')}</p>`;
}

function ensembleOrchestrateur(e) {
  const tache = e.tache
    ? `<p class="orc-tache"><strong>${enLigne(e.tache.texte)}</strong>${e.tache.depuis ? ` <span class="muted">(depuis ${echapper(e.tache.depuis)})</span>` : ''}</p>`
    : nonDisponible;
  const agents = e.agents.map(a => `<button class="orc-ligne" data-orc="agent" data-repere="agent-${a.alias}" data-cle="${a.alias}"><strong>${a.nom}</strong>`
    + `<span class="orc-etat">${echapper(a.etat ? libelle(a.etat) : 'non déclaré')}</span><span class="orc-texte">${echapper(a.tache)}</span></button>`).join('');
  const attente = e.attente
    ? `<button class="orc-ligne" data-orc="attente"><strong>${e.attente.decisions} décision(s)</strong><span class="orc-texte">${e.attente.essais} essai(s) ou validation(s)${e.attente.demandes ? `, ${e.attente.demandes} demande(s)` : ''}</span></button>`
    : nonDisponible;
  const tranches = e.tranches
    ? e.tranches.map(t => `<button class="orc-ligne" data-orc="tranche" data-cle="${t.numero}"><strong>${t.numero}</strong>`
      + `<span class="orc-texte">${echapper(t.titre)}</span><span class="orc-statut orc-${t.statut}">${t.libelle}</span></button>`).join('')
    : nonDisponible;
  const d = e.demandes;
  const demandes = d
    ? `<button class="orc-ligne" data-orc="demandes"><strong>${d.total} demande(s)</strong><span class="orc-texte">${d.urgentes} urgente(s), ${d.rangees} rangée(s)</span></button>`
    : nonDisponible;
  return `<section><h2>Tâche en cours</h2>${tache}</section>${panneauVitesses()}${panneauQuotas()}${panneauPermanents()}<div class="orc-colonnes" data-ui="orc-colonnes"><div class="orc-cadre"><h2>Agents</h2>${agents}`
    + `<h2>Ce qui vous attend</h2>${attente}<h2>Demandes en attente</h2>${demandes}</div><div class="orc-cadre" id="orc-tranches"><h2>Tranches</h2>${tranches}</div></div>`;
}

function detailOrchestrateur() {
  const d = orchestrateur.detail;
  if (!d) return '<p>Lecture en cours.</p>';
  if (d.erreur) return nonDisponible;
  if (orchestrateur.ouvert.type === 'tranche') {
    const commit = d.commit
      ? `Commit ${echapper(d.commit.commit)} du ${echapper(d.commit.date.slice(0, 16).replace('T', ' à '))} : ${echapper(d.commit.message)}`
      : 'Aucun commit.';
    return `<h2>${echapper(d.titre)}</h2><p><span class="orc-statut orc-${d.statut}">${d.libelle}</span></p>`
      + tableauElements(d.resume, 'Brief vide.')
      + `<p>${commit}</p><p><strong>Contrôle :</strong> ${d.controle ? enLigne(d.controle) : 'pas de bilan'}</p>${liensSource(d.documents)}`;
  }
  if (orchestrateur.ouvert.type === 'demandes') {
    return `<h2>Demandes en attente</h2>${tableauElements(d.map(x => `${x.date.slice(5, 16).replace('T', ' ')} (${x.priorite}${x.rangee ? ', rangée' : ''}, ${x.repondue ? 'répondu' : 'en attente'}) ${x.texte}`), 'Aucune.')}`;
  }
  if (orchestrateur.ouvert.type === 'attente') {
    const p = d.points;
    return (p ? `<h2>Décisions (${p.decisions.length})</h2>${tableauElements(p.decisions, 'Aucune.')}`
      + `<h2>Essais et validations (${p.essais.length})</h2>${tableauElements(p.essais, 'Aucun.')}`
      + (p.demandes.length ? `<h2>Demandes d'autres sessions</h2>${tableauElements(p.demandes, '')}` : '') : nonDisponible)
      + `<h2>Contrôles de tests_manuels.md</h2>${tableauElements(d.controles, 'Aucun.')}${liensSource(d.documents)}`;
  }
  const lignes = d.journal.map(x => `${x.date.slice(5)} (${x.type}) ${x.texte}`);
  return `<h2>${d.nom}</h2><p><strong>${echapper(d.etat ? libelle(d.etat) : 'non déclaré')}</strong> ${enLigne(d.tache)}</p>`
    + (d.sections || []).map(s => `<h2>${echapper(s.titre)}</h2>${tableauElements(s.elements, 'Rien.')}`).join('')
    + `<h2>Journal</h2>${tableauElements(lignes, 'Aucune ligne du journal ne le cite.')}${liensSource(d.documents)}`;
}

function nomOuvert() {
  const o = orchestrateur.ouvert;
  if (o.type === 'tranche') return `Tranche ${o.cle}`;
  if (o.type === 'attente') return 'Ce qui vous attend';
  if (o.type === 'demandes') return 'Demandes en attente';
  return orchestrateur.ensemble?.agents.find(a => a.alias === o.cle)?.nom || o.cle;
}

function pageOrchestrateur() {
  const { ensemble, ouvert, source } = orchestrateur;
  const titrePage = '<h1 class="orc-titre">Orchestrateur</h1>';
  if (!ouvert) {
    return `<article class="paper large orc" data-ui="orc-panneau">${titrePage}${ensemble ? (ensemble.erreur ? nonDisponible : ensembleOrchestrateur(ensemble)) : '<p>Lecture en cours.</p>'}</article>`;
  }
  const fil = '<nav class="orc-fil" aria-label="Fil d\'Ariane"><button class="link" data-orc="ensemble">Vue d\'ensemble</button>'
    + (source ? `<span>›</span><button class="link" data-orc="detail">${echapper(nomOuvert())}</button><span>›</span><span>${echapper(source.titre || 'Document')}</span>`
      : `<span>›</span><span>${echapper(nomOuvert())}</span>`) + '</nav>';
  const corps = !source ? detailOrchestrateur()
    : source.erreur ? nonDisponible
      : source.texte === undefined ? '<p>Lecture en cours.</p>'
        : `<div class="page-doc">${markdown(source.texte, { cibles: {} })}</div>`;
  return `<article class="paper large orc" data-ui="orc-panneau">${fil}${corps}</article>`;
}

function redessinerOrchestrateur() {
  if (vue.page !== 'orchestrateur') return;
  const liste = document.getElementById('orc-tranches')?.scrollTop;
  afficher();
  if (liste) document.getElementById('orc-tranches')?.scrollTo(0, liste);
}

async function chargerOrchestrateur() {
  let ensemble;
  try {
    ensemble = await lireJson('/api/orchestrateur');
  } catch (erreur) {
    ensemble = { erreur: true };
  }
  const change = JSON.stringify(ensemble) !== JSON.stringify(orchestrateur.ensemble);
  orchestrateur.ensemble = ensemble;
  if (change && !orchestrateur.ouvert) redessinerOrchestrateur();
  if (!orchestrateur.ouvert && Date.now() - orchestrateur.quotasDate > 30000) chargerQuotas();
  if (!orchestrateur.ouvert && Date.now() - orchestrateur.vitessesDate > 30000) chargerVitesses();
  if (!orchestrateur.ouvert && Date.now() - orchestrateur.permanentsDate > 15000) chargerPermanents();
}

async function chargerPermanents() {
  const demande = ++orchestrateur.demandePermanents;
  orchestrateur.permanentsDate = Date.now();
  const permanents = await lireNiveau('/api/permanents');
  if (demande !== orchestrateur.demandePermanents) return;
  const change = JSON.stringify(permanents) !== JSON.stringify(orchestrateur.permanents);
  orchestrateur.permanents = permanents;
  if (change && vue.page === 'orchestrateur') redessinerOrchestrateur();
}

async function lireNiveau(url) {
  try {
    return await lireJson(url);
  } catch (erreur) {
    return { erreur: true };
  }
}

async function chargerQuotas() {
  const demande = ++orchestrateur.demandeQuotas;
  orchestrateur.quotasDate = Date.now();
  const [quotas, rythme] = await Promise.all([lireNiveau('/api/quotas'), lireNiveau('/api/rythme')]);
  if (demande !== orchestrateur.demandeQuotas) return;
  const consigne = rythme && !rythme.erreur && trouveRythme(rythme.consigne) ? rythme.consigne : null;
  const generale = orchestrateur.vitesses && trouveRythme(orchestrateur.vitesses.general)
    ? orchestrateur.vitesses.general : consigne;
  const change = JSON.stringify(quotas) !== JSON.stringify(orchestrateur.quotas)
    || (generale !== null && generale !== orchestrateur.consigne);
  orchestrateur.quotas = quotas;
  if (generale !== null) orchestrateur.consigne = generale;
  if (change && vue.page === 'orchestrateur') redessinerOrchestrateur();
}

async function chargerVitesses() {
  const demande = ++orchestrateur.demandeVitesses;
  orchestrateur.vitessesDate = Date.now();
  const vitesses = await lireNiveau('/api/vitesses');
  if (demande !== orchestrateur.demandeVitesses) return;
  const change = JSON.stringify(vitesses) !== JSON.stringify(orchestrateur.vitesses);
  orchestrateur.vitesses = vitesses;
  if (vitesses && !vitesses.erreur && trouveRythme(vitesses.general)) orchestrateur.consigne = vitesses.general;
  if (change && vue.page === 'orchestrateur') redessinerOrchestrateur();
}

async function envoyerVitesse(url, corps) {
  if (orchestrateur.vitesseEnvoi) return;
  orchestrateur.vitesseEnvoi = true;
  orchestrateur.vitessesErreur = '';
  redessinerOrchestrateur();
  try {
    await lireJson(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(corps)
    });
    orchestrateur.vitessesDate = 0;
  } catch (erreur) {
    orchestrateur.vitessesErreur = erreur.message;
  } finally {
    orchestrateur.vitesseEnvoi = false;
    await chargerVitesses();
    redessinerOrchestrateur();
  }
}

async function creerGroupeVitesses() {
  const nom = window.prompt('Nom du nouveau groupe');
  if (!nom || !nom.trim()) return;
  await envoyerVitesse('/api/vitesses/groupes', { nom: nom.trim() });
}

async function renommerGroupeVitesses(identifiant) {
  const groupe = orchestrateur.vitesses?.groupes.find(g => g.id === identifiant);
  const nom = window.prompt('Nouveau nom du groupe', groupe?.nom || '');
  if (!nom || !nom.trim()) return;
  await envoyerVitesse(`/api/vitesses/groupes/${encodeURIComponent(identifiant)}/renommer`, { nom: nom.trim() });
}

async function supprimerGroupeVitesses(identifiant) {
  const groupe = orchestrateur.vitesses?.groupes.find(g => g.id === identifiant);
  if (!window.confirm(`Supprimer le groupe « ${groupe?.nom || identifiant} » ?`)) return;
  delete orchestrateur.groupesOuverts[identifiant];
  await envoyerVitesse(`/api/vitesses/groupes/${encodeURIComponent(identifiant)}/supprimer`, {});
}

contenu.addEventListener('change', e => {
  const menu = e.target.closest('[data-orc="vitdeplacer"]');
  if (!menu) return;
  envoyerVitesse(`/api/vitesses/agents/${encodeURIComponent(menu.dataset.cle)}/groupe`, { groupe: menu.value || null });
});

contenu.addEventListener('click', async e => {
  const cible = e.target.closest('[data-orc]');
  if (!cible || cible.disabled) return;
  const { orc, cle } = cible.dataset;
  if (orc === 'quotas') {
    orchestrateur.quotasOuvert = !orchestrateur.quotasOuvert;
    if (orchestrateur.quotasOuvert) {
      orchestrateur.vitessesOuvert = false;
      orchestrateur.permanentsOuvert = false;
    }
    redessinerOrchestrateur();
    if (orchestrateur.quotasOuvert) chargerQuotas();
    return;
  }
  if (orc === 'vitesses') {
    orchestrateur.vitessesOuvert = !orchestrateur.vitessesOuvert;
    if (orchestrateur.vitessesOuvert) {
      orchestrateur.quotasOuvert = false;
      orchestrateur.permanentsOuvert = false;
    }
    redessinerOrchestrateur();
    if (orchestrateur.vitessesOuvert) chargerVitesses();
    return;
  }
  if (orc === 'permanents') {
    orchestrateur.permanentsOuvert = !orchestrateur.permanentsOuvert;
    if (orchestrateur.permanentsOuvert) {
      orchestrateur.quotasOuvert = false;
      orchestrateur.vitessesOuvert = false;
    }
    redessinerOrchestrateur();
    if (orchestrateur.permanentsOuvert) chargerPermanents();
    return;
  }
  if (orc === 'permanent') {
    orchestrateur.permanentsOuverts[cle] = !orchestrateur.permanentsOuverts[cle];
    redessinerOrchestrateur();
    return;
  }
  if (orc === 'vitgroupe') {
    orchestrateur.groupesOuverts[cle] = !orchestrateur.groupesOuverts[cle];
    redessinerOrchestrateur();
    return;
  }
  if (orc === 'vitesse') {
    const valeur = cible.dataset.valeur;
    const cibleVitesse = cible.dataset.cible;
    if (cibleVitesse === 'general') await envoyerVitesse('/api/vitesses/general', { consigne: valeur });
    else if (cibleVitesse === 'groupe') await envoyerVitesse(`/api/vitesses/groupes/${encodeURIComponent(cle)}/consigne`, { consigne: valeur });
    else if (cibleVitesse === 'agent') await envoyerVitesse(`/api/vitesses/agents/${encodeURIComponent(cle)}`, { consigne: valeur });
    return;
  }
  if (orc === 'vitcreer') {
    await creerGroupeVitesses();
    return;
  }
  if (orc === 'vitrenommer') {
    await renommerGroupeVitesses(cle);
    return;
  }
  if (orc === 'vitsupprimer') {
    await supprimerGroupeVitesses(cle);
    return;
  }
  if (orc === 'vitdeplacer') return;
  const demande = ++orchestrateur.demande;
  if (orc === 'ensemble') Object.assign(orchestrateur, { ouvert: null, detail: null, source: null });
  else if (orc === 'detail') orchestrateur.source = null;
  else if (orc === 'source') orchestrateur.source = {};
  else Object.assign(orchestrateur, { ouvert: { type: orc, cle }, detail: null, source: null });
  redessinerOrchestrateur();
  haut();
  if (orc === 'ensemble') chargerOrchestrateur();
  if (orc === 'source') {
    const source = await lireNiveau(`/api/orchestrateur/documents/${encodeURIComponent(cle)}`);
    if (demande === orchestrateur.demande) orchestrateur.source = source;
  } else if (orc === 'tranche' || orc === 'agent' || orc === 'attente' || orc === 'demandes') {
    const chemin = { tranche: `tranches/${cle}`, agent: `agents/${cle}`, attente: 'attente', demandes: 'demandes' }[orc];
    const detail = await lireNiveau(`/api/orchestrateur/${chemin}`);
    if (demande === orchestrateur.demande) orchestrateur.detail = detail;
  } else return;
  redessinerOrchestrateur();
});

setInterval(() => {
  if (vue.page === 'orchestrateur' && !orchestrateur.ouvert && !document.hidden) chargerOrchestrateur();
}, 5000);
