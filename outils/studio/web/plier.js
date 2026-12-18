// Composant unique plier/deplier : sections a titre, listes marquees data-pli, reponses longues du chat.
const plier = (() => {
  const CLE = 'plis';
  const LONG = 300;
  const defauts = new Map();
  const stockage = typeof localStorage !== 'undefined' ? localStorage : null;

  // Etat : { cle: true (replie) | false (deplie) } ; une cle absente suit le defaut de la section.
  function lireEtat(magasin = stockage) {
    try {
      const valeur = JSON.parse(magasin.getItem(CLE));
      return valeur && typeof valeur === 'object' ? valeur : {};
    } catch (erreur) {
      return {};
    }
  }

  function noter(cle, replie, magasin = stockage) {
    const etat = lireEtat(magasin);
    etat[cle] = replie;
    try {
      magasin.setItem(CLE, JSON.stringify(etat));
    } catch (erreur) {
      console.error(erreur);
    }
  }

  const estReplie = (cle, defaut = false, magasin = stockage) => lireEtat(magasin)[cle] ?? defaut;

  // Le nombre entre parentheses change d'un rafraichissement a l'autre : il ne fait pas partie de la cle.
  const nomStable = texte => String(texte).replace(/\s*\([^)]*\d[^)]*\)\s*$/, '').replace(/\s+/g, ' ').trim();

  const niveau = n => /^H[1-6]$/.test(n.tagName) ? Number(n.tagName[1]) : 9;

  // Le corps d'un titre : ses freres suivants, jusqu'a un titre de meme rang ou une boite qui en contient un.
  function corps(titre) {
    const elements = [];
    const rang = niveau(titre);
    for (let n = titre.nextElementSibling; n; n = n.nextElementSibling) {
      if (niveau(n) <= rang || [...n.querySelectorAll('h2, h3')].some(h => niveau(h) <= rang)) break;
      elements.push(n);
    }
    return elements;
  }

  function cle(noeud, nom) {
    const parents = [];
    for (let p = noeud.parentElement; p && p.id !== 'content'; p = p.parentElement) {
      const titre = p.querySelector(':scope > h2, :scope > [data-pli-titre]');
      if (titre && !titre.contains(noeud) && titre !== noeud) parents.unshift(nomStable(titre.textContent));
    }
    if (noeud.tagName === 'H3') {
      let n = noeud.previousElementSibling;
      while (n && n.tagName !== 'H2') n = n.previousElementSibling;
      if (n) parents.push(nomStable(n.textContent));
    }
    return [typeof ecranCourant === 'function' ? ecranCourant().id : '', ...parents, nom].join('/');
  }

  let animer = false;
  let cascade = false;
  let rang = 0;

  function creerBouton() {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'pli';
    return b;
  }

  // Un titre sans commande devient le bouton ; s'il en contient une, un chevron separe est ajoute.
  function boutonDe(titre) {
    let b = titre.querySelector(':scope > .pli');
    if (b) return b;
    b = creerBouton();
    b.dataset.pli = nomStable(titre.textContent);
    if (titre.querySelector('button, a, input, select')) {
      b.classList.add('pli-seul');
      b.setAttribute('aria-label', `Plier ou déplier : ${b.dataset.pli}`);
    } else b.append(...titre.childNodes);
    titre.prepend(b);
    return b;
  }

  function regler(bouton, cibles, replie) {
    if (bouton.getAttribute('aria-expanded') !== String(!replie)) bouton.setAttribute('aria-expanded', String(!replie));
    cibles.forEach(n => {
      const ouvre = animer && !replie && n.classList.contains('pli-cache');
      n.classList.toggle('pli-cache', replie);
      if (ouvre && typeof Fx !== 'undefined' && Fx.fold) Fx.fold(n, true, { delay: cascade && Fx.mode() === 'full' ? Math.min(rang++, 5) * 30 : 0 });
    });
  }

  function sections() {
    const zone = document.getElementById('content');
    const trouvees = [];
    zone.querySelectorAll('h2, h3').forEach(titre => {
      if (titre.closest('.card, .page-doc, .cards, .monde')) return;
      const elements = corps(titre);
      if (!elements.length) return;
      const bouton = boutonDe(titre);
      trouvees.push({ bouton, cibles: elements, cle: cle(titre, bouton.dataset.pli), defaut: titre.hasAttribute('data-pli-replie') });
    });
    zone.querySelectorAll('[data-pli-bloc]').forEach(bloc => {
      const [titre, ...elements] = bloc.children;
      if (!titre || !elements.length) return;
      titre.dataset.pliTitre = '';
      const bouton = boutonDe(titre);
      trouvees.push({ bouton, cibles: elements, cle: cle(titre, bloc.dataset.pliBloc || bouton.dataset.pli), defaut: false });
    });
    return trouvees;
  }

  function appliquer() {
    const zone = document.getElementById('content');
    const trouvees = sections();
    const arbre = [...zone.querySelectorAll('.arbre details')];
    // Defaut d'une section jamais reglee : repliee si l'ecran deborde quand tout est ouvert (decide une fois).
    const cadre = document.documentElement.classList.contains('ecran') && zone.querySelector(':scope > .paper');
    const nouvelles = trouvees.filter(s => !defauts.has(s.cle));
    if (nouvelles.length) {
      // Les sous-sections se replient d'abord ; les sections entieres seulement si cela ne suffit pas.
      nouvelles.forEach(s => defauts.set(s.cle, s.defaut));
      for (const rang of ['H3', 'TOUS']) {
        trouvees.forEach(s => regler(s.bouton, s.cibles, estReplie(s.cle, defauts.get(s.cle))));
        if (!cadre || cadre.scrollHeight <= cadre.clientHeight + 2) break;
        nouvelles.filter(s => rang === 'TOUS' || s.bouton.parentElement.tagName === rang).forEach(s => defauts.set(s.cle, true));
      }
    }
    for (const s of trouvees) {
      s.bouton.dataset.pliCle = s.cle;
      regler(s.bouton, s.cibles, estReplie(s.cle, defauts.get(s.cle)));
    }
    for (const d of arbre) {
      const resume = d.querySelector('summary');
      const k = `${ecranCourant().id}/arbre/${nomStable(resume.textContent)}`;
      d.dataset.pliCle = k;
      const voulu = lireEtat()[k];
      if (voulu !== undefined && d.open === voulu) d.open = !voulu;
    }
    const panneau = zone.querySelector(':scope > .paper');
    let barre = zone.querySelector('.pli-tout');
    if (!trouvees.length && !arbre.length) { barre?.remove(); return; }
    if (barre || !panneau) return;
    barre = document.createElement('p');
    barre.className = 'pli-tout';
    barre.innerHTML = '<button type="button" class="link" data-pli-tout="1">Tout replier</button><button type="button" class="link" data-pli-tout="">Tout déplier</button>';
    const titre = panneau.querySelector(':scope > h1');
    if (titre) titre.after(barre);
    else panneau.prepend(barre);
  }

  function tout(replie) {
    sections().forEach(s => noter(s.cle, replie));
    document.querySelectorAll('#content .arbre details').forEach(d => { noter(d.dataset.pliCle, replie); d.open = !replie; });
    animer = cascade = !replie;
    rang = 0;
    appliquer();
    animer = cascade = false;
  }

  // Reponse longue du chat : deux lignes, puis « Lire la suite ».
  function long(element, texte, identifiant) {
    if (texte.length <= LONG) return;
    const k = `chat/${identifiant}`;
    const b = creerBouton();
    b.classList.add('pli-suite');
    const rendre = () => {
      const replie = estReplie(k, true);
      element.classList.toggle('pli-court', replie);
      b.setAttribute('aria-expanded', String(!replie));
      b.textContent = replie ? 'Lire la suite' : 'Replier';
    };
    b.addEventListener('click', () => { noter(k, !estReplie(k, true)); rendre(); });
    rendre();
    element.after(b);
  }

  if (typeof document !== 'undefined') {
    const zone = document.getElementById('content');
    zone.addEventListener('click', e => {
      const global = e.target.closest('[data-pli-tout]');
      if (global) { tout(Boolean(global.dataset.pliTout)); return; }
      let bouton = e.target.closest('.pli');
      if (!bouton && !e.target.closest('button, a, input, select, summary')) {
        bouton = e.target.closest('h2, h3, [data-pli-titre]')?.querySelector(':scope > .pli');
      }
      if (!bouton?.dataset.pliCle) return;
      noter(bouton.dataset.pliCle, bouton.getAttribute('aria-expanded') === 'true');
      animer = true;
      appliquer();
      animer = false;
    });
    zone.addEventListener('toggle', e => {
      if (e.target.dataset?.pliCle) noter(e.target.dataset.pliCle, !e.target.open);
    }, true);
    let prevu = false;
    new MutationObserver(() => {
      if (prevu) return;
      prevu = true;
      queueMicrotask(() => { prevu = false; appliquer(); });
    }).observe(zone, { childList: true, subtree: true });
  }

  return { lireEtat, noter, estReplie, nomStable, long, appliquer, LONG };
})();

if (typeof module !== 'undefined') module.exports = plier;
