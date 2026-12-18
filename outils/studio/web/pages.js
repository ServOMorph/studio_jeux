// Aucun defilement a l'ecran : un cadre qui deborde montre son contenu page par page, avec des boutons.
const pages = (() => {
  const CADRES = '#content > .cards, #content > .paper:not(.large):not(#videos-page):not(#radio-page), '
    + '#content > .paper.orc, #content .arbre, #content .page-doc, #content .videos-liste, #content .radio-liste, #content .monde-cote section:not(.replie) > .monde-contenu, #messages';
  const ENTIERS = '.card, .asset, .orc-ligne, .orc-vit-ligne, .orc-vit-agent, .orc-vit-groupe-tete, .orc-quotas-service, .orc-permanent-item, .videos-ligne, .radio-ligne, .resultat, tr, button, img, video, audio, iframe, canvas, textarea, select, .reglage, .onglets, .vignettes';
  const LIGNES = 8;
  const courante = new Map();
  let observateurs = [];
  let prevu = false;

  // Repartit des blocs [{haut, bas, titre}] tries de haut en bas : chaque page tient dans la hauteur.
  function repartir(blocs, hauteur) {
    const numeros = [];
    let page = 0;
    let debut = blocs.length ? blocs[0].haut : 0;
    blocs.forEach((b, i) => {
      if (b.bas - debut > hauteur && i > 0 && numeros[i - 1] === page) {
        page += 1;
        debut = b.haut;
        // Un titre ne reste pas seul en bas de page.
        if (blocs[i - 1].titre && i > 1 && numeros[i - 2] === page - 1) {
          numeros[i - 1] = page;
          debut = blocs[i - 1].haut;
        }
      }
      numeros[i] = page;
    });
    return numeros;
  }

  const texteDirect = n => [...n.childNodes].some(x => x.nodeType === 3 && x.textContent.trim());

  function atomes(noeud, maximum, liste) {
    for (const enfant of noeud.children) {
      if (enfant.classList.contains('pager')) continue;
      const hauteur = enfant.getBoundingClientRect().height;
      if (!hauteur) continue;
      const entier = enfant.matches(ENTIERS) || !enfant.children.length || ((hauteur <= maximum * 0.34 || texteDirect(enfant)) && hauteur <= maximum);
      if (entier) liste.push(enfant);
      else atomes(enfant, maximum, liste);
    }
    return liste;
  }

  // Un long texte brut est coupe en morceaux pour pouvoir changer de page.
  function couper(cadre) {
    cadre.querySelectorAll('pre:not([data-coupe])').forEach(pre => {
      const lignes = pre.textContent.split('\n');
      pre.dataset.coupe = '1';
      if (lignes.length <= LIGNES) return;
      const morceaux = [];
      for (let i = 0; i < lignes.length; i += LIGNES) {
        const morceau = pre.cloneNode(false);
        morceau.textContent = lignes.slice(i, i + LIGNES).join('\n');
        morceaux.push(morceau);
      }
      pre.replaceWith(...morceaux);
    });
  }

  function cle(cadre, rang) {
    if (cadre.id === 'messages') return `chat|${ecranCourant().id}|${cadre.children.length}`;
    const detail = typeof orchestrateur !== 'undefined' && orchestrateur.ouvert ? `${orchestrateur.ouvert.type}${orchestrateur.ouvert.cle || ''}` : '';
    const doc = cadre.matches('.page-doc') ? cadre.querySelector('p')?.textContent || '' : '';
    return [ecranCourant().id, vue.onglet || '', detail, cadre.className, rang, doc].join('|');
  }

  function effacer(racine = document) {
    racine.querySelectorAll('.pager').forEach(n => n.remove());
    racine.querySelectorAll('.page-cache').forEach(n => n.classList.remove('page-cache'));
  }

  const deborde = cadre => cadre.scrollHeight > cadre.clientHeight + 2;

  function barre(page, total, court) {
    const [avant, apres] = court ? ['&#9664;', '&#9654;'] : ['&#9664; Précédent', 'Suivant &#9654;'];
    const n = document.createElement('div');
    n.className = 'pager';
    n.innerHTML = `<button type="button" data-tourner="-1" aria-label="Page précédente" ${page > 0 ? '' : 'disabled'}>${avant}</button><span>Page ${page + 1} / ${total}</span>`
      + `<button type="button" data-tourner="1" aria-label="Page suivante" ${page < total - 1 ? '' : 'disabled'}>${apres}</button>`;
    return n;
  }

  function paginer(cadre, rang) {
    effacer(cadre);
    if (!cadre.clientHeight || !deborde(cadre)) return;
    couper(cadre);
    const style = getComputedStyle(cadre);
    const echelle = cadre.getBoundingClientRect().height / cadre.offsetHeight || 1;
    const utile = cadre.clientHeight - parseFloat(style.paddingTop) - parseFloat(style.paddingBottom);
    const k = cle(cadre, rang);
    for (let marge = 46; marge < utile * 0.7; marge += 24) {
      effacer(cadre);
      const hauteur = (utile - marge) * echelle;
      const blocs = atomes(cadre, hauteur, []).map(n => {
        const r = n.getBoundingClientRect();
        return { n, haut: r.top, bas: r.bottom, titre: /^H[1-4]$|^SUMMARY$/.test(n.tagName) };
      }).sort((a, b) => a.haut - b.haut);
      if (!blocs.length) return;
      // Le chat se remplit depuis la fin : la derniere page est pleine.
      const envers = cadre.id === 'messages';
      let numeros = envers
        ? repartir(blocs.map(b => ({ haut: -b.bas, bas: -b.haut })).reverse(), hauteur).reverse()
        : repartir(blocs, hauteur);
      const total = Math.max(...numeros) + 1;
      if (envers) numeros = numeros.map(x => total - 1 - x);
      const voulue = courante.get(k) ?? (cadre.id === 'messages' ? total - 1 : 0);
      const page = Math.max(0, Math.min(total - 1, voulue));
      const gardes = new Set();
      blocs.forEach((b, i) => {
        if (numeros[i] !== page) return;
        for (let n = b.n; n && n !== cadre; n = n.parentElement) gardes.add(n);
      });
      blocs.forEach((b, i) => {
        b.n.dataset.page_ = numeros[i];
        if (numeros[i] === page) return;
        // La boite dont tout le contenu est ailleurs disparait avec lui.
        for (let n = b.n; n && n !== cadre && !gardes.has(n); n = n.parentElement) n.classList.add('page-cache');
      });
      if (total > 1) cadre.append(barre(page, total, envers));
      cadre.dataset.pagination = k;
      if (!deborde(cadre)) return;
    }
  }

  function toutPaginer() {
    observateurs.forEach(o => o.disconnect());
    effacer();
    if (document.documentElement.classList.contains('ecran')) {
      // Les decalages de la mise en page ne comptent pas dans le debordement.
      document.documentElement.classList.add('mep-mesure');
      document.querySelectorAll(CADRES).forEach(paginer);
      document.documentElement.classList.remove('mep-mesure');
    }
    observer();
  }

  function demander() {
    if (prevu) return;
    prevu = true;
    requestAnimationFrame(() => { prevu = false; toutPaginer(); });
  }

  function tourner(cadre, pas) {
    const page = Number(cadre.querySelector(':scope > .pager span')?.textContent.match(/\d+/)?.[0] || 1) - 1;
    courante.set(cadre.dataset.pagination, page + pas);
    toutPaginer();
  }

  // Amene la page qui contient un element (ancre d'un document, planche ouverte).
  function montrer(element) {
    for (let n = element; n; n = n.parentElement) {
      if (n.dataset.page_ === undefined) continue;
      const cadre = n.closest('[data-pagination]');
      if (cadre) { courante.set(cadre.dataset.pagination, Number(n.dataset.page_)); toutPaginer(); }
      return;
    }
  }

  function observer() {
    observateurs.forEach(o => {
      o.observe(o.zone, { childList: true, subtree: true });
    });
  }

  if (typeof document !== 'undefined') {
    observateurs = ['content', 'messages'].map(id => {
      const o = new MutationObserver(demander);
      o.zone = document.getElementById(id);
      return o;
    });
    observer();
    document.addEventListener('click', e => {
      const bouton = e.target.closest('[data-tourner]');
      if (bouton) { tourner(bouton.closest('.pager').parentElement, Number(bouton.dataset.tourner)); return; }
      if (e.target.closest('.pli, [data-pli-tout], summary, #chat-replier, [data-page]')) demander();
    });
    for (const type of ['load', 'loadedmetadata', 'toggle']) document.addEventListener(type, demander, true);
    addEventListener('resize', demander);
    addEventListener('ecran', demander);
  }

  return { repartir, paginer: demander, montrer, tourner };
})();

if (typeof module !== 'undefined') module.exports = pages;
