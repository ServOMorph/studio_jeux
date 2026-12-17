(() => {
  const formulaire = document.getElementById('chat-form');
  const champ = document.getElementById('chat-input');
  const envoyer = document.getElementById('chat-envoyer');
  const micro = document.createElement('button');
  const lire = document.createElement('input');
  const etiquette = document.createElement('label');
  const info = document.createElement('p');
  let enregistreur = null;
  let dernierLu = null;

  micro.type = 'button';
  micro.id = 'chat-micro';
  micro.className = 'action';
  micro.textContent = 'Micro';
  lire.type = 'checkbox';
  lire.id = 'chat-lire';
  lire.style.width = 'auto';
  etiquette.append(lire, ' Lire les réponses');
  info.id = 'voix-info';
  info.className = 'muted';
  info.setAttribute('role', 'status');
  etiquette.style.display = 'block';
  info.style.margin = '4px 0';
  document.getElementById('messages').style.height = '36vh';
  formulaire.append(micro, etiquette, info);

  async function enWav(blob) {
    const contexte = new AudioContext();
    const source = await contexte.decodeAudioData(await blob.arrayBuffer());
    await contexte.close();
    const rendu = new OfflineAudioContext(1, Math.ceil(source.duration * 16000), 16000);
    const lecteur = rendu.createBufferSource();
    lecteur.buffer = source;
    lecteur.connect(rendu.destination);
    lecteur.start();
    const donnees = (await rendu.startRendering()).getChannelData(0);
    const vue = new DataView(new ArrayBuffer(44 + donnees.length * 2));
    const ecrire = (position, texte) => [...texte].forEach((c, i) => vue.setUint8(position + i, c.charCodeAt(0)));
    ecrire(0, 'RIFF');
    vue.setUint32(4, 36 + donnees.length * 2, true);
    ecrire(8, 'WAVEfmt ');
    [[16, 16, 4], [20, 1, 2], [22, 1, 2], [24, 16000, 4], [28, 32000, 4], [32, 2, 2], [34, 16, 2]]
      .forEach(([position, valeur, taille]) => taille === 4 ? vue.setUint32(position, valeur, true) : vue.setUint16(position, valeur, true));
    ecrire(36, 'data');
    vue.setUint32(40, donnees.length * 2, true);
    donnees.forEach((x, i) => vue.setInt16(44 + i * 2, Math.max(-1, Math.min(1, x)) * 32767, true));
    return new Blob([vue.buffer], { type: 'audio/wav' });
  }

  async function transcrire(blob) {
    micro.disabled = true;
    info.textContent = 'Transcription en cours...';
    try {
      const { texte } = await lireJson('/api/voix/transcrire', { method: 'POST', headers: { 'Content-Type': 'audio/wav' }, body: await enWav(blob) });
      champ.value = `${champ.value} ${texte}`.trim();
      info.textContent = '';
      if (!envoyer.disabled && champ.value) formulaire.requestSubmit();
    } catch (erreur) {
      info.textContent = `Voix indisponible : ${erreur.message}`;
    }
    micro.disabled = false;
  }

  micro.addEventListener('click', async () => {
    if (enregistreur) {
      enregistreur.stop();
      return;
    }
    micro.disabled = true;
    try {
      const etat = await lireJson('/api/voix/etat');
      if (etat.bloquant) {
        info.textContent = `Voix indisponible : ${etat.raison}`;
        return;
      }
      const flux = await navigator.mediaDevices.getUserMedia({ audio: true });
      const morceaux = [];
      enregistreur = new MediaRecorder(flux);
      enregistreur.ondataavailable = e => morceaux.push(e.data);
      enregistreur.onstop = () => {
        flux.getTracks().forEach(piste => piste.stop());
        enregistreur = null;
        micro.textContent = 'Micro';
        transcrire(new Blob(morceaux));
      };
      enregistreur.start();
      micro.textContent = 'Arrêter';
      info.textContent = 'Enregistrement en cours.';
    } catch (erreur) {
      info.textContent = `Micro indisponible : ${erreur.message}`;
    } finally {
      micro.disabled = false;
    }
  });

  async function dire(texte) {
    try {
      const reponse = await fetch('/api/voix/lire', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ texte }) });
      if (!reponse.ok) throw new Error((await reponse.json().catch(() => ({}))).erreur || `Erreur ${reponse.status}`);
      await new Audio(URL.createObjectURL(await reponse.blob())).play();
      info.textContent = '';
    } catch (erreur) {
      info.textContent = `Lecture impossible : ${erreur.message}`;
    }
  }

  window.addEventListener('chat:messages', e => {
    const fini = e.detail.filter(m => m.role === 'assistant' && m.etat === 'terminee').at(-1);
    const identifiant = fini ? fini.id : '';
    if (dernierLu !== null && identifiant && identifiant !== dernierLu && lire.checked) dire(fini.texte);
    dernierLu = identifiant;
  });
})();
