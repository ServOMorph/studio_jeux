(() => {
  const CLASSE_HOTE = 'repere-hote';
  const CLASSE_POINT = 'repere-point';
  const DELAI_VUE = 2000;
  const hotes = new Map();
  const debuts = new Map();
  let liste = [];
  let attente = 0;

  function normaliser(donnees) {
    const brut = Array.isArray(donnees) ? donnees : Array.isArray(donnees?.nouveautes) ? donnees.nouveautes : [];
    return brut.flatMap(entree => {
      if (!entree || typeof entree.id !== 'string' || !Array.isArray(entree.chemin)) return [];
      const chemin = entree.chemin.filter(x => typeof x === 'string' && x);
      if (!chemin.length) return [];
      return [{ id: entree.id, titre: String(entree.titre || ''), date: String(entree.date || ''), chemin }];
    });
  }

  function elementsDe(selecteur) {
    const ancien = selecteur.match(/^\.side button\[data-page="([^"]+)"\]$/);
    const traduit = ancien ? `[data-ui="sous-onglets"] button[data-page="${ancien[1]}"]` : selecteur;
    try {
      return [...document.querySelectorAll(traduit)];
    } catch (erreur) {
      return [];
    }
  }

  function pageDuChemin(nouveaute) {
    for (const selecteur of nouveaute.chemin) {
      const trouve = selecteur.match(/^\.side button\[data-page="([^"]+)"\]$/)
        || selecteur.match(/^\[data-ui="sous-onglets"\] button\[data-page="([^"]+)"\]$/);
      if (trouve) return trouve[1];
    }
    return '';
  }

  function groupes(nouveautes) {
    const comptes = {};
    for (const nouveaute of nouveautes) {
      const page = pageDuChemin(nouveaute);
      if (!page) continue;
      const bouton = document.querySelector(`[data-ui="sous-onglets"] button[data-page="${page}"]`);
      const groupe = bouton?.dataset.groupe;
      if (groupe) comptes[groupe] = (comptes[groupe] || 0) + 1;
    }
    document.querySelectorAll('.side button[data-groupe]').forEach(b => {
      const total = comptes[b.dataset.groupe] || 0;
      b.classList.toggle('nouveau', total > 0);
      b.dataset.nouveau = total || '';
    });
  }

  function poser(element) {
    if (hotes.has(element)) return;
    if (getComputedStyle(element).position === 'static') element.classList.add(CLASSE_HOTE);
    const point = document.createElement('span');
    point.className = CLASSE_POINT;
    point.setAttribute('aria-hidden', 'true');
    element.append(point);
    hotes.set(element, point);
  }

  function retirer(element, point) {
    point.remove();
    if (element.classList.contains(CLASSE_HOTE)) element.classList.remove(CLASSE_HOTE);
  }

  function rafraichir() {
    const voulus = new Set();
    for (const nouveaute of liste) {
      for (const selecteur of nouveaute.chemin) {
        for (const element of elementsDe(selecteur)) voulus.add(element);
      }
    }
    for (const [element, point] of [...hotes]) {
      if (!voulus.has(element) || !element.isConnected) {
        retirer(element, point);
        hotes.delete(element);
      }
    }
    for (const element of voulus) poser(element);
    groupes(liste);
  }

  function planifier() {
    if (attente) return;
    attente = requestAnimationFrame(() => {
      attente = 0;
      rafraichir();
    });
  }

  function affiche(element) {
    if (!element || !element.isConnected) return false;
    if (element.closest('[hidden]')) return false;
    const style = getComputedStyle(element);
    if (style.display === 'none' || style.visibility === 'hidden') return false;
    const rectangle = element.getBoundingClientRect();
    if (rectangle.width < 1 || rectangle.height < 1) return false;
    return rectangle.bottom > 0 && rectangle.right > 0 && rectangle.top < innerHeight && rectangle.left < innerWidth;
  }

  async function marquer(id) {
    if (!liste.some(nouveaute => nouveaute.id === id)) return;
    liste = liste.filter(nouveaute => nouveaute.id !== id);
    debuts.delete(id);
    rafraichir();
    try {
      await lireJson('/api/nouveautes/vu', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id })
      });
    } catch (erreur) {
      console.error(erreur);
    }
  }

  function verifier() {
    const maintenant = performance.now();
    for (const nouveaute of [...liste]) {
      const final = elementsDe(nouveaute.chemin[nouveaute.chemin.length - 1]).find(affiche);
      if (!final) {
        debuts.delete(nouveaute.id);
        continue;
      }
      const debut = debuts.get(nouveaute.id);
      if (debut === undefined) debuts.set(nouveaute.id, maintenant);
      else if (maintenant - debut >= DELAI_VUE) marquer(nouveaute.id);
    }
  }

  document.addEventListener('click', e => {
    if (!(e.target instanceof Element)) return;
    for (const nouveaute of [...liste]) {
      const selecteur = nouveaute.chemin[nouveaute.chemin.length - 1];
      let touche = null;
      try {
        touche = e.target.closest(selecteur);
      } catch (erreur) {
        touche = null;
      }
      if (touche) marquer(nouveaute.id);
    }
  });

  window.addEventListener('ecran', planifier);
  const zone = document.getElementById('content');
  if (zone) new MutationObserver(planifier).observe(zone, { childList: true, subtree: true });
  setInterval(verifier, 250);

  (async () => {
    try {
      liste = normaliser(await lireJson('/api/nouveautes'));
    } catch (erreur) {
      liste = [];
    }
    rafraichir();
  })();
})();
