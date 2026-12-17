// Videos promo. La page n'est construite qu'une fois : un nouveau rendu ne doit pas relancer la lecture.
const videos = { liste: null, choisie: '', erreur: '' };

function dureeLisible(secondes) {
  if (!secondes) return 'durée inconnue';
  const total = Math.round(secondes);
  return `${Math.floor(total / 60)} min ${String(total % 60).padStart(2, '0')} s`;
}

const adresseVideo = v => `/api/videos/${encodeURIComponent(v.nom)}`;

function pageVideos() {
  return '<article class="paper large" id="videos-page" data-ui="panneau" data-repere="videos-page"><h1>Vidéos</h1>'
    + '<p><button class="link" data-video-actualiser>Actualiser</button></p>'
    + '<div class="videos"><section data-pli-bloc="Clips" class="videos-clips" data-ui="videos-liste"><strong>Clips</strong><div id="videos-liste" class="videos-liste"></div></section>'
    + '<div class="videos-lecteur" data-ui="videos-lecteur"><video id="video" controls preload="metadata" playsinline hidden></video></div></div></article>';
}

function dessinerVideos() {
  const liste = document.getElementById('videos-liste');
  const lecteurVideo = document.getElementById('video');
  if (!liste) return;
  if (videos.liste === null) { liste.textContent = 'Lecture en cours.'; return; }
  const choisie = videos.liste.find(v => v.nom === videos.choisie) || videos.liste[0];
  videos.choisie = choisie?.nom || '';
  liste.innerHTML = videos.liste.length
    ? videos.liste.map(v => `<button class="videos-ligne" data-video="${echapper(v.nom)}" aria-pressed="${v.nom === videos.choisie}">`
      + `<strong>${echapper(v.nom)}</strong><span>${echapper(v.date.replace('T', ' '))} · ${dureeLisible(v.duree)}</span></button>`).join('')
    : videos.erreur ? `<p class="notice" role="alert">Liste des vidéos illisible : ${echapper(videos.erreur)}</p>` : '<p>Aucune vidéo</p>';
  lecteurVideo.hidden = !choisie;
  // La date fait partie de l'adresse : un clip regenere sous le meme nom est relu.
  const source = choisie ? `${adresseVideo(choisie)}?t=${encodeURIComponent(choisie.date)}-${choisie.taille}` : '';
  if (lecteurVideo.getAttribute('src') !== source) {
    if (source) lecteurVideo.src = source;
    else lecteurVideo.removeAttribute('src');
  }
}

async function chargerVideos() {
  try {
    videos.liste = await lireJson('/api/videos');
    videos.erreur = '';
  } catch (erreur) {
    videos.liste = [];
    videos.erreur = erreur.message;
  }
  dessinerVideos();
}

contenu.addEventListener('click', e => {
  if (e.target.closest('[data-video-actualiser]')) { chargerVideos(); return; }
  const ligne = e.target.closest('[data-video]');
  if (!ligne) return;
  videos.choisie = ligne.dataset.video;
  dessinerVideos();
});
