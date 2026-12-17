// Agent R&D : file persistante et chat direct avec la zone RECHERCHE.
const rd = { file: null, messages: null, ecoute: false, erreur: '', statut: '', chargement: false, envoi: false };

const RD_ETATS = {
  a_faire: 'à faire', en_cours: 'en cours', en_attente: 'en attente', termine: 'terminé', terminee: 'terminée',
  fait: 'fait', faite: 'faite', fini: 'fini', finie: 'finie', livre: 'livré', livree: 'livrée',
  resolu: 'résolu', resolue: 'résolue', ok: 'ok', done: 'terminé'
};

function pageRd() {
  return `<article class="paper rd" id="rd-page" data-ui="panneau"><h1>Agent R&amp;D</h1>`
    + '<p class="rd-outils"><button type="button" class="link" data-rd-actualiser>Actualiser</button></p>'
    + '<section><h2>File R&amp;D</h2><div id="rd-file" class="rd-file" data-ui="rd-file">Lecture en cours.</div></section>'
    + '<section><h2>Chat direct</h2><p id="rd-etat" class="muted">Lecture en cours.</p>'
    + '<div id="rd-messages" class="rd-messages" data-ui="rd-messages" aria-live="polite">Lecture en cours.</div>'
    + '<form id="rd-form"><label for="rd-input">Votre message à l\'agent R&amp;D</label>'
    + '<textarea id="rd-input" maxlength="8000"></textarea>'
    + '<p class="rd-outils"><button type="submit" id="rd-envoyer" class="action">Envoyer</button></p></form>'
    + '<p id="rd-info" class="muted" role="status"></p></section></article>';
}

function dessinerFileRd() {
  const zone = document.getElementById('rd-file');
  if (!zone) return;
  if (rd.file === null) {
    zone.textContent = rd.erreur ? 'File R&D indisponible.' : 'Lecture en cours.';
    return;
  }
  if (!rd.file.length) {
    zone.innerHTML = '<p class="muted">File vide.</p>';
    return;
  }
  zone.innerHTML = '<ol class="rd-liste">' + rd.file.map(e => {
    const urgent = e.priorite === 'urgent';
    const etat = RD_ETATS[e.etat] || String(e.etat || 'à faire').replace(/_/g, ' ');
    const echeance = e.echeance ? `Échéance : ${echapper(e.echeance)}` : 'Sans échéance';
    const dependances = Array.isArray(e.dependances) && e.dependances.length
      ? ` · Dépend de : ${echapper(e.dependances.join(', '))}` : '';
    return `<li class="rd-entree"><p><span class="pastille ${urgent ? 'p1' : 'p2'}">${urgent ? 'urgent' : 'normale'}</span> `
      + `<strong>${echapper(etat)}</strong> <span class="muted">${echapper(e.date || '')}</span></p>`
      + `<p class="rd-texte">${echapper(e.texte || '')}</p>`
      + `<p class="muted">${echeance}${dependances}</p></li>`;
  }).join('') + '</ol>';
}

function dessinerMessagesRd() {
  const zone = document.getElementById('rd-messages');
  if (!zone) return;
  if (rd.messages === null) {
    zone.textContent = rd.erreur ? 'Chat indisponible.' : 'Lecture en cours.';
    return;
  }
  if (!rd.messages.length) {
    zone.innerHTML = '<p class="muted">Aucun message.</p>';
    return;
  }
  zone.innerHTML = rd.messages.map(m => {
    const auteur = m.role === 'user' ? 'Vous' : 'Agent R&D';
    let html = `<div class="message"><strong>${auteur} :</strong>`;
    if (m.relais) html += `<p class="relais">${echapper(m.relais)}</p>`;
    const corps = m.texte || (m.etat === 'en_cours' && !m.relais ? 'En attente de l\'agent R&D...' : '');
    if (corps) html += markdown(corps);
    if (m.role === 'user' && m.captures && m.captures.length) {
      html += '<div class="vignettes">' + m.captures.map(n => `<a href="/api/captures/${encodeURIComponent(n)}" target="_blank"><img src="/api/captures/${encodeURIComponent(n)}" alt="Capture jointe"></a>`).join('') + '</div>';
    }
    if (m.role === 'assistant' && m.etat === 'terminee') {
      html += '</div>';
      return html;
    }
    return html + '</div>';
  }).join('');
}

function dessinerInfosRd() {
  const etat = document.getElementById('rd-etat');
  const info = document.getElementById('rd-info');
  const bouton = document.getElementById('rd-envoyer');
  if (etat) {
    etat.textContent = rd.ecoute ? 'L\'agent R&D écoute.' : 'L\'agent R&D n\'écoute pas : les messages sont gardés.';
  }
  if (info) info.textContent = rd.erreur || rd.statut || '';
  if (bouton) bouton.disabled = rd.envoi;
}

function dessinerRd() {
  dessinerInfosRd();
  dessinerFileRd();
  dessinerMessagesRd();
}

async function chargerRd() {
  if (rd.chargement) return;
  rd.chargement = true;
  try {
    const [file, messages, etat] = await Promise.all([
      lireJson('/api/rd'),
      lireJson('/api/chat?agent=recherche'),
      lireJson('/api/chat/etat?agent=recherche')
    ]);
    rd.file = file;
    rd.messages = messages;
    rd.ecoute = Boolean(etat.session);
    rd.erreur = '';
  } catch (erreur) {
    rd.erreur = 'Le serveur du studio ne répond pas.';
  }
  rd.chargement = false;
  dessinerRd();
}

async function envoyerRd() {
  if (rd.envoi) return;
  const champ = document.getElementById('rd-input');
  const message = champ ? champ.value.trim() : '';
  if (!message) return;
  rd.envoi = true;
  rd.erreur = '';
  rd.statut = '';
  dessinerInfosRd();
  try {
    const reponse = await lireJson('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, agent: 'recherche' })
    });
    rd.statut = reponse.statut || 'Message transmis à l\'agent R&D.';
    if (champ && champ.value.trim() === message) champ.value = '';
  } catch (erreur) {
    rd.erreur = erreur.message;
  }
  rd.envoi = false;
  dessinerInfosRd();
  await chargerRd();
}

contenu.addEventListener('click', e => {
  if (e.target.closest('[data-rd-actualiser]')) chargerRd();
});

contenu.addEventListener('submit', e => {
  if (e.target.id !== 'rd-form') return;
  e.preventDefault();
  envoyerRd();
});

setInterval(() => {
  if (typeof vue !== 'undefined' && vue.page === 'rd' && !document.hidden) chargerRd();
}, 2000);
