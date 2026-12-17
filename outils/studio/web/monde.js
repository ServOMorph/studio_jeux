// Monde des agents, dans l'onglet Orchestrateur. Se greffe sur pageOrchestrateur et afficher sans modifier leurs fichiers.
const monde = (() => {
  const TUILE = { l: 180, h: 130 };
  const ECART = 230;
  const ZOOM_MIN = 0.3;
  const ZOOM_MAX = 2.5;
  const PAR_PAGE = 4;
  const LIBELLE = { travaille: 'travaille', attend: 'attend', inconnu: 'inconnu' };
  const POINT = { travaille: '#57c46a', attend: '#f8b521', inconnu: '#8d93a0' };
  const TOIT = { session: '#8a4b2a', pilote: '#9b2c1c', zone: '#2f5f7a', chat: '#5b4a8a', 'sous-agent': '#4c6b3c' };
  const camera = { x: 0, y: 0, z: 1 };
  const replie = { plan: false, liste: false, fiche: false };
  const brouillons = {};
  const retours = {};
  const touches = new Set();
  let agents = [];
  let places = new Map();
  let actif = true;
  let choisi = null;
  let pageJournal = 0;
  let cadrer = true;
  let glisse = null;
  let boucle = 0;
  let precedent = 0;
  let erreur = '';

  const racine = document.createElement('article');
  racine.className = 'paper monde';
  racine.dataset.ui = 'monde';
  racine.dataset.repere = 'monde';
  racine.innerHTML = `<div class="monde-barre" data-ui="monde-barre"><h1>Monde des agents</h1>
<button type="button" class="action" data-monde="zoom-moins" aria-label="Dézoomer">-</button>
<button type="button" class="action" data-monde="zoom-plus" aria-label="Zoomer">+</button>
<button type="button" class="action" data-monde="centrer">Recentrer</button>
<button type="button" class="action" data-monde="classique">Tranches et attente</button></div>
<div class="monde-corps">
<section class="monde-plan" data-ui="monde-plan" data-panneau="plan"><button type="button" class="monde-titre" data-monde="plier" aria-expanded="true">Plan</button>
<div class="monde-contenu"><canvas aria-label="Plan des agents : glisser ou flèches pour se déplacer, molette pour zoomer"></canvas>
<p class="monde-legende">Trait plein : zone parente. Pointillé : tâches confiées par le PILOTE. Flèches, ZQSD ou stick droit : se déplacer ; gâchettes : zoom.</p></div></section>
<div class="monde-cote" data-ui="monde-cote">
<section data-panneau="liste"><button type="button" class="monde-titre" data-monde="plier" aria-expanded="true">Répertoire</button><div class="monde-contenu" id="monde-liste"></div></section>
<section data-panneau="fiche" hidden><button type="button" class="monde-titre" data-monde="plier" aria-expanded="true">Fiche</button><div class="monde-contenu" id="monde-fiche">
<div id="monde-infos"></div>
<form id="monde-form"><label for="monde-texte">Lui confier un travail (mis en file)</label>
<textarea id="monde-texte" rows="2" maxlength="300"></textarea>
<button class="action" type="submit">Mettre en file</button><p id="monde-retour" role="status"></p></form></div></section>
</div></div>`;
  const trouver = s => racine.querySelector(s);
  const toile = trouver('canvas');
  const champ = trouver('#monde-texte');

  const visible = () => vue.page === 'orchestrateur' && actif && !orchestrateur.ouvert;
  const agent = id => agents.find(a => a.id === id);

  // Disposition : zone racine, sessions, zones, puis sous-agents.
  function disposer() {
    places = new Map();
    const rang = (liste, y, pas = ECART) => liste.forEach((a, i) => places.set(a.id, { x: (i - (liste.length - 1) / 2) * pas, y }));
    rang(agents.filter(a => a.id === 'studio_jeux'), 0);
    rang(agents.filter(a => a.genre === 'pilote' || a.genre === 'chat'), 210, ECART * 2);
    rang(agents.filter(a => a.genre === 'zone'), 440);
    const sous = agents.filter(a => a.genre === 'sous-agent');
    sous.sort((a, b) => (places.get(a.parent)?.x || 0) - (places.get(b.parent)?.x || 0));
    rang(sous, 660);
  }

  function recentrer() {
    const pts = [...places.values()];
    const l = toile.clientWidth;
    const h = toile.clientHeight;
    if (!pts.length || !l || !h) return false;
    const xs = pts.map(p => p.x);
    const ys = pts.map(p => p.y);
    const [g, d, t, b] = [Math.min(...xs) - TUILE.l / 2, Math.max(...xs) + TUILE.l / 2, Math.min(...ys) - TUILE.h / 2, Math.max(...ys) + TUILE.h / 2 + 50];
    camera.z = Math.max(ZOOM_MIN, Math.min(1.3, (l - 30) / (d - g), (h - 30) / (b - t)));
    camera.x = (g + d) / 2;
    camera.y = (t + b) / 2;
    return true;
  }

  const ecran = p => ({ x: toile.clientWidth / 2 + (p.x - camera.x) * camera.z, y: toile.clientHeight / 2 + (p.y - camera.y) * camera.z });

  // Point de la souris, en pixels du canvas avant la mise a l'echelle de l'application.
  function pointeur(e) {
    const r = toile.getBoundingClientRect();
    const echelle = r.width / toile.clientWidth || 1;
    return { x: (e.clientX - r.left) / echelle, y: (e.clientY - r.top) / echelle };
  }

  function zoomer(facteur, centre = { x: toile.clientWidth / 2, y: toile.clientHeight / 2 }) {
    const z = Math.max(ZOOM_MIN, Math.min(ZOOM_MAX, camera.z * facteur));
    const dx = centre.x - toile.clientWidth / 2;
    const dy = centre.y - toile.clientHeight / 2;
    camera.x += dx / camera.z - dx / z;
    camera.y += dy / camera.z - dy / z;
    camera.z = z;
  }

  // Dessin

  function personnage(c, a, t) {
    const vif = a.etat === 'travaille';
    const bond = vif ? Math.abs(Math.sin(t / 220)) * 7 : a.etat === 'attend' ? Math.sin(t / 800) * 2 : 0;
    const corps = a.etat === 'inconnu' ? '#8d93a0' : TOIT[a.genre];
    c.save();
    c.translate(vif ? -18 : Math.sin(a.etat === 'attend' ? t / 1700 : 0) * 14, 20 - bond);
    c.fillStyle = corps;
    c.fillRect(-13, -4, 26, 30);
    c.fillStyle = '#f3cf9a';
    c.beginPath();
    c.arc(0, -17, 13, 0, Math.PI * 2);
    c.fill();
    c.fillStyle = '#011a37';
    c.fillRect(-6, -20, 3, 4);
    c.fillRect(4, -20, 3, 4);
    c.strokeStyle = corps;
    c.lineWidth = 6;
    const bras = vif ? Math.sin(t / 90) * 7 : 10;
    c.beginPath();
    c.moveTo(12, 4);
    c.lineTo(28, 8 + bras);
    c.moveTo(-12, 4);
    c.lineTo(vif ? 20 : -20, vif ? 8 - bras : 18);
    c.stroke();
    c.restore();
    if (vif) {
      c.fillStyle = '#4a3218';
      c.fillRect(8, 30, 48, 7);
      c.fillRect(30, 6, 30, 22);
      c.fillStyle = Math.sin(t / 130) > 0 ? '#9be6ff' : '#5fc4ee';
      c.fillRect(33, 9, 24, 16);
      for (let i = 0; i < 3; i++) {
        const phase = (t / 1100 + i / 3) % 1;
        c.fillStyle = `rgba(155,44,28,${1 - phase})`;
        c.fillRect(30 + i * 9, 2 - phase * 34, 5, 5);
      }
    } else if (a.etat === 'inconnu') {
      c.fillStyle = '#011a37';
      c.font = 'bold 30px Georgia';
      c.textAlign = 'center';
      c.fillText('?', 34, -4);
    }
  }

  function lien(c, a, b, pointille) {
    c.setLineDash(pointille ? [7, 7] : []);
    c.strokeStyle = pointille ? '#f8b521' : '#fadba4';
    c.lineWidth = pointille ? 2 : 3;
    const depart = a.y + TUILE.h / 2;
    const arrivee = b.y - TUILE.h / 2;
    const milieu = depart + (arrivee - depart) * (pointille ? 0.7 : 0.45);
    c.beginPath();
    c.moveTo(a.x + (pointille ? 14 : 0), depart);
    c.bezierCurveTo(a.x, milieu, b.x, milieu, b.x + (pointille ? 14 : 0), arrivee);
    c.stroke();
    c.setLineDash([]);
  }

  function couper(c, texte, largeur) {
    if (c.measureText(texte).width <= largeur) return texte;
    let coupe = texte;
    while (coupe && c.measureText(`${coupe}...`).width > largeur) coupe = coupe.slice(0, -1);
    return `${coupe}...`;
  }

  function dessiner(t) {
    const l = toile.clientWidth;
    const h = toile.clientHeight;
    if (!l || !h) return;
    const densite = (toile.getBoundingClientRect().width / l || 1) * devicePixelRatio;
    if (toile.width !== Math.round(l * densite) || toile.height !== Math.round(h * densite)) {
      toile.width = Math.round(l * densite);
      toile.height = Math.round(h * densite);
    }
    const c = toile.getContext('2d');
    c.setTransform(densite, 0, 0, densite, 0, 0);
    c.fillStyle = '#022247';
    c.fillRect(0, 0, l, h);
    c.save();
    c.translate(l / 2, h / 2);
    c.scale(camera.z, camera.z);
    c.translate(-camera.x, -camera.y);
    for (const a of agents) {
      const p = places.get(a.id);
      const parent = places.get(a.parent);
      if (parent) lien(c, parent, p, false);
      const pilote = places.get('orchestrateur');
      if (a.equipe_pilote && pilote) lien(c, pilote, p, true);
    }
    for (const a of agents) {
      const p = places.get(a.id);
      c.save();
      c.translate(p.x, p.y);
      c.fillStyle = a.etat === 'inconnu' ? '#c9c2b2' : '#f3d89f';
      c.fillRect(-TUILE.l / 2, -TUILE.h / 2, TUILE.l, TUILE.h);
      c.fillStyle = TOIT[a.genre];
      c.fillRect(-TUILE.l / 2, -TUILE.h / 2, TUILE.l, 18);
      c.lineWidth = a.id === choisi ? 7 : 3;
      c.strokeStyle = a.id === choisi ? '#ffffff' : '#704b22';
      c.strokeRect(-TUILE.l / 2, -TUILE.h / 2, TUILE.l, TUILE.h);
      personnage(c, a, t + p.x * 7);
      c.restore();
    }
    c.restore();
    // Textes en taille fixe, independante du zoom, pour rester lisibles.
    c.textAlign = 'center';
    for (const a of agents) {
      const p = places.get(a.id);
      const bas = ecran({ x: p.x, y: p.y + TUILE.h / 2 });
      const large = Math.max(110, (ECART - 14) * camera.z);
      c.font = 'bold 17px Arial';
      const nom = couper(c, a.nom, large);
      const fond = Math.max(c.measureText(nom).width, 76) + 10;
      c.fillStyle = '#022247e6';
      c.fillRect(bas.x - fond / 2, bas.y + 3, fond, 40);
      c.fillStyle = '#ffffff';
      c.fillText(nom, bas.x, bas.y + 19);
      c.font = '16px Arial';
      c.fillStyle = POINT[a.etat];
      c.fillText(LIBELLE[a.etat], bas.x, bas.y + 38);
      if (a.tache && camera.z >= 0.8) {
        c.fillStyle = '#fadba4';
        c.fillText(couper(c, a.tache, large), bas.x, bas.y + 57);
      }
    }
    if (erreur) {
      c.fillStyle = '#ffffff';
      c.font = '17px Arial';
      c.fillText(erreur, l / 2, 24);
    }
  }

  // Manette : stick droit et gachettes, inutilises par la navigation de cet ecran.
  function manette(dt) {
    const m = [...(navigator.getGamepads?.() || [])].find(x => x && x.connected !== false);
    if (!m || !document.hasFocus() || document.getElementById('manette-aide')?.hidden === false) return;
    const selection = typeof pad !== 'undefined' ? pad.selection() : null;
    if (selection && !contenu.contains(selection)) return;
    const reglage = Manette.controles(m, monde.profils);
    if (reglage.origine === 'inconnue') return;
    const etat = Manette.lire(m, reglage.table);
    camera.x += etat.dx * dt * 0.8 / camera.z;
    camera.y += etat.dy * dt * 0.8 / camera.z;
    if (etat.roles.has('gachette_g')) zoomer(1 - dt * 0.0015);
    if (etat.roles.has('gachette_d')) zoomer(1 + dt * 0.0015);
  }

  function image(t) {
    if (!racine.isConnected || !visible()) { boucle = 0; touches.clear(); return; }
    boucle = requestAnimationFrame(image);
    const dt = Math.min(50, t - precedent || 16);
    precedent = t;
    if (cadrer && recentrer()) cadrer = false;
    const sens = (a, b, c) => Number(touches.has(a) || touches.has(b)) - Number(c.some(x => touches.has(x)));
    camera.x += sens('arrowright', 'd', ['arrowleft', 'q']) * dt * 0.6 / camera.z;
    camera.y += sens('arrowdown', 's', ['arrowup', 'z']) * dt * 0.6 / camera.z;
    manette(dt);
    dessiner(t);
  }

  // Panneaux

  function dessinerListe() {
    const boite = trouver('#monde-liste');
    const actifId = boite.contains(document.activeElement) ? document.activeElement.dataset.cle : null;
    boite.innerHTML = agents.map(a => `<button type="button" class="monde-agent" data-monde="agent" data-cle="${echapper(a.id)}" aria-pressed="${a.id === choisi}">`
      + `<span class="monde-point monde-${a.etat}"></span><strong>${echapper(a.nom)}</strong><span>${LIBELLE[a.etat]}</span></button>`).join('')
      || `<p>${echapper(erreur || 'Lecture en cours.')}</p>`;
    if (actifId) boite.querySelector(`[data-cle="${CSS.escape(actifId)}"]`)?.focus();
  }

  function dessinerFiche() {
    const a = agent(choisi);
    trouver('[data-panneau="fiche"]').hidden = !a;
    if (!a) return;
    const pages = Math.max(1, Math.ceil(a.journal.length / PAR_PAGE));
    pageJournal = Math.min(pageJournal, pages - 1);
    const lignes = a.journal.slice(pageJournal * PAR_PAGE, (pageJournal + 1) * PAR_PAGE)
      .map(x => `<li title="${echapper(x.texte)}">${echapper(x.date.slice(5))} (${echapper(x.type)}) ${echapper(x.texte)}</li>`).join('');
    const parent = agent(a.parent);
    trouver('#monde-infos').innerHTML = `<div class="monde-tete"><h2>${echapper(a.nom)}</h2><button type="button" class="back" data-monde="fermer">Fermer</button></div>`
      + `<p class="monde-court" title="${echapper(a.role)}">${echapper(a.role || 'Rôle inconnu.')}</p>`
      + `<p><span class="monde-point monde-${a.etat}"></span><strong>${LIBELLE[a.etat]}</strong>${a.etat_declare ? ` (déclaré : ${echapper(libelle(a.etat_declare))})` : ''}${parent ? ` &#183; sous ${echapper(parent.nom)}` : ''}</p>`
      + `<p class="monde-court" title="${echapper(a.tache)}"><strong>Tâche :</strong> ${echapper(a.tache || 'inconnue')}</p>`
      + `<p><strong>Dernière déclaration :</strong> ${echapper(a.depuis || 'inconnue')}</p>`
      + `<h3>Journal</h3>${lignes ? `<ul class="monde-journal">${lignes}</ul>` : '<p>Aucune ligne de journal.</p>'}`
      + (pages > 1 ? `<p class="monde-pages"><button type="button" class="link" data-monde="recents" ${pageJournal ? '' : 'disabled'}>Plus récent</button> ${pageJournal + 1}/${pages} <button type="button" class="link" data-monde="anciens" ${pageJournal < pages - 1 ? '' : 'disabled'}>Plus ancien</button></p>` : '');
    trouver('#monde-retour').textContent = retours[a.id] || '';
  }

  function plier(nom, oui) {
    replie[nom] = oui;
    const section = trouver(`[data-panneau="${nom}"]`);
    section.classList.toggle('replie', oui);
    section.querySelector('.monde-titre').setAttribute('aria-expanded', String(!oui));
  }

  function ouvrir(id) {
    if (choisi) brouillons[choisi] = champ.value;
    choisi = id;
    pageJournal = 0;
    champ.value = brouillons[id] || '';
    plier('fiche', false);
    // La fiche prend la place du repertoire, qui se deplie d'un clic.
    plier('liste', Boolean(id));
    dessinerListe();
    dessinerFiche();
  }

  async function charger() {
    try {
      const lu = (await lireJson('/api/monde')).agents;
      erreur = '';
      if (JSON.stringify(lu) === JSON.stringify(agents)) return;
      const nouveaux = lu.map(a => a.id).join() !== agents.map(a => a.id).join();
      agents = lu;
      disposer();
      if (nouveaux) cadrer = true;
      dessinerListe();
      dessinerFiche();
    } catch (e) {
      erreur = `Le monde ne répond pas : ${e.message}`;
      if (!agents.length) dessinerListe();
    }
  }

  function monter() {
    if (!visible() || racine.isConnected) return;
    contenu.replaceChildren(racine);
    charger();
    if (!boucle) boucle = requestAnimationFrame(image);
  }

  // Greffe sur l'onglet existant.
  const pageClassique = pageOrchestrateur;
  pageOrchestrateur = () => {
    if (visible()) return '';
    const html = pageClassique();
    return orchestrateur.ouvert ? html
      : html.replace('</h1>', '</h1><p class="monde-retour-vue"><button type="button" class="action" data-monde="ouvrir">Voir le monde des agents</button></p>');
  };
  const afficherClassique = afficher;
  afficher = () => {
    if (visible() && racine.isConnected) return;
    afficherClassique();
    monter();
  };

  contenu.addEventListener('click', e => {
    const cible = e.target.closest('[data-monde]');
    if (!cible) return;
    const action = cible.dataset.monde;
    if (action === 'classique' || action === 'ouvrir') { actif = action === 'ouvrir'; afficher(); if (!actif) chargerOrchestrateur(); }
    else if (action === 'zoom-plus') zoomer(1.2);
    else if (action === 'zoom-moins') zoomer(1 / 1.2);
    else if (action === 'centrer') recentrer();
    else if (action === 'agent') {
      const p = places.get(cible.dataset.cle);
      ouvrir(cible.dataset.cle);
      // La vue ne bouge que si l'agent est hors champ.
      const c = p && ecran(p);
      if (c && (c.x < 0 || c.y < 0 || c.x > toile.clientWidth || c.y > toile.clientHeight)) Object.assign(camera, { x: p.x, y: p.y });
    } else if (action === 'fermer') ouvrir(null);
    else if (action === 'recents' || action === 'anciens') { pageJournal += action === 'anciens' ? 1 : -1; dessinerFiche(); }
    else if (action === 'plier') {
      const nom = cible.closest('[data-panneau]').dataset.panneau;
      plier(nom, !replie[nom]);
    }
  });

  toile.addEventListener('pointerdown', e => {
    if (e.button) return;
    const p = pointeur(e);
    glisse = { depart: p, dernier: p, deplace: false };
    toile.setPointerCapture(e.pointerId);
  });
  toile.addEventListener('pointermove', e => {
    if (!glisse) return;
    const p = pointeur(e);
    glisse.deplace ||= Math.hypot(p.x - glisse.depart.x, p.y - glisse.depart.y) > 5;
    if (glisse.deplace) {
      camera.x -= (p.x - glisse.dernier.x) / camera.z;
      camera.y -= (p.y - glisse.dernier.y) / camera.z;
    }
    glisse.dernier = p;
  });
  toile.addEventListener('pointerup', e => {
    if (glisse && !glisse.deplace) {
      const p = pointeur(e);
      const touche = agents.find(a => {
        const c = ecran(places.get(a.id));
        return Math.abs(p.x - c.x) <= TUILE.l / 2 * camera.z && Math.abs(p.y - c.y) <= TUILE.h / 2 * camera.z;
      });
      if (touche) ouvrir(touche.id);
    }
    glisse = null;
  });
  toile.addEventListener('pointercancel', () => { glisse = null; });
  toile.addEventListener('wheel', e => { e.preventDefault(); zoomer(e.deltaY < 0 ? 1.1 : 1 / 1.1, pointeur(e)); }, { passive: false });

  addEventListener('keydown', e => {
    const k = e.key.toLowerCase();
    if (!racine.isConnected || e.ctrlKey || e.altKey || e.metaKey || e.target.closest?.('input, textarea, select')) return;
    if (!['arrowup', 'arrowdown', 'arrowleft', 'arrowright', 'z', 'q', 's', 'd'].includes(k)) return;
    e.preventDefault();
    touches.add(k);
  });
  addEventListener('keyup', e => touches.delete(e.key.toLowerCase()));
  addEventListener('blur', () => touches.clear());
  addEventListener('resize', () => { cadrer = true; });

  champ.addEventListener('keydown', e => {
    if (e.key === 'Enter') { e.preventDefault(); trouver('#monde-form').requestSubmit(); }
  });

  trouver('#monde-form').addEventListener('submit', async e => {
    e.preventDefault();
    const id = choisi;
    const texte = champ.value.trim();
    const dire = message => { retours[id] = message; if (choisi === id) trouver('#monde-retour').textContent = message; };
    if (!texte) { dire('Écrivez le travail à confier.'); return; }
    const bouton = e.target.querySelector('button');
    bouton.disabled = true;
    try {
      await lireJson('/api/monde/travail', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ agent: id, texte }) });
      brouillons[id] = '';
      if (choisi === id) champ.value = '';
      dire('Ajouté à la boîte d\'entrée de la roadmap, à trier.');
    } catch (echec) {
      dire(echec.message);
    }
    bouton.disabled = false;
  });

  setInterval(() => { if (racine.isConnected && !document.hidden) charger(); }, 5000);

  const interface_ = { profils: {} };
  lireJson('/api/manette').then(r => { interface_.profils = r.profils || {}; }).catch(e => console.error(e));
  return interface_;
})();
