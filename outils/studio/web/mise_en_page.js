// Onglet Mise en page : applique les reglages enregistres sur tous les ecrans et les edite sur l'ecran reel.
const miseEnPage = (() => {
  const CHAMPS = ['gauche', 'haut', 'largeur', 'hauteur'];
  const LIBELLES = { gauche: 'x', haut: 'y', largeur: 'Largeur', hauteur: 'Hauteur' };
  const POIGNEES = ['n', 'ne', 'e', 'se', 's', 'so', 'o', 'no'];
  const FLECHES = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
  const HISTORIQUE_MAX = 100;
  const PAS_GRILLE = 10;
  const SEUIL_AIMANT = 6;
  const COULEURS_THEME = [['creme', 'Crème'], ['encre', 'Encre'], ['or', 'Or']];
  const LIBELLES_VISUELS = { texte: 'Taille du texte', marge: 'Marge intérieure', coins: 'Coins arrondis', opacite: 'Opacité' };
  const VALEURS_VISUELLES = { texte: 'Taille du texte (px)', marge: 'Marge intérieure (px)', coins: 'Coins arrondis (px)', opacite: 'Opacité' };

  let catalogue = null;
  let bornes = null;
  let reglages = { version: 1, ecrans: {}, theme: {} };
  let enregistres = JSON.stringify(reglages);
  let erreurLecture = '';
  let edition = null;
  let confirmation = false;
  let messagePage = '';
  let relance = 0;
  let profils = [];
  let erreurProfils = '';
  let profilNom = '';
  let profilASupprimer = null;
  let importEnAttente = null;

  const application = document.querySelector('.app');
  const defautsTheme = (() => {
    const style = getComputedStyle(document.documentElement);
    const lire = (variable, repli) => {
      const valeur = style.getPropertyValue(variable).trim();
      return /^#[0-9a-f]{6}$/i.test(valeur) ? valeur.toLowerCase() : repli;
    };
    return { creme: lire('--cream', '#fadba4'), encre: lire('--ink', '#011a37'), or: lire('--gold', '#f8b521') };
  })();
  const feuille = document.createElement('style');
  feuille.id = 'mep-regles';
  document.head.append(feuille);

  const elementDe = id => document.querySelector(`.app [data-ui="${id}"], .app[data-ui="${id}"]`);
  const zoom = () => Number(application.style.zoom) || 1;
  const grand = () => document.documentElement.classList.contains('ecran');
  const ENTETE = 'entete';
  const objetsDe = ecran => {
    if (!catalogue) return {};
    const entete = catalogue.entete || [];
    const communs = Object.entries(catalogue.communs);
    if (ecran === ENTETE) return Object.fromEntries(communs.filter(([id]) => entete.includes(id)));
    return { ...Object.fromEntries(communs.filter(([id]) => !entete.includes(id))), ...(catalogue.propres[ecran] || {}) };
  };
  const nomDe = id => objetsDe(edition?.ecran || vue.page)[id]?.nom || id;
  const copie = v => JSON.parse(JSON.stringify(v));
  const ecransCibles = id => {
    if (!catalogue || !edition) return [];
    return Object.keys(catalogue.ecrans).filter(e => e !== edition.ecran && e !== ENTETE && objetsDe(e)[id]);
  };

  function nombre(champ, valeur) {
    const [minimum, maximum] = bornes[champ];
    return Number.isFinite(valeur) && valeur >= minimum && valeur <= maximum;
  }

  // Application des reglages

  function dimensions() {
    const r = application.getBoundingClientRect();
    const echelle = zoom();
    return { L: r.width / echelle, H: r.height / echelle };
  }

  function axeDuParent(element) {
    const style = element?.parentElement && getComputedStyle(element.parentElement);
    if (!style || !style.display.includes('flex')) return '';
    return style.flexDirection.startsWith('column') ? 'colonne' : 'ligne';
  }

  function reglesObjet(id, r, L, H) {
    const element = elementDe(id);
    const axe = axeDuParent(element);
    const corps = [];
    const taille = [];
    const x = nombre('x', r.x) ? r.x : 0;
    const y = nombre('y', r.y) ? r.y : 0;
    const decalage = x || y ? [`translate:${x * L}px ${y * H}px`] : [];
    if (nombre('largeur', r.largeur)) {
      taille.push(`width:${r.largeur * L}px`, 'min-width:0', 'max-width:none');
      if (axe === 'ligne') taille.push(`flex:0 0 ${r.largeur * L}px`);
    }
    if (nombre('hauteur', r.hauteur)) {
      taille.push(`height:${r.hauteur * H}px`, 'min-height:0', 'max-height:none');
      if (axe === 'colonne') taille.push(`flex:0 0 ${r.hauteur * H}px`);
    }
    if (r.masque === true) corps.push('display:none');
    if (nombre('pile', r.pile)) {
      if (!element || getComputedStyle(element).position === 'static') corps.push('position:relative');
      corps.push(`z-index:${r.pile}`);
    }
    if (nombre('texte', r.texte)) corps.push(`font-size:${r.texte}px`);
    if (nombre('marge', r.marge)) corps.push(`padding:${r.marge}px`);
    if (nombre('coins', r.coins)) corps.push(`border-radius:${r.coins}px`, 'overflow:hidden');
    if (nombre('opacite', r.opacite)) corps.push(`opacity:${r.opacite}`);
    const regle = (selecteur, liste) => liste.length ? `${selecteur}{${liste.map(d => `${d}!important`).join(';')}}` : '';
    const cible = `html.ecran [data-ui="${id}"]`;
    // Un panneau replie garde sa taille repliee.
    // Le decalage est suspendu pendant que pages.js mesure : il ne doit pas creer de pages.
    return regle(cible, corps) + regle(`html.ecran:not(.mep-mesure) [data-ui="${id}"]`, decalage)
      + regle(`${cible}:not(.replie)`, taille);
  }

  function reglesTheme(theme) {
    const variables = [['creme', '--cream'], ['encre', '--ink'], ['or', '--gold']]
      .filter(([cle]) => /^#[0-9a-f]{6}$/i.test(theme[cle] || ''))
      .map(([cle, variable]) => `${variable}:${theme[cle].toLowerCase()}`);
    const polices = catalogue?.polices || [];
    const police = polices.includes(theme.police)
      ? `html.ecran body{font-family:"${theme.police}",serif!important}` : '';
    return (variables.length ? `html.ecran{${variables.join(';')}}` : '') + police;
  }

  function arrondir(champ, valeur) {
    const decimales = bornes[champ][2] || 0;
    const facteur = 10 ** decimales;
    return decimales ? Math.round(valeur * facteur) / facteur : valeur;
  }

  function valeurCalculee(id, champ) {
    const element = elementDe(id);
    if (!element) return '';
    const style = getComputedStyle(element);
    const lire = texte => {
      const valeur = parseFloat(texte);
      return Number.isFinite(valeur) ? valeur : '';
    };
    if (champ === 'texte') return lire(style.fontSize);
    if (champ === 'marge') return lire(style.paddingLeft);
    if (champ === 'coins') return lire(style.borderTopLeftRadius);
    if (champ === 'opacite') return lire(style.opacity);
    return '';
  }

  function coinsSansEffet(id) {
    const element = elementDe(id);
    if (!element) return false;
    const source = getComputedStyle(element).borderImageSource;
    return Boolean(source) && source !== 'none';
  }

  function appliquer(paginer = true) {
    if (!catalogue) return;
    // La feuille est videe avant les mesures : les styles calcules sont ceux sans reglage.
    feuille.textContent = '';
    if (grand()) {
      const ecran = vue.page;
      const connus = catalogue.ecrans[ecran] ? objetsDe(ecran) : {};
      const entete = objetsDe(ENTETE);
      const { L, H } = dimensions();
      const regles = (source, admis) => Object.entries(source || {})
        .filter(([id]) => /^[a-z0-9-]{1,32}$/.test(id) && admis[id])
        .map(([id, r]) => reglesObjet(id, r, L, H));
      feuille.textContent = reglesTheme(reglages.theme || {})
        + [...regles(reglages.ecrans[ENTETE], entete), ...regles(reglages.ecrans[ecran], connus)].join('\n');
    }
    if (paginer) pages.paginer();
  }

  // ajuster() est branche sur resize par app.js, donc avant : le zoom lu ici est a jour.
  function appliquerPuisRevoir() {
    appliquer(false);
    if (relance) return;
    relance = requestAnimationFrame(() => { relance = 0; appliquer(); });
  }

  // Mesures en pixels de reference, depuis le coin haut gauche de l'application

  function mesure(id) {
    const element = elementDe(id);
    if (!element) return null;
    const r = element.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) return null;
    const a = application.getBoundingClientRect();
    const echelle = zoom();
    return { gauche: (r.left - a.left) / echelle, haut: (r.top - a.top) / echelle, largeur: r.width / echelle, hauteur: r.height / echelle };
  }

  // Zone ou l'objet reste visible : l'application, reduite aux cadres qui le decoupent.
  function limites(id) {
    const d = dimensions();
    const a = application.getBoundingClientRect();
    const echelle = zoom();
    const zone = { gauche: 0, haut: 0, droite: d.L, bas: d.H };
    for (let n = elementDe(id)?.parentElement; n && n !== application; n = n.parentElement) {
      if (getComputedStyle(n).overflow === 'visible') continue;
      const r = n.getBoundingClientRect();
      zone.gauche = Math.max(zone.gauche, (r.left - a.left) / echelle);
      zone.haut = Math.max(zone.haut, (r.top - a.top) / echelle);
      zone.droite = Math.min(zone.droite, (r.right - a.left) / echelle);
      zone.bas = Math.min(zone.bas, (r.bottom - a.top) / echelle);
    }
    return zone;
  }

  function dedans(m, z) {
    return m.gauche >= z.gauche - 1 && m.haut >= z.haut - 1 && m.gauche + m.largeur <= z.droite + 1 && m.haut + m.hauteur <= z.bas + 1;
  }

  const visibleEntier = id => { const m = mesure(id); return Boolean(m) && dedans(m, limites(id)); };

  const defilement = () => document.documentElement.scrollWidth > innerWidth || document.documentElement.scrollHeight > innerHeight;

  // Modifications

  const instantane = () => JSON.stringify(reglages);
  const modifie = () => instantane() !== enregistres;

  function reglage(id) {
    const ecran = reglages.ecrans[edition.ecran] ||= {};
    return ecran[id] ||= {};
  }

  function nettoyer() {
    for (const [ecran, objets] of Object.entries(reglages.ecrans)) {
      for (const [id, r] of Object.entries(objets)) {
        for (const champ of ['x', 'y', 'largeur', 'hauteur']) {
          if (r[champ] === undefined) continue;
          r[champ] = Math.round(r[champ] * 10000) / 10000;
          if (!r[champ] && (champ === 'x' || champ === 'y')) delete r[champ];
        }
        if (!Object.keys(r).length) delete objets[id];
      }
      if (!Object.keys(objets).length) delete reglages.ecrans[ecran];
    }
  }

  function noter(avant) {
    if (instantane() === avant) return;
    edition.historique.push(avant);
    if (edition.historique.length > HISTORIQUE_MAX) edition.historique.shift();
    edition.refaire = [];
  }

  const borner = (champ, valeur) => Math.max(bornes[champ][0], Math.min(bornes[champ][1], valeur));

  // Amene un objet a la cible (champs absents inchanges). Rend faux si le reglage est refuse.
  function placer(id, cible) {
    if (!grand()) { dire('Fenêtre trop petite pour modifier.'); return false; }
    const depart = mesure(id);
    if (!depart) return false;
    const avant = instantane();
    const d = dimensions();
    const dedansAvant = Object.keys(objetsDe(edition.ecran)).filter(o => o !== id && visibleEntier(o));
    const voulu = { ...depart, ...cible };
    let corrige = false;
    const r = reglage(id);
    for (const [champ, total] of [['largeur', d.L], ['hauteur', d.H]]) {
      if (cible[champ] === undefined) continue;
      if (voulu[champ] > total + 1) corrige = true;
      r[champ] = borner(champ, voulu[champ] / total);
    }
    // La place naturelle se mesure apres la taille : le bord tenu ne saute pas.
    delete r.x;
    delete r.y;
    appliquer(false);
    const naturel = mesure(id);
    r.x = borner('x', (voulu.gauche - naturel.gauche) / d.L);
    r.y = borner('y', (voulu.haut - naturel.haut) / d.H);
    appliquer(false);
    let m = mesure(id);
    const zone = limites(id);
    if (!dedans(m, zone)) {
      const gauche = Math.max(zone.gauche, Math.min(m.gauche, zone.droite - m.largeur));
      const haut = Math.max(zone.haut, Math.min(m.haut, zone.bas - m.hauteur));
      r.x = borner('x', r.x + (gauche - m.gauche) / d.L);
      r.y = borner('y', r.y + (haut - m.haut) / d.H);
      corrige = true;
    }
    nettoyer();
    appliquer();
    const sorti = dedansAvant.find(o => mesure(o) && !visibleEntier(o));
    if (sorti || defilement()) {
      reglages = JSON.parse(avant);
      appliquer();
      dire(sorti ? `Réglage refusé : « ${nomDe(sorti)} » sortirait de l'écran.` : 'Réglage refusé : il créerait un défilement.');
      return false;
    }
    dire(corrige ? 'Objet ramené dans l\'écran.' : '');
    return true;
  }

  function operation(action) {
    const avant = instantane();
    action();
    noter(avant);
    dessinerPanneau();
  }

  function restaurer(source, destination) {
    const etat = edition[source].pop();
    if (!etat) return;
    edition[destination].push(instantane());
    reglages = JSON.parse(etat);
    appliquer();
    dire('');
    dessinerPanneau();
  }

  const annuler = () => restaurer('historique', 'refaire');
  const refaire = () => restaurer('refaire', 'historique');

  function reinitialiserObjet() {
    if (!edition.choisi) return;
    operation(() => { delete reglages.ecrans[edition.ecran]?.[edition.choisi]; nettoyer(); appliquer(); dire('Objet réinitialisé.'); });
  }

  function reinitialiserEcran() {
    operation(() => { delete reglages.ecrans[edition.ecran]; appliquer(); dire('Écran réinitialisé.'); });
  }

  const envoyer = (chemin, corps) => lireJson(chemin, {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corps)
  });

  async function enregistrer() {
    const envoye = instantane();
    dire('Enregistrement en cours.');
    try {
      const recu = (await envoyer('/api/mise_en_page', JSON.parse(envoye))).reglages;
      enregistres = JSON.stringify(recu);
      if (instantane() === envoye) reglages = recu;
      erreurLecture = '';
      appliquer();
      dire('Enregistré.');
      return true;
    } catch (erreur) {
      dire(erreur.message);
      return false;
    } finally {
      if (edition) dessinerPanneau();
    }
  }

  async function lire() {
    const recu = await lireJson('/api/mise_en_page');
    catalogue = recu.catalogue;
    bornes = recu.bornes;
    reglages = recu.reglages;
    enregistres = instantane();
    erreurLecture = recu.erreur || '';
    appliquerPuisRevoir();
  }

  // Edition : calque, cadres, poignees

  function creer(genre, id, parent) {
    const n = document.createElement(genre);
    if (id) n.id = id;
    parent.append(n);
    return n;
  }

  function entrer(ecran) {
    if (!catalogue || edition) return;
    if (!grand()) { messagePage = 'Fenêtre trop petite : 1100 × 560 au minimum.'; dessinerPage(); return; }
    document.activeElement?.blur();
    edition = { ecran, choisi: null, historique: [], refaire: [], gauche: false, sortie: false, message: '', glisse: null, cadres: new Map(), magnetisme: true, visuelOuvert: true };
    monter();
  }

  function monter() {
    const ecran = edition.ecran;
    application.inert = false;
    document.querySelector(`[data-ui="sous-onglets"] [data-page="${ecran === ENTETE ? 'jeux' : ecran}"]`).click();
    application.inert = true;
    edition.calque = creer('div', 'mep-calque', document.body);
    const guideV = creer('div', '', edition.calque);
    const guideH = creer('div', '', edition.calque);
    guideV.className = 'mep-guide mep-guide-v';
    guideH.className = 'mep-guide mep-guide-h';
    guideV.hidden = true;
    guideH.hidden = true;
    edition.guides = { v: guideV, h: guideH };
    edition.poignees = creer('div', 'mep-poignees', edition.calque);
    for (const sens of POIGNEES) {
      const p = creer('div', '', edition.poignees);
      p.className = `mep-poignee mep-${sens}`;
      p.dataset.sens = sens;
    }
    edition.panneau = creer('aside', 'mep-panneau', document.body);
    edition.panneau.setAttribute('aria-label', 'Mise en page');
    for (const id of Object.keys(objetsDe(ecran))) {
      const cadre = creer('div', '', edition.calque);
      cadre.className = 'mep-cadre';
      cadre.dataset.objet = id;
      creer('span', '', cadre).textContent = nomDe(id);
      edition.cadres.set(id, cadre);
    }
    edition.calque.addEventListener('pointerdown', saisir);
    edition.calque.addEventListener('pointermove', glisser);
    edition.calque.addEventListener('pointerup', lacher);
    edition.calque.addEventListener('pointercancel', lacher);
    edition.panneau.addEventListener('click', clicPanneau);
    edition.panneau.addEventListener('change', changementPanneau);
    edition.panneau.addEventListener('toggle', e => {
      if (e.target.classList?.contains('mep-visuel')) edition.visuelOuvert = e.target.open;
    }, true);
    dessinerPanneau();
    suivre();
  }

  function changerEcran(ecran) {
    if (!edition || ecran === edition.ecran || !catalogue?.ecrans[ecran]) return;
    cancelAnimationFrame(edition.boucle);
    edition.calque.remove();
    edition.panneau.remove();
    edition.ecran = ecran;
    edition.choisi = null;
    edition.glisse = null;
    edition.sortie = false;
    edition.message = '';
    edition.cadres = new Map();
    monter();
  }

  function suivre() {
    if (!edition) return;
    edition.boucle = requestAnimationFrame(suivre);
    const absents = [];
    const rects = [];
    for (const [id, cadre] of edition.cadres) {
      const element = elementDe(id);
      const r = element?.getBoundingClientRect();
      const visible = Boolean(r && r.width >= 1 && r.height >= 1);
      cadre.hidden = !visible;
      if (!visible) { absents.push(id); continue; }
      Object.assign(cadre.style, { left: `${r.left}px`, top: `${r.top}px`, width: `${r.width}px`, height: `${r.height}px` });
      cadre.classList.toggle('choisi', id === edition.choisi);
      rects.push({ id, cadre, r });
    }
    // Les petits objets passent devant les grands pour rester saisissables.
    rects.sort((a, b) => b.r.width * b.r.height - a.r.width * a.r.height).forEach((x, i) => { x.cadre.style.zIndex = i + 1; });
    const choisi = rects.find(x => x.id === edition.choisi);
    edition.poignees.hidden = !choisi;
    if (choisi) {
      const r = choisi.r;
      Object.assign(edition.poignees.style, { left: `${r.left}px`, top: `${r.top}px`, width: `${r.width}px`, height: `${r.height}px` });
    }
    edition.panneau.style.zoom = zoom();
    for (const bouton of edition.panneau.querySelectorAll('[data-objet]')) {
      bouton.classList.toggle('absent', absents.includes(bouton.dataset.objet));
    }
    const m = edition.choisi && mesure(edition.choisi);
    for (const champ of edition.panneau.querySelectorAll('input[data-champ]')) {
      champ.disabled = !m;
      if (champ !== document.activeElement) champ.value = m ? Math.round(m[champ.dataset.champ]) : '';
    }
  }

  function saisir(e) {
    if (e.button) return;
    const poignee = e.target.closest('.mep-poignee');
    const cadre = e.target.closest('.mep-cadre');
    if (!poignee && !cadre) return;
    e.preventDefault();
    document.activeElement?.blur();
    if (cadre) choisir(cadre.dataset.objet);
    const depart = mesure(edition.choisi);
    if (!depart) return;
    edition.glisse = { x: e.clientX, y: e.clientY, depart, sens: poignee?.dataset.sens || '', avant: instantane(), bouge: false };
    edition.calque.setPointerCapture(e.pointerId);
  }

  function glisser(e) {
    const g = edition?.glisse;
    if (!g) return;
    const echelle = zoom();
    const dx = (e.clientX - g.x) / echelle;
    const dy = (e.clientY - g.y) / echelle;
    if (!g.bouge && Math.hypot(dx, dy) * echelle < 3) return;
    g.bouge = true;
    const cible = cibleGlisse(g, dx, dy);
    if (edition.magnetisme && !e.altKey) {
      const rect = { ...g.depart, ...cible };
      const { ajustee, guides } = magnetiser(edition.choisi, rect, g.sens);
      const envoyee = {};
      for (const cle of Object.keys(cible)) envoyee[cle] = ajustee[cle];
      montrerGuides(guides);
      placer(edition.choisi, envoyee);
    } else {
      montrerGuides({ x: null, y: null });
      placer(edition.choisi, cible);
    }
  }

  // Magnetisme : grille de 10 px de reference et bords / centres des autres objets visibles.

  function ancres(id) {
    const x = [];
    const y = [];
    for (const autre of Object.keys(objetsDe(edition.ecran))) {
      if (autre === id) continue;
      const m = mesure(autre);
      if (!m) continue;
      x.push(m.gauche, m.gauche + m.largeur / 2, m.gauche + m.largeur);
      y.push(m.haut, m.haut + m.hauteur / 2, m.haut + m.hauteur);
    }
    return { x, y };
  }

  function accrocher(valeur, ancres, seuil) {
    let best = null;
    const essayer = (cible, guide) => {
      const delta = cible - valeur;
      if (Math.abs(delta) > seuil) return;
      if (!best || Math.abs(delta) < Math.abs(best.delta) - 1e-9
        || (Math.abs(delta) <= Math.abs(best.delta) + 1e-9 && guide && !best.guide)) {
        best = { delta, guide: guide ? cible : null };
      }
    };
    essayer(Math.round(valeur / PAS_GRILLE) * PAS_GRILLE, false);
    for (const a of ancres) essayer(a, true);
    return best;
  }

  function accrocherMouvement(position, taille, ancres, seuil) {
    let best = null;
    for (const facteur of [0, 0.5, 1]) {
      const valeur = position + taille * facteur;
      const a = accrocher(valeur, ancres, seuil);
      if (!a) continue;
      if (!best || Math.abs(a.delta) < Math.abs(best.delta) - 1e-9
        || (Math.abs(a.delta) <= Math.abs(best.delta) + 1e-9 && a.guide !== null && best.guide === null)) best = a;
    }
    return best;
  }

  function magnetiser(id, rect, sens) {
    const seuil = SEUIL_AIMANT / zoom();
    const { x: ax, y: ay } = ancres(id);
    const ajustee = { ...rect };
    const guides = { x: null, y: null };
    if (!sens) {
      const ox = accrocherMouvement(rect.gauche, rect.largeur, ax, seuil);
      const oy = accrocherMouvement(rect.haut, rect.hauteur, ay, seuil);
      if (ox) { ajustee.gauche += ox.delta; guides.x = ox.guide; }
      if (oy) { ajustee.haut += oy.delta; guides.y = oy.guide; }
      return { ajustee, guides };
    }
    if (sens.includes('e')) {
      const a = accrocher(rect.gauche + rect.largeur, ax, seuil);
      if (a) { ajustee.largeur += a.delta; guides.x = a.guide; }
    } else if (sens.includes('o')) {
      const a = accrocher(rect.gauche, ax, seuil);
      if (a) { ajustee.gauche += a.delta; ajustee.largeur -= a.delta; guides.x = a.guide; }
    }
    if (sens.includes('s')) {
      const a = accrocher(rect.haut + rect.hauteur, ay, seuil);
      if (a) { ajustee.hauteur += a.delta; guides.y = a.guide; }
    } else if (sens.includes('n')) {
      const a = accrocher(rect.haut, ay, seuil);
      if (a) { ajustee.haut += a.delta; ajustee.hauteur -= a.delta; guides.y = a.guide; }
    }
    return { ajustee, guides };
  }

  function montrerGuides(guides) {
    if (!edition?.guides) return;
    const a = application.getBoundingClientRect();
    const echelle = zoom();
    const d = dimensions();
    const { v, h } = edition.guides;
    v.hidden = guides.x === null;
    if (!v.hidden) Object.assign(v.style, { left: `${a.left + guides.x * echelle}px`, top: `${a.top}px`, height: `${d.H * echelle}px` });
    h.hidden = guides.y === null;
    if (!h.hidden) Object.assign(h.style, { top: `${a.top + guides.y * echelle}px`, left: `${a.left}px`, width: `${d.L * echelle}px` });
  }

  function cibleGlisse(g, dx, dy) {
    const d = dimensions();
    const s = g.depart;
    if (!g.sens) return { gauche: s.gauche + dx, haut: s.haut + dy };
    const cible = {};
    if (g.sens.includes('e')) cible.largeur = Math.max(d.L * bornes.largeur[0], s.largeur + dx);
    if (g.sens.includes('o')) {
      cible.largeur = Math.max(d.L * bornes.largeur[0], s.largeur - Math.max(dx, -s.gauche));
      cible.gauche = s.gauche + s.largeur - cible.largeur;
    }
    if (g.sens.includes('s')) cible.hauteur = Math.max(d.H * bornes.hauteur[0], s.hauteur + dy);
    if (g.sens.includes('n')) {
      cible.hauteur = Math.max(d.H * bornes.hauteur[0], s.hauteur - Math.max(dy, -s.haut));
      cible.haut = s.haut + s.hauteur - cible.hauteur;
    }
    return cible;
  }

  function lacher() {
    const g = edition?.glisse;
    if (!g) return;
    edition.glisse = null;
    montrerGuides({ x: null, y: null });
    noter(g.avant);
    dessinerPanneau();
  }

  function choisir(id) {
    edition.choisi = id;
    dire('');
    dessinerPanneau();
  }

  function voisin(pas) {
    const presents = Object.keys(objetsDe(edition.ecran)).filter(mesure);
    if (!presents.length) return;
    const i = presents.indexOf(edition.choisi);
    choisir(presents[i < 0 ? (pas > 0 ? 0 : presents.length - 1) : (i + pas + presents.length) % presents.length]);
  }

  // Panneau lateral

  function dire(texte) {
    if (!edition) return;
    edition.message = texte;
    const zone = edition.panneau.querySelector('[role="status"]');
    if (zone) zone.textContent = texte;
  }

  function dessinerPanneau() {
    if (!edition) return;
    const p = edition.panneau;
    const actif = p.contains(document.activeElement) ? document.activeElement.dataset.cle : '';
    const bouton = (action, libelle, inactif = false) => `<button type="button" data-mep="${action}" data-cle="${action}" ${inactif ? 'disabled' : ''}>${libelle}</button>`;
    const regles = reglages.ecrans[edition.ecran] || {};
    const choisi = edition.choisi;
    const r = choisi ? regles[choisi] || {} : {};
    const declaration = choisi ? objetsDe(edition.ecran)[choisi] : null;
    const estVisuel = Boolean(declaration?.visuel);
    const coinsGrise = Boolean(choisi && coinsSansEffet(choisi));
    const ciblesCommunes = choisi ? ecransCibles(choisi) : [];
    const champVisuel = (champ, desactive = false, note = '') => {
      const [minimum, maximum, decimales] = bornes[champ];
      const valeur = r[champ] ?? valeurCalculee(choisi, champ);
      const affichage = Number.isFinite(Number(valeur)) && valeur !== '' ? Number(Number(valeur).toFixed(decimales)) : '';
      return `<label>${VALEURS_VISUELLES[champ]}<input type="number" min="${minimum}" max="${maximum}" step="${champ === 'opacite' ? 0.05 : 1}" data-visuel="${champ}" data-cle="visuel-${champ}" value="${affichage}" ${desactive ? 'disabled' : ''}></label>`
        + (note ? `<p class="mep-note">${note}</p>` : '');
    };
    p.classList.toggle('a-gauche', edition.gauche);
    p.innerHTML = `<h2>${echapper(catalogue.ecrans[edition.ecran])}</h2>`
      + `<label class="mep-ecran">Écran<select data-mep-ecran data-cle="ecran">${Object.entries(catalogue.ecrans).map(([cle, nom]) =>
        `<option value="${cle}" ${cle === edition.ecran ? 'selected' : ''}>${echapper(nom)}</option>`).join('')}</select></label>`
      + `<p class="mep-etat">${modifie() ? 'Modifications non enregistrées' : 'Tout est enregistré'}</p>`
      + `<p class="mep-message" role="status">${echapper(edition.message)}</p>`
      + (edition.sortie
        ? `<div class="mep-sortie"><p>Quitter avec des modifications non enregistrées ?</p>${bouton('sortie-enregistrer', 'Enregistrer')}${bouton('sortie-abandonner', 'Abandonner')}${bouton('sortie-continuer', 'Continuer')}</div>`
        : '')
      + '<div class="mep-objets">' + Object.entries(objetsDe(edition.ecran)).map(([id, o]) =>
        `<button type="button" data-objet="${id}" data-cle="objet-${id}" aria-pressed="${id === edition.choisi}">${echapper(o.nom)}${regles[id]?.masque ? ' (masqué)' : ''}${regles[id] ? ' *' : ''}</button>`).join('') + '</div>'
      + `<div class="mep-champs">${CHAMPS.map(c => `<label>${LIBELLES[c]}<input type="number" step="1" data-champ="${c}" data-cle="champ-${c}"></label>`).join('')}</div>`
      + (choisi
        ? '<div class="mep-objet-reglages">'
          + `<label><input type="checkbox" data-mep-masque data-cle="masque" ${r.masque ? 'checked' : ''}> Masqué</label>`
          + `<div class="mep-pile"><span>Empilement</span>${bouton('devant', 'Devant')}${bouton('derriere', 'Derrière')}`
          + `<label>Valeur<input type="number" min="${bornes.pile[0]}" max="${bornes.pile[1]}" step="1" data-pile data-cle="pile" value="${r.pile ?? ''}"></label></div>`
          + '</div>'
        : '')
      + (estVisuel
        ? `<details class="mep-visuel" ${edition.visuelOuvert !== false ? 'open' : ''}><summary>Visuel</summary>`
          + champVisuel('texte')
          + champVisuel('marge')
          + champVisuel('coins', coinsGrise, coinsGrise ? 'Sans effet : ce cadre est dessiné par une image (border-image).' : '')
          + champVisuel('opacite')
          + '</details>'
        : '')
      + `<p class="mep-magnetisme"><label><input type="checkbox" data-mep-magnetisme data-cle="magnetisme" ${edition.magnetisme ? 'checked' : ''}> Magnétisme</label> <span class="muted">Alt : désactiver pendant le glisser.</span></p>`
      + '<div class="mep-actions">'
      + bouton('annuler', 'Annuler', !edition.historique.length) + bouton('refaire', 'Refaire', !edition.refaire.length)
      + bouton('objet', 'Réinitialiser l\'objet', !regles[edition.choisi]) + bouton('ecran', 'Réinitialiser l\'écran', !Object.keys(regles).length)
      + (choisi && ciblesCommunes.length ? bouton('tous-ecrans', 'Appliquer à tous les écrans', !regles[choisi]) : '')
      + bouton('enregistrer', 'Enregistrer', !modifie()) + bouton('cote', 'Changer de côté') + bouton('terminer', 'Terminer')
      + '</div>'
      + '<p class="mep-aide">Flèches : 1 px (Maj : 10). Alt : taille. Tab : objet. Entrée : valeurs. Suppr : réinitialiser. Ctrl+Z / Y. Ctrl+S. Échap : terminer.</p>';
    if (actif) p.querySelector(`[data-cle="${actif}"]:not([disabled])`)?.focus();
  }

  function clicPanneau(e) {
    const objet = e.target.closest('[data-objet]');
    if (objet) { choisir(objet.dataset.objet); return; }
    const action = e.target.closest('[data-mep]')?.dataset.mep;
    if (action === 'annuler') annuler();
    else if (action === 'refaire') refaire();
    else if (action === 'objet') reinitialiserObjet();
    else if (action === 'ecran') reinitialiserEcran();
    else if (action === 'enregistrer') enregistrer();
    else if (action === 'cote') { edition.gauche = !edition.gauche; dessinerPanneau(); }
    else if (action === 'devant') empiler('devant');
    else if (action === 'derriere') empiler('derriere');
    else if (action === 'tous-ecrans') appliquerTousEcrans();
    else if (action === 'terminer') terminer();
    else if (action === 'sortie-continuer') { edition.sortie = false; dessinerPanneau(); }
    else if (action === 'sortie-abandonner') abandonner();
    else if (action === 'sortie-enregistrer') enregistrer().then(ok => { if (ok) fermer(); });
  }

  function basculerMasque(masque) {
    if (!edition.choisi) return;
    const id = edition.choisi;
    const regles = reglages.ecrans[edition.ecran] || {};
    const autre = id === 'barre' ? 'contenu' : id === 'contenu' ? 'barre' : null;
    if (masque && autre && regles[autre]?.masque === true) {
      dire('Impossible de masquer la barre et le contenu ensemble.');
      dessinerPanneau();
      return;
    }
    operation(() => {
      const r = reglage(id);
      if (masque) r.masque = true;
      else delete r.masque;
      nettoyer();
      appliquer();
      dire(masque ? 'Objet masqué.' : 'Objet réaffiché.');
    });
  }

  function empiler(sens) {
    if (!edition.choisi) return;
    const regles = reglages.ecrans[edition.ecran] || {};
    const autres = Object.entries(regles).filter(([id]) => id !== edition.choisi)
      .map(([, r]) => Number(r.pile)).filter(Number.isFinite);
    const valeur = sens === 'devant'
      ? (autres.length ? Math.min(50, Math.max(...autres) + 1) : 1)
      : (autres.length ? Math.max(1, Math.min(...autres) - 1) : 1);
    operation(() => {
      reglage(edition.choisi).pile = valeur;
      appliquer();
      dire(sens === 'devant' ? 'Placé devant.' : 'Placé derrière.');
    });
  }

  function changerPile(valeur) {
    if (!edition.choisi || !Number.isInteger(valeur) || !nombre('pile', valeur)) { dessinerPanneau(); return; }
    operation(() => { reglage(edition.choisi).pile = valeur; appliquer(); });
  }

  function changerVisuel(champ, valeur) {
    if (!edition.choisi) return;
    if (valeur === '') {
      operation(() => {
        const r = reglage(edition.choisi);
        delete r[champ];
        nettoyer();
        appliquer();
        dire('Réglage visuel retiré.');
      });
      return;
    }
    const nombreValeur = Number(valeur);
    if (!Number.isFinite(nombreValeur) || !nombre(champ, nombreValeur)) {
      dire(`${LIBELLES_VISUELS[champ]} hors bornes (${bornes[champ][0]} à ${bornes[champ][1]}).`);
      dessinerPanneau();
      return;
    }
    operation(() => {
      reglage(edition.choisi)[champ] = arrondir(champ, nombreValeur);
      appliquer();
      dire('');
    });
  }

  function appliquerTousEcrans() {
    if (!edition.choisi) return;
    const id = edition.choisi;
    const source = reglages.ecrans[edition.ecran]?.[id];
    if (!source) { dire('Aucun réglage à recopier.'); return; }
    const cibles = ecransCibles(id);
    if (!cibles.length) { dire('Objet présent sur un seul écran.'); return; }
    const autre = id === 'barre' ? 'contenu' : id === 'contenu' ? 'barre' : null;
    if (source.masque && autre) {
      const conflit = cibles.find(e => reglages.ecrans[e]?.[autre]?.masque === true);
      if (conflit) {
        dire(`Impossible de masquer la barre et le contenu ensemble sur « ${catalogue.ecrans[conflit]} ».`);
        dessinerPanneau();
        return;
      }
    }
    operation(() => {
      for (const cible of cibles) {
        (reglages.ecrans[cible] ||= {})[id] = copie(source);
      }
      appliquer();
      dire(`Réglage recopié sur ${cibles.length} écran${cibles.length > 1 ? 's' : ''}.`);
    });
  }

  function changementPanneau(e) {
    const t = e.target;
    if (t.matches('[data-mep-ecran]')) { changerEcran(t.value); return; }
    if (t.matches('[data-mep-magnetisme]')) { edition.magnetisme = t.checked; return; }
    if (t.matches('[data-mep-masque]')) { basculerMasque(t.checked); return; }
    if (t.dataset.pile !== undefined) { changerPile(Number(t.value)); return; }
    if (t.dataset.visuel !== undefined) { changerVisuel(t.dataset.visuel, t.value); return; }
    const champ = t.dataset.champ;
    if (!champ || !edition.choisi) return;
    const valeur = Number(t.value);
    if (t.value === '' || !Number.isFinite(valeur)) return;
    operation(() => placer(edition.choisi, { [champ]: valeur }));
  }

  function terminer() {
    if (!modifie()) { fermer(); return; }
    edition.sortie = true;
    dessinerPanneau();
    edition.panneau.querySelector('[data-mep="sortie-enregistrer"]').focus();
  }

  async function abandonner() {
    try {
      await lire();
    } catch (erreur) {
      reglages = JSON.parse(enregistres);
      appliquer();
    }
    fermer();
  }

  function fermer() {
    cancelAnimationFrame(edition.boucle);
    edition.calque.remove();
    edition.panneau.remove();
    edition = null;
    application.inert = false;
    document.querySelector('[data-ui="sous-onglets"] [data-page="miseenpage"]').click();
  }

  function clavier(e) {
    if (!edition) return;
    const dansPanneau = edition.panneau.contains(document.activeElement);
    const dansChamp = document.activeElement?.matches('input');
    const touche = e.key.toLowerCase();
    let fait = true;
    if ((e.ctrlKey || e.metaKey) && touche === 's') enregistrer();
    else if (e.key === 'Escape') {
      if (dansPanneau && !edition.sortie) document.activeElement.blur();
      else if (edition.sortie) { edition.sortie = false; dessinerPanneau(); }
      else terminer();
    } else if (dansChamp) return;
    else if ((e.ctrlKey || e.metaKey) && (touche === 'y' || (touche === 'z' && e.shiftKey))) refaire();
    else if ((e.ctrlKey || e.metaKey) && touche === 'z') annuler();
    else if (e.ctrlKey || e.metaKey) return;
    else if (FLECHES[e.key]) {
      const m = edition.choisi && mesure(edition.choisi);
      const [sx, sy] = FLECHES[e.key].map(v => v * (e.shiftKey ? 10 : 1));
      if (m) operation(() => placer(edition.choisi, e.altKey
        ? (sx ? { largeur: m.largeur + sx } : { hauteur: m.hauteur + sy })
        : { gauche: m.gauche + sx, haut: m.haut + sy }));
    } else if (e.key === 'Tab' && !dansPanneau) voisin(e.shiftKey ? -1 : 1);
    else if (e.key === 'Enter' && !dansPanneau) edition.panneau.querySelector('input:not([disabled])')?.focus();
    else if (e.key === 'Delete') reinitialiserObjet();
    else if (e.key === 'Alt') fait = true;
    else fait = false;
    // Les touches traitees n'atteignent ni l'ecran dessous ni les menus du navigateur.
    if (fait) e.preventDefault();
    e.stopPropagation();
  }

  // Page de l'onglet

  function page() {
    return '<article class="paper" id="mep-page"><h1>Mise en page</h1><div id="mep-corps"><p>Lecture en cours.</p></div></article>';
  }

  function majThemeEtat() {
    const zone = document.querySelector('[data-theme-etat]');
    if (zone) zone.textContent = modifie() ? 'Thème non enregistré.' : '';
  }

  function dessinerPage() {
    const corps = document.getElementById('mep-corps');
    if (!corps || !catalogue) return;
    const actif = corps.contains(document.activeElement) ? document.activeElement.dataset.cle : '';
    const bouton = (action, libelle, ecran = '') => `<button type="button" class="action" data-mep="${action}" data-ecran-mep="${echapper(ecran)}" data-cle="${action}-${echapper(ecran)}">${libelle}</button>`;
    const boutonProfil = (action, libelle, nom) => `<button type="button" class="action" data-mep="${action}" data-nom="${echapper(nom)}" data-cle="${action}-${echapper(nom)}">${libelle}</button>`;
    const regles = Object.keys(catalogue.ecrans).filter(e => reglages.ecrans[e]);
    const message = messagePage || erreurLecture;
    const theme = reglages.theme || {};
    const polices = catalogue.polices || [];
    corps.innerHTML = (message ? `<p class="notice" role="status">${echapper(message)}</p>` : '')
      + '<section><h2>Écran à modifier</h2><p class="muted">Sans réglage, l\'application reste telle quelle. La place libérée par un objet réduit reste vide.</p><p>'
      + Object.entries(catalogue.ecrans).map(([cle, nom]) => {
        const n = Object.keys(reglages.ecrans[cle] || {}).length;
        return bouton('modifier', `${echapper(nom)}${n ? ` (${n})` : ''}`, cle);
      }).join('') + '</p></section>'
      + '<section><h2>Réglages enregistrés</h2>'
      + (regles.length
        ? `<p>${regles.map(e => bouton('oublier', `Réinitialiser ${echapper(catalogue.ecrans[e])}`, e)).join('')}</p>`
        : '<p>Aucun réglage.</p>')
      + (confirmation
        ? `<div class="box"><p>Effacer les réglages de tous les écrans ?</p>${bouton('tout-oui', 'Confirmer')}${bouton('tout-non', 'Annuler')}</div>`
        : `<p>${bouton('tout', 'Tout réinitialiser')}</p>`)
      + '</section>'
      + '<section><h2>Thème</h2>'
      + '<p class="muted">Le thème agit par les variables CSS existantes (--cream, --ink, --gold) et la police du corps. Les couleurs écrites en dur dans style.css (fond, cadres, images) ne changent pas ; --gold n\'est utilisée nulle part dans style.css.</p>'
      + '<div class="mep-theme">'
      + COULEURS_THEME.map(([cle, libelle]) =>
        `<label>${libelle}<input type="color" data-theme-couleur="${cle}" data-cle="theme-${cle}" value="${theme[cle] || defautsTheme[cle]}"></label>`).join('')
      + `<label>Police<select data-theme-police data-cle="theme-police"><option value="">Par défaut</option>${polices.map(p =>
        `<option value="${echapper(p)}" ${theme.police === p ? 'selected' : ''}>${echapper(p)}</option>`).join('')}</select></label>`
      + '</div>'
      + `<p class="muted" data-theme-etat>${modifie() ? 'Thème non enregistré.' : ''}</p>`
      + `<p>${bouton('theme-enregistrer', 'Enregistrer le thème')}</p>`
      + '</section>'
      + '<section><h2>Profils</h2>'
      + `<p class="mep-profil-nom"><label>Nom<input type="text" maxlength="60" data-mep-profil-nom data-cle="profil-nom" value="${echapper(profilNom)}"></label> ${bouton('profil-enregistrer', 'Enregistrer sous')}</p>`
      + (erreurProfils ? `<p class="notice">${echapper(erreurProfils)}</p>` : '')
      + (profils.length
        ? '<ul class="mep-profils">' + profils.map(p =>
          `<li><span>${echapper(p.nom)} <span class="muted">${echapper(p.date || '')}</span></span><span>${boutonProfil('profil-charger', 'Charger', p.nom)}${boutonProfil('profil-supprimer', 'Supprimer', p.nom)}</span></li>`).join('') + '</ul>'
        : '<p>Aucun profil enregistré.</p>')
      + (profilASupprimer !== null
        ? `<div class="box"><p>Supprimer le profil « ${echapper(profilASupprimer)} » ?</p>${bouton('profil-supprimer-oui', 'Confirmer')}${bouton('profil-supprimer-non', 'Annuler')}</div>`
        : '')
      + '</section>'
      + '<section><h2>Export et import</h2>'
      + `<p>${bouton('exporter', 'Exporter le document')}</p>`
      + '<p><label>Importer un fichier JSON <input type="file" accept="application/json,.json" data-mep-import data-cle="import"></label></p>'
      + (importEnAttente
        ? `<div class="box"><p>Remplacer tous les réglages par le fichier « ${echapper(importEnAttente.nom)} » ?</p>${bouton('import-oui', 'Confirmer')}${bouton('import-non', 'Annuler')}</div>`
        : '')
      + '</section>';
    if (actif) [...corps.querySelectorAll('[data-cle]')].find(n => n.dataset.cle === actif)?.focus();
  }

  async function reinitialiser(corps) {
    try {
      reglages = (await envoyer('/api/mise_en_page/reinitialiser', corps)).reglages;
      enregistres = instantane();
      erreurLecture = '';
      messagePage = 'Réinitialisé.';
      appliquer();
    } catch (erreur) {
      messagePage = erreur.message;
    }
    dessinerPage();
  }

  async function chargerProfils() {
    try {
      const recu = await lireJson('/api/mise_en_page/profils');
      profils = Array.isArray(recu) ? recu : [];
      erreurProfils = '';
    } catch (erreur) {
      profils = [];
      erreurProfils = `Profils indisponibles : ${erreur.message}`;
    }
  }

  async function enregistrerTheme() {
    try {
      const recu = (await envoyer('/api/mise_en_page', reglages)).reglages;
      reglages = recu;
      enregistres = instantane();
      erreurLecture = '';
      appliquer();
      messagePage = 'Thème enregistré.';
    } catch (erreur) {
      messagePage = erreur.message;
    }
    dessinerPage();
  }

  async function enregistrerProfil() {
    const champ = document.querySelector('#mep-page [data-mep-profil-nom]');
    const nom = champ ? champ.value : profilNom;
    profilNom = nom;
    try {
      await envoyer('/api/mise_en_page/profils', { nom });
      profilNom = '';
      profilASupprimer = null;
      await chargerProfils();
      messagePage = `Profil « ${nom} » enregistré.`;
    } catch (erreur) {
      messagePage = erreur.message;
    }
    dessinerPage();
  }

  async function chargerProfil(nom) {
    try {
      reglages = (await envoyer('/api/mise_en_page/profils/charger', { nom })).reglages;
      enregistres = instantane();
      erreurLecture = '';
      appliquer();
      messagePage = `Profil « ${nom} » chargé.`;
    } catch (erreur) {
      messagePage = `Chargement refusé : ${erreur.message}`;
    }
    dessinerPage();
  }

  async function supprimerProfil(nom) {
    if (nom === null || nom === undefined) return;
    try {
      await envoyer('/api/mise_en_page/profils/supprimer', { nom });
      await chargerProfils();
      messagePage = `Profil « ${nom} » supprimé.`;
    } catch (erreur) {
      messagePage = `Suppression refusée : ${erreur.message}`;
    }
    dessinerPage();
  }

  function exporter() {
    const blob = new Blob([JSON.stringify(reglages, null, '\t')], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'mise_en_page.json';
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 0);
  }

  async function importer() {
    const attente = importEnAttente;
    if (!attente) return;
    importEnAttente = null;
    try {
      const reponse = await fetch('/api/mise_en_page', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: attente.texte
      });
      const corps = await reponse.json().catch(() => ({}));
      if (!reponse.ok) throw new Error(corps.erreur || `Erreur ${reponse.status}`);
      reglages = corps.reglages;
      enregistres = instantane();
      erreurLecture = '';
      appliquer();
      messagePage = 'Import effectué.';
    } catch (erreur) {
      messagePage = `Import refusé : ${erreur.message}`;
    }
    dessinerPage();
  }

  async function chargerPage() {
    messagePage = '';
    confirmation = false;
    profilASupprimer = null;
    importEnAttente = null;
    try {
      await lire();
    } catch (erreur) {
      messagePage = `Réglages indisponibles : ${erreur.message}`;
    }
    await chargerProfils();
    dessinerPage();
  }

  contenu.addEventListener('click', e => {
    const cible = e.target.closest('[data-mep]');
    if (!cible) return;
    const action = cible.dataset.mep;
    const ecran = cible.dataset.ecranMep;
    const nom = cible.dataset.nom;
    messagePage = '';
    if (action === 'modifier') entrer(ecran);
    else if (action === 'oublier') reinitialiser({ portee: 'ecran', ecran });
    else if (action === 'tout') { confirmation = true; dessinerPage(); }
    else if (action === 'tout-non') { confirmation = false; dessinerPage(); }
    else if (action === 'tout-oui') { confirmation = false; reinitialiser({ portee: 'tout' }); }
    else if (action === 'theme-enregistrer') enregistrerTheme();
    else if (action === 'profil-enregistrer') enregistrerProfil();
    else if (action === 'profil-charger') chargerProfil(nom);
    else if (action === 'profil-supprimer') { profilASupprimer = nom; dessinerPage(); }
    else if (action === 'profil-supprimer-non') { profilASupprimer = null; dessinerPage(); }
    else if (action === 'profil-supprimer-oui') {
      const aSupprimer = profilASupprimer;
      profilASupprimer = null;
      supprimerProfil(aSupprimer);
    } else if (action === 'exporter') exporter();
    else if (action === 'import-non') { importEnAttente = null; dessinerPage(); }
    else if (action === 'import-oui') importer();
  });

  contenu.addEventListener('input', e => {
    if (e.target.matches('[data-mep-profil-nom]')) profilNom = e.target.value;
  });

  contenu.addEventListener('change', e => {
    const t = e.target;
    if (t.matches('[data-theme-couleur]')) {
      if (!/^#[0-9a-f]{6}$/i.test(t.value)) return;
      (reglages.theme ||= {})[t.dataset.themeCouleur] = t.value.toLowerCase();
      appliquer();
      majThemeEtat();
      return;
    }
    if (t.matches('[data-theme-police]')) {
      reglages.theme ||= {};
      if (t.value === '') delete reglages.theme.police;
      else if ((catalogue.polices || []).includes(t.value)) reglages.theme.police = t.value;
      else { dessinerPage(); return; }
      appliquer();
      majThemeEtat();
      return;
    }
    if (t.matches('[data-mep-import]')) {
      const fichier = t.files && t.files[0];
      if (!fichier) return;
      fichier.text().then(texte => {
        importEnAttente = { nom: fichier.name || 'fichier', texte };
        messagePage = '';
        dessinerPage();
      }).catch(erreur => {
        messagePage = `Lecture impossible : ${erreur.message}`;
        dessinerPage();
      });
    }
  });

  addEventListener('keydown', clavier, true);
  addEventListener('ecran', appliquerPuisRevoir);
  addEventListener('resize', appliquerPuisRevoir);
  lire().then(dessinerPage).catch(erreur => console.error(erreur));

  return { actif: () => Boolean(edition), appliquer, page, dessinerPage, chargerPage };
})();

const pageMiseEnPage = () => miseEnPage.page();
const dessinerMiseEnPage = () => miseEnPage.dessinerPage();
const chargerMiseEnPage = () => miseEnPage.chargerPage();
