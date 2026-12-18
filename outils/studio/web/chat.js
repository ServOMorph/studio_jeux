(() => {
  const panneau = document.getElementById('chat');
  const boite = document.getElementById('messages');
  const champ = document.getElementById('chat-input');
  const bouton = document.getElementById('chat-envoyer');
  const replier = document.getElementById('chat-replier');
  const vignettes = document.getElementById('chat-captures');
  const boutonCapture = document.getElementById('chat-capture');
  const infoCapture = document.getElementById('capture-info');
  const boutonSession = document.getElementById('chat-session');
  const boutonUrgent = document.getElementById('chat-urgent');
  const infoSession = document.getElementById('session-info');
  const PAR_MESSAGE = 4;
  const brouillons = {};
  const envois = new Set();
  let messages = [];
  let ecran = ecranCourant();
  let termines = null;
  let affiche = '';
  let minuterie = null;
  let guet = null;
  let panne = false;
  let ecoute = false;

  const brouillon = id => brouillons[id] ||= { texte: '', captures: [], erreur: '' };
  const ecranDe = m => m.ecran?.id || 'jeux';
  const enAttente = id => messages.some(m => m.etat === 'en_cours' && ecranDe(m) === id);
  const consulte = () => !panneau.classList.contains('replie') && !document.hidden;
  const aLire = m => m.lu === false && Boolean(m.texte);
  const sousEcran = (m, id) => ecranDe(m).startsWith(`${id}/`);
  const montres = new Set();
  let connus = null;
  const cleMessage = m => `${m.id}|${m.etat === 'en_cours'}`;

  function vignette(nom) {
    const lien = document.createElement('a');
    lien.href = `/api/captures/${nom}`;
    lien.target = '_blank';
    const image = document.createElement('img');
    image.src = lien.href;
    image.alt = 'Capture jointe';
    lien.append(image);
    return lien;
  }

  function dessinerMessages() {
    messages.filter(m => aLire(m) && sousEcran(m, ecran.id)).forEach(m => montres.add(m.id));
    const liste = [...messages.filter(m => ecranDe(m) === ecran.id), ...messages.filter(m => m.id && montres.has(m.id) && sousEcran(m, ecran.id))];
    const erreur = panne ? 'Le chat ne répond pas.' : brouillon(ecran.id).erreur;
    const etat = JSON.stringify([ecran.id, liste.map(m => [m.role, m.texte, m.etat, m.via, m.captures, m.mesure?.duree, m.relais, ecranDe(m)]), erreur]);
    if (etat === affiche) return;
    affiche = etat;
    boite.textContent = '';
    for (const m of liste) {
      const bloc = document.createElement('div');
      bloc.className = 'message';
      bloc.innerHTML = `<strong>${m.role === 'user' ? 'Vous' : m.via === 'session' ? 'Claude (session)' : 'Claude'} :</strong>`
        + (ecranDe(m) !== ecran.id ? ` <span class="pastille a-lire">À lire</span> <span class="muted">${echapper(m.ecran?.titre || '')}</span>` : '')
        + (m.relais ? `<p class="relais">${echapper(m.relais)}</p>` : '');
      const corps = document.createElement('div');
      corps.innerHTML = markdown(m.texte || (m.etat === 'en_cours' ? 'réponse en cours...' : ''));
      bloc.append(corps);
      if (m.role === 'assistant' && m.etat === 'terminee') plier.long(corps, m.texte, m.id);
      if (m.mesure?.duree) {
        const duree = document.createElement('small');
        duree.className = 'duree';
        duree.textContent = `${m.mesure.duree.toFixed(1).replace('.', ',')} s`;
        bloc.append(duree);
      }
      if (m.captures?.length) {
        const rang = document.createElement('div');
        rang.className = 'vignettes';
        rang.append(...m.captures.map(vignette));
        bloc.append(rang);
      }
      boite.append(bloc);
      if (connus && m.id && !connus.has(cleMessage(m)) && window.Fx?.message) Fx.message(bloc, { urgent: m.priorite === 'urgent' });
    }
    connus = new Set(messages.filter(m => m.id).map(cleMessage));
    if (erreur) {
      const p = document.createElement('p');
      p.textContent = erreur;
      boite.append(p);
    }
    boite.scrollTop = boite.scrollHeight;
  }

  function dessinerCaptures() {
    vignettes.textContent = '';
    brouillon(ecran.id).captures.forEach((nom, i) => {
      const bloc = document.createElement('span');
      const retirer = document.createElement('button');
      retirer.type = 'button';
      retirer.textContent = '×';
      retirer.setAttribute('aria-label', `Retirer la capture ${i + 1}`);
      retirer.addEventListener('click', () => {
        brouillon(ecran.id).captures.splice(i, 1);
        dessinerCaptures();
      });
      bloc.append(vignette(nom), retirer);
      vignettes.append(bloc);
    });
  }

  // La pastille compte les reponses enregistrees non lues : elle survit au rechargement de la page.
  function pastilles() {
    const nonLus = messages.filter(aLire);
    replier.classList.toggle('nouveau', nonLus.length > 0);
    replier.dataset.nouveau = nonLus.length || '';
    replier.title = nonLus.length ? `Chat : ${nonLus.length} réponse${nonLus.length > 1 ? 's' : ''} à lire (${[...new Set(nonLus.map(m => m.ecran?.titre || 'Jeux'))].join(', ')})` : 'Chat';
    const parGroupe = {};
    document.querySelectorAll('[data-ui="sous-onglets"] [data-page]').forEach(b => {
      const page = b.dataset.page;
      const lot = nonLus.filter(m => ecranDe(m).split('/')[0] === page);
      const nom = PAGES[page];
      const libelle = lot.length ? `${nom} : réponse non lue (${[...new Set(lot.map(m => m.ecran?.titre || 'Jeux'))].join(', ')})` : nom;
      const monte = lot.length > Number(b.dataset.nouveau || 0);
      b.classList.toggle('nouveau', lot.length > 0);
      b.dataset.nouveau = lot.length || '';
      if (monte && window.Fx?.play) Fx.play(b, 'fx-badge-go', 300);
      b.title = libelle;
      b.setAttribute('aria-label', libelle);
      if (lot.length) parGroupe[b.dataset.groupe] = (parGroupe[b.dataset.groupe] || 0) + lot.length;
    });
    document.querySelectorAll('.side button[data-groupe]').forEach(b => {
      const groupe = b.dataset.groupe;
      const total = parGroupe[groupe] || 0;
      const nom = b.querySelector('.repli')?.textContent || groupe;
      const libelle = total ? `${nom} : réponse non lue (${total})` : nom;
      if (total > Number(b.dataset.nouveau || 0) && window.Fx?.play) Fx.play(b, 'fx-badge-go', 300);
      b.classList.toggle('nouveau', total > 0);
      b.dataset.nouveau = total || '';
      b.title = libelle;
      b.setAttribute('aria-label', libelle);
    });
  }

  function marquerLu() {
    const id = ecran.id;
    const lot = messages.filter(m => m.lu === false && (ecranDe(m) === id || sousEcran(m, id)));
    if (!lot.length || !consulte()) return;
    lot.forEach(m => { m.lu = true; });
    for (const lu of new Set(lot.map(ecranDe))) {
      lireJson('/api/chat/lu', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ecran: lu })
      }).catch(erreur => console.error(erreur));
    }
  }

  function activer() {
    bouton.disabled = envois.has(ecran.id) || enAttente(ecran.id);
    boutonSession.disabled = bouton.disabled || !ecoute;
    boutonUrgent.disabled = envois.has(ecran.id);
    infoSession.hidden = ecoute;
    boutonSession.title = ecoute ? 'Envoyer à la session Claude Code' : infoSession.textContent;
  }

  function dessiner() {
    messages.filter(m => aLire(m) && sousEcran(m, ecran.id)).forEach(m => montres.add(m.id));
    marquerLu();
    pastilles();
    document.getElementById('chat-ecran').textContent = `Écran : ${ecran.titre}`;
    activer();
    dessinerMessages();
    dessinerCaptures();
  }

  // Seule une reponse arrivee apres l'ouverture de la page est lue a voix haute.
  function recevoir(liste) {
    messages = liste;
    const finis = messages.filter(m => m.role === 'assistant' && m.id && m.etat !== 'en_cours');
    if (termines) {
      for (const m of finis) {
        if (!termines.has(m.id) && m.etat === 'terminee' && ecranDe(m) === ecran.id) {
          window.dispatchEvent(new CustomEvent('chat:reponse', { detail: m }));
        }
      }
    }
    termines = new Set(finis.map(m => m.id));
  }

  async function actualiser() {
    clearTimeout(minuterie);
    try {
      const [liste, etat] = await Promise.all([lireJson('/api/chat'), lireJson('/api/chat/etat')]);
      ecoute = etat.session;
      panne = false;
      recevoir(liste);
    } catch (e) {
      panne = true;
    }
    dessiner();
    clearTimeout(minuterie);
    const enCours = messages.filter(m => m.etat === 'en_cours');
    const delai = enCours.some(m => m.via !== 'session') ? 400 : enCours.length ? 1500 : 4000;
    minuterie = setTimeout(actualiser, delai);
  }

  async function joindre(image, id) {
    const captures = brouillon(id).captures;
    if (captures.length >= PAR_MESSAGE) {
      infoCapture.textContent = `${PAR_MESSAGE} captures au plus par message.`;
      return;
    }
    try {
      const { nom } = await lireJson('/api/captures', { method: 'POST', headers: { 'Content-Type': 'image/png' }, body: image });
      captures.push(nom);
      infoCapture.textContent = '';
    } catch (erreur) {
      infoCapture.textContent = `Capture refusée : ${erreur.message}`;
    }
    if (id === ecran.id) dessinerCaptures();
  }

  async function lirePressePapiers() {
    for (const element of await navigator.clipboard.read()) {
      if (element.types.includes('image/png')) return element.getType('image/png');
    }
    return null;
  }

  async function identiques(a, b) {
    if (!a || !b || a.size !== b.size) return false;
    const [x, y] = await Promise.all([a, b].map(async image => new Uint8Array(await image.arrayBuffer())));
    return x.every((octet, i) => octet === y[i]);
  }

  async function retour() {
    const attente = guet;
    if (!attente || attente.lecture) return;
    attente.lecture = true;
    try {
      for (let essai = 0; essai < 8 && guet === attente; essai++) {
        const image = await lirePressePapiers();
        if (image && !await identiques(image, attente.avant)) {
          guet = null;
          await joindre(image, attente.ecran);
          return;
        }
        await new Promise(suite => setTimeout(suite, 300));
      }
      if (guet === attente) infoCapture.textContent = 'Aucune nouvelle capture lue. Collez-la avec Ctrl+V dans le champ.';
    } catch (erreur) {
      guet = null;
      infoCapture.textContent = 'Lecture du presse-papiers refusée. Collez la capture avec Ctrl+V dans le champ.';
    } finally {
      attente.lecture = false;
    }
  }

  boutonCapture.addEventListener('click', async () => {
    const attente = { ecran: ecran.id, avant: null, parti: false, lecture: false };
    boutonCapture.disabled = true;
    try {
      attente.avant = await lirePressePapiers().catch(() => null);
      guet = attente;
      infoCapture.textContent = 'Sélectionnez une zone de l\'écran.';
      await lireJson('/api/capture/ouvrir', { method: 'POST' });
    } catch (erreur) {
      guet = null;
      infoCapture.textContent = `${erreur.message} Collez une image avec Ctrl+V dans le champ.`;
    }
    boutonCapture.disabled = false;
  });

  addEventListener('blur', () => { if (guet) guet.parti = true; });
  addEventListener('focus', () => { if (guet?.parti) retour(); });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) dessiner(); });

  champ.addEventListener('paste', e => {
    const images = [...e.clipboardData.items].filter(x => x.type === 'image/png').map(x => x.getAsFile());
    if (!images.length) return;
    e.preventDefault();
    guet = null;
    const id = ecran.id;
    images.reduce((suite, image) => suite.then(() => joindre(image, id)), Promise.resolve());
  });

  async function envoyer(session = false, urgent = false) {
    const cible = ecran;
    const saisie = brouillon(cible.id);
    const message = champ.value.trim();
    const captures = [...saisie.captures];
    if ((!message && !captures.length) || envois.has(cible.id) || (!urgent && enAttente(cible.id))) return;
    envois.add(cible.id);
    activer();
    saisie.erreur = '';
    try {
      await lireJson('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message, ecran: cible, captures, session, urgent })
      });
      saisie.captures.splice(0, captures.length);
      window.Fx?.clearError?.(champ.form);
      if (ecran.id !== cible.id) saisie.texte = '';
      else if (champ.value.trim() === message) champ.value = '';
    } catch (erreur) {
      saisie.erreur = erreur.message;
      window.Fx?.error?.(champ.form);
    }
    envois.delete(cible.id);
    actualiser();
  }

  document.getElementById('chat-form').addEventListener('submit', e => {
    e.preventDefault();
    envoyer();
  });

  boutonSession.addEventListener('click', () => envoyer(true));
  boutonUrgent.addEventListener('click', () => envoyer(false, true));

  champ.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      champ.form.requestSubmit();
    }
  });

  window.addEventListener('chat:dicter', e => {
    if (e.detail.ecran === ecran.id) {
      champ.value = `${champ.value} ${e.detail.texte}`.trim();
      envoyer();
    } else {
      const saisie = brouillon(e.detail.ecran);
      saisie.texte = `${saisie.texte} ${e.detail.texte}`.trim();
    }
  });

  window.addEventListener('ecran', () => {
    const suivant = ecranCourant();
    if (suivant.id === ecran.id && suivant.titre === ecran.titre) return;
    if (suivant.id !== ecran.id) {
      brouillon(ecran.id).texte = champ.value;
      champ.value = brouillon(suivant.id).texte;
      infoCapture.textContent = '';
      montres.clear();
    }
    ecran = suivant;
    dessiner();
  });

  document.getElementById('chat-nouvelle').addEventListener('click', async () => {
    const cible = ecran;
    try {
      await lireJson('/api/chat/nouvelle', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ecran: cible })
      });
      brouillon(cible.id).erreur = '';
    } catch (erreur) {
      brouillon(cible.id).erreur = erreur.message;
    }
    actualiser();
  });

  replier.addEventListener('click', () => {
    const replie = panneau.classList.toggle('replie');
    replier.setAttribute('aria-expanded', String(!replie));
    dessiner();
  });

  actualiser();
})();
