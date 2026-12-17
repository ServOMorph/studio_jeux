// Branchement de la manette sur l'interface : selection, actions, bandeau d'aide, onglet de reglage.
const pad = (() => {
  const ACTIONNABLES = 'button, a[href], input:not([type=hidden]), select, textarea, summary, audio[controls], video[controls]';
  const PAS_DEFILEMENT = 18;
  const DUREE_PASSER = 1500;
  const memoire = {};
  let profils = {};
  let avant = new Set();
  let repetitionEtat = { sens: '', prochain: 0 };
  let actif = false;
  let selection = null;
  let edition = null;
  let apprentissage = null;
  let maintenu = 0;
  let reprise = true;
  let messageFin = 0;
  let dernierePage = '';
  let inconnueSignalee = '';
  let prochainePage = 0;

  const creer = (id, classe) => {
    const n = document.createElement('div');
    n.id = id;
    n.hidden = true;
    if (classe) n.className = classe;
    document.body.append(n);
    return n;
  };
  const cadre = creer('manette-cadre');
  const bandeau = creer('manette-bandeau');
  const avis = creer('manette-avis');
  const aide = creer('manette-aide');
  avis.setAttribute('role', 'status');

  const manetteActive = () => [...(navigator.getGamepads?.() || [])].find(m => m && m.connected !== false) || null;

  function dire(texte) {
    avis.textContent = texte;
    avis.hidden = false;
    messageFin = performance.now() + 3500;
  }

  // Selection

  function visible(n) {
    const r = n.getBoundingClientRect();
    if (r.width < 1 || r.height < 1 || n.closest('[hidden]')) return false;
    return getComputedStyle(n).visibility !== 'hidden';
  }

  function cadreDefilant(n) {
    for (let p = n?.parentElement; p && p !== document.body; p = p.parentElement) {
      if (p.scrollHeight > p.clientHeight + 4 && /(auto|scroll)/.test(getComputedStyle(p).overflowY)) return p;
    }
    return null;
  }

  function dansLeCadre(n, conteneur) {
    if (!conteneur) return true;
    const r = n.getBoundingClientRect();
    const c = conteneur.getBoundingClientRect();
    return r.bottom > c.top + 2 && r.top < c.bottom - 2;
  }

  const candidats = () => [...document.querySelectorAll('.app :is(' + ACTIONNABLES + ')')].filter(visible);

  // Identite d'un element d'un rendu a l'autre.
  function signature(n) {
    const donnees = Object.entries(n.dataset).map(([c, v]) => `${c}=${v}`).join(',');
    const base = `${n.tagName}#${n.id}[${donnees}]${n.closest('.side') ? n.dataset.groupe || n.dataset.page : n.value === undefined || n.tagName !== 'BUTTON' ? '' : n.textContent.trim()}`;
    const semblables = [...document.querySelectorAll('.app ' + n.tagName)].filter(x => x.id === n.id && JSON.stringify(x.dataset) === JSON.stringify(n.dataset)
      && (n.tagName !== 'BUTTON' || x.textContent === n.textContent));
    return `${base}:${semblables.indexOf(n)}`;
  }

  function choisir(n, defiler = true) {
    if (!n) return;
    if (document.activeElement && document.activeElement !== n && document.activeElement.matches('textarea, input, select')) document.activeElement.blur();
    selection = { noeud: n, signature: signature(n), rect: n.getBoundingClientRect() };
    memoire[ecranCourant().id] = selection.signature;
    if (defiler) n.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    selection.rect = n.getBoundingClientRect();
    placerCadre();
  }

  const boutonOnglet = () => document.querySelector('.side button.active') || document.querySelector('.side button');

  // Apres un nouveau rendu ou un changement d'ecran : meme element, sinon le plus proche de l'ancienne place.
  function retrouver() {
    const page = ecranCourant().id;
    if (selection && page === dernierePage && selection.noeud.isConnected && visible(selection.noeud)) return;
    const liste = candidats();
    if (!liste.length) return;
    const voulue = page === dernierePage ? selection?.signature : memoire[page];
    let trouve = voulue && liste.find(n => signature(n) === voulue);
    if (!trouve && selection && page === dernierePage) {
      const distance = n => { const r = n.getBoundingClientRect(); return Math.hypot(r.left - selection.rect.left, r.top - selection.rect.top); };
      trouve = liste.reduce((a, b) => distance(b) < distance(a) ? b : a);
    }
    if (!trouve && selection?.noeud.isConnected && visible(selection.noeud)) trouve = selection.noeud;
    dernierePage = page;
    choisir(trouve || liste.find(n => n.closest('#content')) || boutonOnglet());
    dernierePage = page;
  }

  function voisins(depuis) {
    const conteneur = cadreDefilant(depuis);
    return candidats().filter(n => n !== depuis && (cadreDefilant(n) === conteneur || dansLeCadre(n, cadreDefilant(n))));
  }

  function voisin(depuis, sens) {
    const liste = voisins(depuis);
    const i = Manette.plusProche(depuis.getBoundingClientRect(), liste.map(n => n.getBoundingClientRect()), sens);
    return i < 0 ? null : liste[i];
  }

  function deplacer(sens) {
    // En mode mise en page, la manette ne clique pas sous le calque.
    if (typeof miseEnPage !== 'undefined' && miseEnPage.actif()) return;
    if (!aide.hidden) return;
    if (edition) { modifier(sens === 'haut' || sens === 'droite' ? 1 : -1); return; }
    if (!selection) return;
    const suivant = voisin(selection.noeud, sens);
    if (suivant) choisir(suivant);
    else cadreDefilant(selection.noeud)?.scrollBy(0, sens === 'bas' ? 80 : sens === 'haut' ? -80 : 0);
  }

  // Actions

  function raison(n) {
    if (n.id === 'chat-session') return n.title || 'La session Claude Code n\'écoute pas.';
    if (n.id === 'chat-envoyer') return 'Une réponse est en cours sur cet écran.';
    if (n.dataset.action) return n.title || 'Aucune commande enregistrée pour ce projet, ou elle est déjà en cours.';
    if (n.matches('.case')) return 'Case en lecture seule : l\'état vient du fichier du projet.';
    return n.title || 'Élément désactivé pour le moment.';
  }

  // Les listes et les nombres se reglent avec haut et bas : A valide, B annule.
  function modifier(pas) {
    const n = edition.noeud;
    if (n.tagName === 'SELECT') n.selectedIndex = Math.max(0, Math.min(n.options.length - 1, n.selectedIndex - pas));
    else {
      const unite = Number(n.step) > 0 ? Number(n.step) : 0.1;
      n.value = String(Math.max(Number(n.min || -Infinity), Math.min(Number(n.max || Infinity), Math.round((Number(n.value) + pas * unite) * 1000) / 1000)));
    }
  }

  function finirEdition(garder) {
    const { noeud, valeur } = edition;
    edition = null;
    if (!garder) noeud.value = valeur;
    else if (noeud.value !== valeur) {
      noeud.dispatchEvent(new Event('input', { bubbles: true }));
      noeud.dispatchEvent(new Event('change', { bubbles: true }));
    }
  }

  function valider() {
    const n = selection?.noeud;
    if (!n) return;
    if (edition) { finirEdition(true); return; }
    if (n.disabled) { dire(raison(n)); return; }
    if (n.tagName === 'SELECT' || n.type === 'number') {
      edition = { noeud: n, valeur: n.value };
      dire('Haut et bas pour choisir, A pour valider, B pour annuler.');
    } else if (n.tagName === 'TEXTAREA' || (n.tagName === 'INPUT' && !['checkbox', 'radio', 'button', 'submit'].includes(n.type))) {
      n.focus();
      dire('Saisie : au clavier, ou à la voix avec le bouton micro.');
    } else if (n.tagName === 'AUDIO' || n.tagName === 'VIDEO') {
      if (n.paused) n.play().catch(() => dire('Lecture refusée : cliquez une fois dans la page avec la souris.'));
      else n.pause();
    } else n.click();
  }

  function retour() {
    if (edition) { finirEdition(false); return; }
    if (!aide.hidden) { aide.hidden = true; return; }
    const fermer = ['#content [data-orc="detail"]', '#content [data-orc="ensemble"]', '#content [data-asset="fermer"]', '#content [data-effacer]', '#content .back']
      .map(s => document.querySelector(s)).find(n => n && visible(n));
    if (fermer) fermer.click();
    else choisir(boutonOnglet());
  }

  function changerOnglet(pas) {
    const liste = [...document.querySelectorAll('.side button')];
    const i = liste.findIndex(b => b.classList.contains('active'));
    const suivant = liste[(i + pas + liste.length) % liste.length];
    suivant.click();
    choisir(suivant);
  }

  function changerSousOnglet(pas) {
    const liste = [...document.querySelectorAll('[data-ui="sous-onglets"] [role="tab"]')].filter(visible);
    if (!liste.length) return;
    const i = liste.findIndex(b => b.getAttribute('aria-selected') === 'true');
    const suivant = liste[(i + pas + liste.length) % liste.length];
    suivant.click();
    choisir([...document.querySelectorAll('[data-ui="sous-onglets"] [role="tab"][aria-selected="true"]')][0]);
  }

  function chat() {
    const panneau = document.getElementById('chat');
    const champ = document.getElementById('chat-input');
    const replier = document.getElementById('chat-replier');
    if (panneau.classList.contains('replie')) replier.click();
    else if (selection?.noeud === champ) { replier.click(); choisir(replier); return; }
    choisir(champ);
  }

  function agir(role) {
    // En mode mise en page, la manette ne clique pas sous le calque.
    if (typeof miseEnPage !== 'undefined' && miseEnPage.actif()) return;
    // L'aide ouverte capte tout, sauf Select et B qui la ferment.
    if (!aide.hidden && role !== 'select' && role !== 'face_droite') return;
    if (role === 'face_bas') valider();
    else if (role === 'face_droite') retour();
    else if (edition) return;
    else if (role === 'face_gauche') {
      const micro = document.getElementById('chat-micro');
      if (micro && !micro.disabled) micro.click();
      dire('Micro : dictée demandée.');
      // Le message de la voix arrive apres coup, parfois dans un chat replie.
      setTimeout(() => { const info = document.getElementById('voix-info')?.textContent; if (info) dire(info); }, 700);
    } else if (role === 'face_haut') chat();
    else if (role === 'epaule_g') changerOnglet(-1);
    else if (role === 'epaule_d') changerOnglet(1);
    else if (role === 'gachette_g') changerSousOnglet(-1);
    else if (role === 'gachette_d') changerSousOnglet(1);
    else if (role === 'start') document.getElementById('chat-envoyer').click();
    else if (role === 'select') basculerAide();
  }

  // Aide

  function noms() {
    const m = manetteActive();
    return Manette.noms(m ? m.id : '');
  }

  function lignesAide() {
    const n = noms();
    return [['Croix ou stick gauche', 'Déplacer la sélection'], [n.face_bas, 'Valider'], [n.face_droite, 'Retour'],
      [`${n.epaule_g} / ${n.epaule_d}`, 'Onglet précédent / suivant'], [`${n.gachette_g} / ${n.gachette_d}`, 'Sous-onglet précédent / suivant'],
      ['Stick droit', 'Faire défiler'], [n.face_gauche, 'Dictée : démarrer ou arrêter'], [n.face_haut, 'Chat : champ de message, puis replier'],
      [n.start, 'Envoyer le message'], [n.select, 'Afficher ou masquer cette aide']];
  }

  function basculerAide() {
    aide.innerHTML = `<h2>Commandes à la manette</h2><table>${lignesAide().map(([b, a]) => `<tr><th>${echapper(b)}</th><td>${echapper(a)}</td></tr>`).join('')}</table>`;
    aide.hidden = !aide.hidden;
  }

  function dessinerBandeau() {
    const n = noms();
    const parties = [`${n.face_bas} valider`, `${n.face_droite} retour`, `${n.epaule_g}/${n.epaule_d} onglets`];
    if (document.querySelector('[data-ui="sous-onglets"] [role="tab"]:not([hidden])')) parties.push(`${n.gachette_g}/${n.gachette_d} sous-onglets`);
    if (selection && cadreDefilant(selection.noeud)) parties.push('stick droit : défiler');
    parties.push(`${n.face_gauche} micro`, `${n.face_haut} chat`, `${n.start} envoyer`, `${n.select} aide`);
    const texte = parties.join('  ·  ');
    if (bandeau.textContent !== texte) bandeau.textContent = texte;
  }

  function placerCadre() {
    if (!actif || !selection?.noeud.isConnected) { cadre.hidden = true; return; }
    const r = selection.noeud.getBoundingClientRect();
    Object.assign(cadre.style, { left: `${r.left - 5}px`, top: `${r.top - 5}px`, width: `${r.width + 10}px`, height: `${r.height + 10}px` });
    cadre.classList.toggle('edition', Boolean(edition));
    cadre.hidden = false;
  }

  function activer(oui) {
    if (actif === oui) return;
    actif = oui;
    document.documentElement.classList.toggle('manette', oui);
    bandeau.hidden = !oui;
    if (!oui) { cadre.hidden = true; aide.hidden = true; edition = null; }
    ajuster();
  }

  // Reglage

  function pageReglage() {
    const m = manetteActive();
    const tete = '<article class="paper" data-ui="panneau"><h1>Manette</h1>';
    if (apprentissage) {
      const [, consigne] = Manette.EMPLACEMENTS[apprentissage.etape] || ['', ''];
      return `${tete}<p>Étape ${apprentissage.etape + 1} sur ${Manette.EMPLACEMENTS.length}</p><p class="notice" id="pad-consigne">${echapper(consigne)}</p>`
        + '<p class="muted">Relâchez entre deux consignes. Pour passer : maintenez 1,5 s un bouton déjà réglé, ou Espace, ou le bouton ci-dessous.</p>'
        + '<p><button class="action" data-pad="passer">Passer</button><button class="link" data-pad="annuler">Annuler</button></p></article>';
    }
    const origine = { profil: 'boutons appris', standard: 'disposition standard', nsw: 'PowerA NSW (à confirmer par l\'apprentissage)', inconnue: 'non reconnue : lancez l\'apprentissage' };
    const etat = m
      ? `<p><strong>${echapper(m.id)}</strong><br>Noms affichés : ${Manette.disposition(m.id)}. Réglage : ${origine[Manette.controles(m, profils).origine]}.</p>`
      : '<p>Aucune manette détectée. Branchez-la puis appuyez sur un bouton.</p>';
    return `${tete}${etat}<p><button class="action" data-pad="apprendre" ${m ? '' : 'disabled'}>Apprendre les boutons</button>`
      + `<button class="link" data-pad="defaut" ${m && profils[m.id] ? '' : 'disabled'}>Revenir au réglage par défaut</button></p>`
      + `<h2>Commandes</h2><ul>${lignesAide().map(([b, a]) => `<li><strong>${echapper(b)}</strong> : ${echapper(a)}</li>`).join('')}</ul>`
      + '<h2>Ce qui reste à la souris ou au clavier</h2><ul><li>Saisir du texte (ou le dicter).</li><li>Sélectionner une zone pour une capture.</li><li>La visionneuse 3D et l\'intérieur de la maquette.</li></ul></article>';
  }

  const redessiner = () => { if (vue.page === 'manette') afficher(); };

  function ouvrirReglage() {
    const b = document.querySelector('[data-ui="sous-onglets"] [data-page="manette"]');
    if (vue.page !== 'manette') b.click();
  }

  function commencer() {
    const m = manetteActive();
    if (!m) return;
    apprentissage = Manette.demarrerApprentissage();
    maintenu = 0;
    ouvrirReglage();
    redessiner();
  }

  async function enregistrer(identifiant, controles) {
    try {
      await lireJson('/api/manette', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ id: identifiant, controles }) });
      if (controles) profils[identifiant] = controles;
      else delete profils[identifiant];
      dire(controles ? 'Réglage enregistré.' : 'Réglage par défaut rétabli.');
    } catch (erreur) {
      dire(`Enregistrement impossible : ${erreur.message}`);
    }
    redessiner();
  }

  function finir() {
    const m = manetteActive();
    const controles = apprentissage.controles;
    apprentissage = null;
    reprise = true;
    if (m && Object.keys(controles).length) enregistrer(m.id, controles);
    else redessiner();
  }

  function passer() {
    apprentissage = Manette.passer(apprentissage);
    maintenu = 0;
    if (Manette.termine(apprentissage)) finir();
    else redessiner();
  }

  function suivreApprentissage(m, instant) {
    const suivant = Manette.apprendre(apprentissage, m);
    if (suivant !== apprentissage) {
      const change = suivant.etape !== apprentissage.etape;
      apprentissage = suivant;
      if (Manette.termine(apprentissage)) finir();
      else if (change) redessiner();
    }
    if (!apprentissage) return;
    const deja = Manette.lire(m, apprentissage.controles).roles.size > 0;
    if (!deja) maintenu = 0;
    else if (!maintenu) maintenu = instant;
    else if (instant - maintenu > DUREE_PASSER) passer();
  }

  // Boucle

  function image(instant) {
    requestAnimationFrame(image);
    if (messageFin && instant > messageFin) { avis.hidden = true; messageFin = 0; }
    const m = manetteActive();
    // Sans le focus, un jeu lance a la main : la manette n'agit pas ici.
    if (!m || !document.hasFocus()) { reprise = true; return; }
    if (apprentissage) { activer(true); suivreApprentissage(m, instant); placerCadre(); return; }
    const reglage = Manette.controles(m, profils);
    if (reglage.origine === 'inconnue') {
      if (inconnueSignalee !== m.id && m.buttons.some(b => b.pressed)) {
        inconnueSignalee = m.id;
        dire('Manette non reconnue : apprentissage des boutons.');
        commencer();
      }
      return;
    }
    const etat = Manette.lire(m, reglage.table);
    // Au retour du focus, les boutons deja enfonces ne comptent pas.
    if (reprise) { avant = etat.roles; reprise = false; return; }
    const nouveaux = [...etat.roles].filter(r => !avant.has(r) && !r.startsWith('croix'));
    avant = etat.roles;
    const sens = Manette.direction(etat);
    const geste = nouveaux.length || sens || etat.dx || etat.dy;
    if (geste && !actif) {
      activer(true);
      dernierePage = '';
      retrouver();
      // Le premier geste montre la selection, il ne la deplace pas.
      repetitionEtat = { sens, prochain: instant + Manette.DELAI_REPETITION };
      return;
    }
    if (!actif) return;
    retrouver();
    const pas = Manette.repetition(repetitionEtat, sens, instant);
    repetitionEtat = pas.memoire;
    if (pas.agir) deplacer(sens);
    nouveaux.forEach(agir);
    if (etat.dy && selection && aide.hidden) {
      const cible = cadreDefilant(selection.noeud);
      if (cible) cible.scrollBy(0, etat.dy * PAS_DEFILEMENT);
      else if (instant > prochainePage) {
        // Sans defilement, le stick droit tourne les pages du cadre.
        const cadrePagine = selection.noeud.closest('[data-pagination]') || document.querySelector('#content [data-pagination]');
        if (cadrePagine?.querySelector(':scope > .pager')) pages.tourner(cadrePagine, Math.sign(etat.dy));
        prochainePage = instant + 500;
      }
    }
    dessinerBandeau();
    placerCadre();
  }

  addEventListener('mousemove', e => { if (e.movementX || e.movementY) activer(false); });
  // Apres le clic seulement : retirer le bandeau a l'appui deplacerait la cible.
  addEventListener('mouseup', e => { if (e.isTrusted) setTimeout(() => activer(false)); });
  addEventListener('keydown', e => {
    if (apprentissage && (e.code === 'Space' || e.code === 'Escape')) {
      e.preventDefault();
      if (e.code === 'Space') passer();
      else { apprentissage = null; reprise = true; redessiner(); }
    }
  });
  addEventListener('gamepadconnected', e => { dire(`Manette branchée : ${e.gamepad.id}`); redessiner(); });
  addEventListener('gamepaddisconnected', () => { apprentissage = null; activer(false); dire('Manette débranchée.'); redessiner(); });

  contenu.addEventListener('click', e => {
    const cible = e.target.closest('[data-pad]');
    if (!cible) return;
    const m = manetteActive();
    if (cible.dataset.pad === 'apprendre') commencer();
    else if (cible.dataset.pad === 'passer' && apprentissage) passer();
    else if (cible.dataset.pad === 'annuler') { apprentissage = null; reprise = true; redessiner(); }
    else if (cible.dataset.pad === 'defaut' && m) enregistrer(m.id, null);
  });

  lireJson('/api/manette').then(r => { profils = r.profils || {}; redessiner(); }).catch(erreur => console.error(erreur));
  requestAnimationFrame(image);

  return { pageReglage, candidats, voisin, choisir, selection: () => selection?.noeud || null };
})();
