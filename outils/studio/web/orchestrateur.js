// Trois niveaux : ensemble, detail d'un element, document source. Chaque niveau est demande au clic.
const orchestrateur = { ensemble: null, ouvert: null, detail: null, source: null, demande: 0 };

const nonDisponible = '<p class="muted">non disponible</p>';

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
  const agents = e.agents.map(a => `<button class="orc-ligne" data-orc="agent" data-cle="${a.alias}"><strong>${a.nom}</strong>`
    + `<span class="orc-etat">${echapper(a.etat ? libelle(a.etat) : 'non déclaré')}</span><span class="orc-texte">${echapper(a.tache)}</span></button>`).join('');
  const attente = e.attente
    ? `<button class="orc-ligne" data-orc="attente"><strong>${e.attente.decisions} décision(s)</strong><span class="orc-texte">${e.attente.essais} essai(s) ou validation(s)${e.attente.demandes ? `, ${e.attente.demandes} demande(s)` : ''}</span></button>`
    : nonDisponible;
  const tranches = e.tranches
    ? e.tranches.map(t => `<button class="orc-ligne" data-orc="tranche" data-cle="${t.numero}"><strong>${t.numero}</strong>`
      + `<span class="orc-texte">${echapper(t.titre)}</span><span class="orc-statut orc-${t.statut}">${t.libelle}</span></button>`).join('')
    : nonDisponible;
  return `<h2>Tâche en cours</h2>${tache}<div class="orc-colonnes"><div class="orc-cadre"><h2>Agents</h2>${agents}`
    + `<h2>Ce qui vous attend</h2>${attente}</div><div class="orc-cadre" id="orc-tranches"><h2>Tranches</h2>${tranches}</div></div>`;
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
  return orchestrateur.ensemble?.agents.find(a => a.alias === o.cle)?.nom || o.cle;
}

function pageOrchestrateur() {
  const { ensemble, ouvert, source } = orchestrateur;
  const titrePage = '<h1 class="orc-titre">Orchestrateur</h1>';
  if (!ouvert) {
    return `<article class="paper large orc">${titrePage}${ensemble ? (ensemble.erreur ? nonDisponible : ensembleOrchestrateur(ensemble)) : '<p>Lecture en cours.</p>'}</article>`;
  }
  const fil = '<nav class="orc-fil" aria-label="Fil d\'Ariane"><button class="link" data-orc="ensemble">Vue d\'ensemble</button>'
    + (source ? `<span>›</span><button class="link" data-orc="detail">${echapper(nomOuvert())}</button><span>›</span><span>${echapper(source.titre || 'Document')}</span>`
      : `<span>›</span><span>${echapper(nomOuvert())}</span>`) + '</nav>';
  const corps = !source ? detailOrchestrateur()
    : source.erreur ? nonDisponible
      : source.texte === undefined ? '<p>Lecture en cours.</p>'
        : `<div class="page-doc">${markdown(source.texte, { cibles: {} })}</div>`;
  return `<article class="paper large orc">${fil}${corps}</article>`;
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
}

async function lireNiveau(url) {
  try {
    return await lireJson(url);
  } catch (erreur) {
    return { erreur: true };
  }
}

contenu.addEventListener('click', async e => {
  const cible = e.target.closest('[data-orc]');
  if (!cible) return;
  const { orc, cle } = cible.dataset;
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
  } else if (orc === 'tranche' || orc === 'agent' || orc === 'attente') {
    const chemin = { tranche: `tranches/${cle}`, agent: `agents/${cle}`, attente: 'attente' }[orc];
    const detail = await lireNiveau(`/api/orchestrateur/${chemin}`);
    if (demande === orchestrateur.demande) orchestrateur.detail = detail;
  } else return;
  redessinerOrchestrateur();
});

setInterval(() => {
  if (vue.page === 'orchestrateur' && !orchestrateur.ouvert && !document.hidden) chargerOrchestrateur();
}, 5000);
