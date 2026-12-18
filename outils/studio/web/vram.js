// Sequence de lancement d'un jeu (jeton, carte graphique, memoire, verifications, lancement) : overlay avec barre de progression.
(() => {
  const PERIODE = 500;
  let voile = null;
  let minuteur = null;
  let courant = null;

  const duree = s => {
    if (s < 60) return `${s} s`;
    const m = Math.floor(s / 60);
    return m < 60 ? `${m} min ${String(s % 60).padStart(2, '0')} s` : `${Math.floor(m / 60)} h ${String(m % 60).padStart(2, '0')} min`;
  };

  async function appel(url, methode) {
    const reponse = await fetch(url, { method: methode || 'GET' });
    const corps = await reponse.json().catch(() => ({}));
    if (!reponse.ok) throw new Error(corps.erreur || `Erreur ${reponse.status}`);
    return corps;
  }

  function fermer() {
    clearTimeout(minuteur);
    minuteur = null;
    courant = null;
    if (voile) voile.remove();
    voile = null;
  }

  function construire(nom) {
    voile = document.createElement('div');
    voile.className = 'vram-voile';
    voile.setAttribute('role', 'dialog');
    voile.setAttribute('aria-modal', 'true');
    voile.setAttribute('aria-label', 'Préparation du lancement');
    voile.innerHTML = '<section class="vram-carte"><p class="vram-sur">Préparation du lancement</p><h2 class="vram-titre"></h2>'
      + '<p class="vram-message" role="status"></p><div class="vram-barre"><span></span></div><ol class="vram-etapes"></ol>'
      + '<p class="vram-temps"></p><div class="vram-boutons">'
      + '<button type="button" class="action" data-vram="annuler">Annuler</button>'
      + '<button type="button" class="action" data-vram="direct">Lancer sans attendre</button></div></section>';
    voile.querySelector('.vram-titre').textContent = nom;
    document.body.appendChild(voile);
    voile.querySelector('[data-vram="annuler"]').focus();
  }

  function montrer(etat) {
    if (!voile) return;
    const barre = voile.querySelector('.vram-barre');
    const temps = voile.querySelector('.vram-temps');
    voile.querySelector('.vram-message').textContent = etat.message || '';
    const attendu = etat.attendu_s || 0;
    const fini = etat.etat === 'lance' || etat.etat === 'terminee';
    const liste = voile.querySelector('.vram-etapes');
    liste.replaceChildren(...(etat.etapes || []).map((nom, i) => {
      const ligne = document.createElement('li');
      ligne.textContent = nom;
      ligne.className = fini || i < etat.etape ? 'vram-faite' : i === etat.etape && etat.etat === 'attente' ? 'vram-courante' : '';
      return ligne;
    }));
    const pas = (etat.etapes || []).length || 1;
    const base = etat.progression || 0;
    if (etat.etat !== 'attente') {
      barre.className = 'vram-barre';
      barre.firstChild.style.width = `${base}%`;
      temps.textContent = '';
      return;
    }
    if (etat.etape > 1) {
      barre.className = 'vram-barre';
      barre.firstChild.style.width = `${Math.min(100, base + 100 / pas / 2)}%`;
      temps.textContent = `Étape ${etat.etape + 1} sur ${pas}`;
      return;
    }
    const rang = etat.rang ? `Rang ${etat.rang} dans la file · ` : '';
    if (etat.detenteur_long || etat.reste_s == null) {
      // Un travail long cede la carte sur demande : pas de duree fiable, la barre defile sans promettre.
      barre.className = 'vram-barre vram-indefinie';
      barre.firstChild.style.width = '';
      temps.textContent = `${rang}attente depuis ${duree(attendu)}` + (etat.detenteur_long ? ' · quelques minutes en général' : '');
    } else {
      barre.className = 'vram-barre';
      const total = attendu + etat.reste_s;
      barre.firstChild.style.width = `${base + (total ? Math.min(100, Math.round(100 * attendu / total)) : 100) / pas}%`;
      temps.textContent = `${rang}encore ${duree(etat.reste_s)} au plus · attente depuis ${duree(attendu)}`;
    }
  }

  async function suivre() {
    if (!courant) return;
    const { projet, suites } = courant;
    try {
      const etat = await appel(`/api/vram/${encodeURIComponent(projet)}`);
      if (!courant || courant.projet !== projet) return;
      montrer(etat);
      if (etat.etat === 'lance' || etat.etat === 'terminee') {
        const tache = etat.tache;
        setTimeout(fermer, 1200);
        courant = null;
        if (tache) suites.lance(tache);
        return;
      }
      if (etat.etat === 'refusee' || etat.etat === 'annulee' || etat.etat === 'aucune') {
        voile.querySelector('[data-vram="annuler"]').textContent = 'Fermer';
        courant.finie = true;
        return;
      }
    } catch (erreur) {
      if (voile) voile.querySelector('.vram-message').textContent = `Suivi de la réservation perdu : ${erreur.message}`;
    }
    minuteur = setTimeout(suivre, PERIODE);
  }

  window.reserverVram = async (projet, suites) => {
    if (courant) return;
    const fiche = document.querySelector(`[data-action="lancer"][data-id="${CSS.escape(projet)}"]`);
    const nom = fiche?.closest('.card, .paper')?.querySelector('h2')?.textContent || projet;
    courant = { projet, suites, finie: false };
    construire(nom);
    voile.addEventListener('click', async e => {
      const bouton = e.target.closest('[data-vram]');
      if (!bouton || !courant) return;
      const enCours = courant;
      if (!enCours.finie) await appel(`/api/vram/${encodeURIComponent(projet)}/annuler`, 'POST').catch(() => {});
      fermer();
      if (bouton.dataset.vram === 'direct') enCours.suites.direct();
    });
    voile.addEventListener('keydown', e => {
      if (e.key === 'Escape') voile.querySelector('[data-vram="annuler"]').click();
    });
    try {
      montrer(await appel(`/api/vram/${encodeURIComponent(projet)}/reserver`, 'POST'));
      suivre();
    } catch (erreur) {
      voile.querySelector('.vram-message').textContent = erreur.message;
      voile.querySelector('[data-vram="annuler"]').textContent = 'Fermer';
      courant.finie = true;
    }
  };
})();
