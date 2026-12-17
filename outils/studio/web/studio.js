let studio = null;

function pageStudio() {
  if (!studio) return '<article class="paper" data-ui="panneau"><h1>Studio</h1><p>Lecture en cours.</p></article>';
  const liste = elements => `<ol>${elements.map(x => `<li>${echapper(x)}</li>`).join('')}</ol>`;
  const metiers = studio.metiers.map(m => `<li>${echapper(m.nom)} : ${m.agent ? echapper(m.agent) : '<em>à créer</em>'}</li>`).join('');
  const jeux = studio.jeux.map(j => `<section class="box"><h3>${echapper(j.nom)}</h3><ol>${j.modes.map(m => `<li>${echapper(m.nom)} : ${echapper(m.valeur)}</li>`).join('')}</ol></section>`).join('');
  return `<article class="paper" data-ui="panneau"><h1>Studio</h1><p class="notice">${echapper(studio.statut)}</p>`
    + `<div class="columns"><section class="box"><h2>Phases d'un jeu</h2>${liste(studio.phases)}</section>`
    + `<section class="box"><h2>Métiers et agents</h2><ul>${metiers}</ul></section></div>`
    + `<h2>Modes de chaque jeu</h2><div class="columns">${jeux}</div></article>`;
}

async function chargerStudio() {
  try {
    studio = await lireJson('/api/studio');
    afficher();
  } catch (erreur) {
    contenu.innerHTML = '<p class="paper">La page Studio ne répond pas.</p>';
  }
}
