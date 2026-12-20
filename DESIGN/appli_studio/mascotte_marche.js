(() => {
  const PIEDS = 213 / 230, VITESSE = 45, PAUSE = 1.6;
  let x = null, sens = 1, attente = 0, avant = 0;

  const visible = n => n && n.getBoundingClientRect().width > 0;

  function sol() {
    const contenu = document.querySelector('.content');
    if (!contenu) return null;
    const cible = [contenu.querySelector('.cards .card'), contenu.querySelector('.paper')].find(visible);
    if (!cible) return null;
    const rangee = (cible.closest('.cards') || cible).getBoundingClientRect();
    return { haut: cible.getBoundingClientRect().top, gauche: rangee.left, droite: rangee.right };
  }

  function pas(t) {
    requestAnimationFrame(pas);
    const dt = Math.min((t - avant) / 1000, .1);
    avant = t;
    const robot = document.querySelector('.mascotte');
    const svg = robot && robot.querySelector('.m-svg');
    const s = svg && sol();
    if (!s) return;
    const taille = svg.getBoundingClientRect();
    const onglets = [...document.querySelectorAll('.sous-onglets button')].filter(visible);
    const barre = onglets.length ? onglets[onglets.length - 1].getBoundingClientRect().right : s.gauche;
    const min = Math.max(s.gauche, barre + 14);
    const max = Math.max(min, s.droite - taille.width - 240);
    if (x === null) x = min;
    const immobile = robot.classList.contains('m-off') || robot.dataset.etat !== 'eveil' || robot.dataset.react !== 'none'
      || matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (attente > 0) attente -= dt;
    else if (!immobile) {
      x += sens * VITESSE * dt;
      if (x >= max) { sens = -1; attente = PAUSE; }
      if (x <= min) { sens = 1; attente = PAUSE; }
    }
    x = Math.min(max, Math.max(min, x));
    robot.classList.toggle('m-marche', !immobile && attente <= 0);
    robot.style.left = `${x}px`;
    robot.style.top = `${Math.max(0, s.haut + 4 - taille.height * PIEDS)}px`;
  }

  requestAnimationFrame(pas);
})();
