(() => {
  const panneau = document.getElementById('chat');
  const boite = document.getElementById('messages');
  const champ = document.getElementById('chat-input');
  const bouton = document.getElementById('chat-envoyer');
  const replier = document.getElementById('chat-replier');

  function dessiner(messages, erreur) {
    boite.textContent = '';
    for (const m of messages) {
      const bloc = document.createElement('div');
      bloc.className = 'message';
      bloc.innerHTML = `<strong>${m.role === 'user' ? 'Vous' : m.via === 'session' ? 'Claude (session)' : 'Claude'} :</strong>`
        + markdown(m.etat === 'en_cours' ? 'réponse en cours...' : m.texte);
      boite.append(bloc);
    }
    if (erreur) {
      const p = document.createElement('p');
      p.textContent = erreur;
      boite.append(p);
    }
    boite.scrollTop = boite.scrollHeight;
  }

  async function actualiser(erreur) {
    try {
      const messages = await lireJson('/api/chat');
      const attente = messages.some(m => m.etat === 'en_cours');
      bouton.disabled = attente;
      dessiner(messages, erreur);
      window.dispatchEvent(new CustomEvent('chat:messages', { detail: messages }));
      if (attente) setTimeout(actualiser, 1500);
    } catch (e) {
      bouton.disabled = false;
      dessiner([], 'Le chat ne répond pas.');
    }
  }

  document.getElementById('chat-form').addEventListener('submit', async e => {
    e.preventDefault();
    const message = champ.value.trim();
    if (!message || bouton.disabled) return;
    bouton.disabled = true;
    try {
      await lireJson('/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ message }) });
      champ.value = '';
      actualiser();
    } catch (erreur) {
      actualiser(erreur.message);
    }
  });

  champ.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      champ.form.requestSubmit();
    }
  });

  document.getElementById('chat-nouvelle').addEventListener('click', async () => {
    try {
      await lireJson('/api/chat/nouvelle', { method: 'POST' });
      actualiser();
    } catch (erreur) {
      actualiser(erreur.message);
    }
  });

  replier.addEventListener('click', () => {
    const replie = panneau.classList.toggle('replie');
    replier.setAttribute('aria-expanded', String(!replie));
  });

  actualiser();
})();
