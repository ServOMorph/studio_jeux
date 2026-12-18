// Selecteur de l'ecran d'affichage : un bouton par ecran branche, de gauche a droite.
(() => {
  const zone = document.getElementById('ecrans');
  let dernier = '';

  function dessiner(liste, erreur = '') {
    zone.innerHTML = (liste.length ? '<span>Écran</span>' : '')
      + liste.map(e => `<button type="button" data-ecran="${e.numero}" aria-pressed="${e.courant}" `
        + `title="${e.largeur} x ${e.hauteur}${e.principal ? ', principal' : ''}">${e.numero}</button>`).join('')
      + (erreur ? `<span role="alert">${echapper(erreur)}</span>` : '');
    const actif = zone.querySelector('[aria-pressed="true"]');
    if (actif && window.Fx?.pill) {
      const avant = zone.querySelector(`[data-ecran="${dernier}"]`);
      Fx.pill(zone, avant || actif);
      if (avant && avant !== actif) Fx.pill(zone, actif);
      dernier = actif.dataset.ecran;
    }
  }

  async function charger(erreur) {
    try {
      dessiner(await lireJson('/api/ecrans'), erreur);
    } catch (e) {
      dessiner([], 'Écrans illisibles');
    }
  }

  zone.addEventListener('click', async e => {
    const bouton = e.target.closest('[data-ecran]');
    if (!bouton) return;
    let erreur = '';
    try {
      await lireJson('/api/ecrans', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ecran: Number(bouton.dataset.ecran) })
      });
    } catch (e2) {
      erreur = e2.message;
    }
    charger(erreur);
  });

  // La liste suit un ecran branche ou debranche.
  addEventListener('focus', () => charger());
  addEventListener('resize', () => { const actif = zone.querySelector('[aria-pressed="true"]'); if (actif && window.Fx?.pill) Fx.pill(zone, actif); });
  charger();
})();
