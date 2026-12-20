(() => {
  const titre = document.getElementById('titre-page');
  if (!titre) return;
  const mesure = document.createElement('canvas').getContext('2d');

  function ajuster() {
    titre.style.fontSize = '';
    const style = getComputedStyle(titre);
    const base = parseFloat(style.fontSize);
    mesure.font = `bold ${base}px Georgia, serif`;
    const place = titre.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight);
    const largeur = mesure.measureText(titre.textContent).width;
    if (largeur > place) titre.style.fontSize = `${Math.floor(base * place / largeur)}px`;
  }

  new MutationObserver(ajuster).observe(titre, { childList: true, characterData: true, subtree: true });
  addEventListener('resize', ajuster);
  ajuster();
})();
