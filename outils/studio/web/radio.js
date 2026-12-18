// Webradio du studio : les musiques des jeux s'enchainent ; chaque piste se valide ou se supprime, avec nouvelle generation.
const radio = { donnees: null, erreur: '', choisie: '', jeu: '', message: '', envoi: false, minuteur: null };
const ETATS_RADIO = { a_ecouter: 'à écouter', validee: 'validée', en_attente: 'en file', en_generation: 'en génération', echec: 'échec' };

function pistesRadio() {
  const pistes = radio.donnees?.pistes || [];
  return radio.jeu ? pistes.filter(p => p.jeu === radio.jeu) : pistes;
}

const lisiblesRadio = () => pistesRadio().filter(p => p.lisible);
const nomJeuRadio = id => (radio.donnees?.jeux.find(j => j.id === id) || { nom: id }).nom;

function pageRadio() {
  return '<article class="paper large" id="radio-page" data-ui="panneau" data-repere="radio-page"><h1>Radio</h1>'
    + '<div class="reglage"><label>Jeu <select id="radio-jeu"></select></label><span id="radio-etat" role="status"></span>'
    + '<button class="link" data-radio="actualiser">Actualiser</button></div>'
    + '<div class="radio"><section data-pli-bloc="Pistes" class="radio-pistes" data-ui="radio-liste"><strong>Pistes</strong><div id="radio-liste" class="radio-liste"></div></section>'
    + '<div class="radio-poste" data-ui="radio-poste"><p class="radio-titre" id="radio-titre"></p><p class="muted" id="radio-infos"></p>'
    + '<audio id="radio-audio" controls preload="metadata"></audio>'
    + '<div class="reglage"><button class="action" data-radio="precedente">Précédente</button><button class="action" data-radio="suivante">Suivante</button>'
    + '<button class="action" data-radio="valider">Valider</button><button class="action" data-radio="supprimer">Supprimer et régénérer</button>'
    + '<button class="link" data-radio="retirer">Supprimer sans régénérer</button></div>'
    + '<label class="radio-prompt">Description de la musique à générer<textarea id="radio-prompt" rows="3" maxlength="1000"></textarea></label>'
    + '<div class="reglage"><label>Durée (s) <input id="radio-duree" type="number" min="10" max="600" value="60"></label>'
    + '<button class="action" data-radio="generer">Générer une nouvelle musique</button></div>'
    + '<p class="notice" id="radio-message" role="status" hidden></p></div></div></article>';
}

function dessinerRadio() {
  const liste = document.getElementById('radio-liste');
  if (!liste) return;
  const d = radio.donnees;
  const choix = document.getElementById('radio-jeu');
  if (d && choix.options.length !== d.jeux.length + 1) {
    choix.innerHTML = '<option value="">Tous les jeux</option>' + d.jeux.map(j => `<option value="${echapper(j.id)}">${echapper(j.nom)}</option>`).join('');
    choix.value = radio.jeu;
  }
  const pistes = pistesRadio();
  if (!pistes.some(p => p.id === radio.choisie)) radio.choisie = (lisiblesRadio()[0] || pistes[0] || {}).id || '';
  const choisie = pistes.find(p => p.id === radio.choisie);
  liste.innerHTML = !d ? '<p>Lecture en cours.</p>'
    : radio.erreur ? `<p class="notice" role="alert">Radio illisible : ${echapper(radio.erreur)}</p>`
      : pistes.length ? pistes.map(p => `<button class="radio-ligne radio-${p.etat}" data-radio-piste="${p.id}" aria-pressed="${p.id === radio.choisie}">`
        + `<strong>${echapper(p.titre)}</strong><span>${echapper(nomJeuRadio(p.jeu))} · ${ETATS_RADIO[p.etat] || p.etat}${p.origine === 'studio' ? ' · générée' : ''}</span></button>`).join('')
        : '<p>Aucune musique pour ce jeu.</p>';
  document.getElementById('radio-etat').textContent = d && d.en_attente ? `${d.en_attente} génération(s) en cours ou en file` : '';
  document.getElementById('radio-titre').textContent = choisie ? choisie.titre : 'Aucune piste';
  document.getElementById('radio-infos').textContent = choisie
    ? `${nomJeuRadio(choisie.jeu)} · ${ETATS_RADIO[choisie.etat] || choisie.etat} · ${choisie.date.replace('T', ' ')}`
      + (choisie.origine === 'jeu' ? ' · fichier du jeu (jamais effacé du jeu, seulement retiré de la radio)' : '')
      + (choisie.message ? ` · ${choisie.message}` : '')
    : '';
  const audio = document.getElementById('radio-audio');
  const source = choisie && choisie.lisible ? `/api/radio/piste/${choisie.id}` : '';
  if (audio.getAttribute('src') !== source) {
    const jouait = !audio.paused && !audio.ended;
    if (source) { audio.src = source; if (jouait || radio.enchainer) audio.play().catch(() => {}); } else { audio.removeAttribute('src'); audio.load(); }
    radio.enchainer = false;
    const champ = document.getElementById('radio-prompt');
    if (document.activeElement !== champ) champ.value = choisie ? (choisie.prompt || `${choisie.titre.replace(/[_-]+/g, ' ')}, musique instrumentale pour le jeu ${nomJeuRadio(choisie.jeu)}`) : '';
  }
  const message = document.getElementById('radio-message');
  message.hidden = !radio.message;
  message.textContent = radio.message;
  document.querySelectorAll('#radio-page [data-radio]').forEach(b => {
    const besoin = ['valider', 'supprimer', 'retirer'].includes(b.dataset.radio);
    b.disabled = radio.envoi || (besoin && (!choisie || choisie.etat === 'en_generation')) || (b.dataset.radio === 'valider' && choisie && !choisie.lisible);
  });
}

async function chargerRadio() {
  clearTimeout(radio.minuteur);
  try {
    radio.donnees = await lireJson('/api/radio');
    radio.erreur = '';
  } catch (erreur) {
    radio.donnees = radio.donnees || { pistes: [], jeux: [], en_attente: 0 };
    radio.erreur = erreur.message;
  }
  dessinerRadio();
  if (radio.donnees.en_attente && vue.page === 'radio') radio.minuteur = setTimeout(chargerRadio, 5000);
}

function avancerRadio(pas) {
  const lisibles = lisiblesRadio();
  if (!lisibles.length) return;
  const rang = lisibles.findIndex(p => p.id === radio.choisie);
  radio.choisie = lisibles[(rang + pas + lisibles.length) % lisibles.length].id;
  radio.enchainer = true;
  dessinerRadio();
}

async function agirRadio(action) {
  const id = radio.choisie;
  const prompt = document.getElementById('radio-prompt').value.trim();
  const duree = Math.round(Number(document.getElementById('radio-duree').value)) || 60;
  let adresse = '';
  let corps = {};
  if (action === 'valider') adresse = `/api/radio/${id}/valider`;
  else if (action === 'retirer') adresse = `/api/radio/${id}/supprimer`;
  else if (action === 'supprimer') {
    if (!prompt) { radio.message = 'Écris la description de la musique à générer.'; dessinerRadio(); return; }
    adresse = `/api/radio/${id}/supprimer`;
    corps = { prompt, duree };
  } else if (action === 'generer') {
    const jeu = radio.jeu || pistesRadio().find(p => p.id === id)?.jeu || '';
    if (!jeu || !prompt) { radio.message = 'Choisis un jeu et écris la description de la musique.'; dessinerRadio(); return; }
    adresse = '/api/radio/generer';
    corps = { jeu, prompt, duree };
  }
  radio.envoi = true;
  radio.message = '';
  dessinerRadio();
  try {
    await lireJson(adresse, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corps) });
    radio.message = action === 'valider' ? 'Piste validée.' : action === 'retirer' ? 'Piste retirée de la radio.'
      : action === 'supprimer' ? 'Piste retirée, nouvelle génération en file.' : 'Génération en file.';
    if (action !== 'valider' && action !== 'generer') avancerRadio(1);
  } catch (erreur) {
    radio.message = erreur.message;
  }
  radio.envoi = false;
  await chargerRadio();
}

contenu.addEventListener('click', e => {
  const ligne = e.target.closest('[data-radio-piste]');
  if (ligne) { radio.choisie = ligne.dataset.radioPiste; radio.enchainer = true; dessinerRadio(); return; }
  const bouton = e.target.closest('#radio-page [data-radio]');
  if (!bouton) return;
  const action = bouton.dataset.radio;
  if (action === 'actualiser') chargerRadio();
  else if (action === 'precedente') avancerRadio(-1);
  else if (action === 'suivante') avancerRadio(1);
  else agirRadio(action);
});

contenu.addEventListener('change', e => {
  if (e.target.id !== 'radio-jeu') return;
  radio.jeu = e.target.value;
  dessinerRadio();
});

// La radio enchaine : a la fin d'une piste, la suivante demarre.
contenu.addEventListener('ended', e => {
  if (e.target.id === 'radio-audio') avancerRadio(1);
}, true);
