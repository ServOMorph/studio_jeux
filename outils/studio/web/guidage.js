(function () {
  const NOMS = { ok: 'Ça marche', bloque: 'Ça bloque', passe: 'Plus tard' };
  const dialogue = document.createElement('dialog');
  dialogue.id = 'guidage';
  document.body.appendChild(dialogue);
  let etat = null;

  function reste() {
    return etat.controles.filter(c => !c.verdict).length;
  }

  function premierSansVerdict() {
    const i = etat.controles.findIndex(c => !c.verdict);
    return i < 0 ? etat.controles.length : i;
  }

  function bilan() {
    const compte = v => etat.controles.filter(c => c.verdict === v).length;
    const lignes = etat.controles.map((c, i) =>
      `<li><button class="link" data-guidage-aller="${i}">${esc(c.titre)}</button> : `
      + `<span class="guidage-verdict ${c.verdict || 'attente'}">${NOMS[c.verdict] || 'à faire'}</span>`
      + `${c.note ? `<br><span class="muted">${esc(c.note)}</span>` : ''}</li>`).join('');
    return `<h2>Bilan : ${esc(etat.nom)}</h2>`
      + `<p>${compte('ok')} validé(s), ${compte('bloque')} bloqué(s), ${compte('passe')} remis à plus tard, ${reste()} à faire.</p>`
      + `<ol class="guidage-bilan">${lignes}</ol>`
      + '<p class="muted">Les verdicts sont enregistrés. Dis à la session « guidage fait » : elle retire les contrôles validés de la liste et reprend ceux qui bloquent.</p>'
      + '<p class="guidage-boutons"><button class="action" data-guidage="fermer">Fermer</button></p>';
  }

  function rendre() {
    const n = etat.controles.length;
    if (!n) {
      dialogue.innerHTML = `<h2>${esc(etat.nom)}</h2><p>Aucun contrôle manuel en attente.</p><p class="guidage-boutons"><button class="action" data-guidage="fermer">Fermer</button></p>`;
      return;
    }
    if (etat.i >= n) {
      dialogue.innerHTML = bilan();
      return;
    }
    const c = etat.controles[etat.i];
    dialogue.innerHTML = `<p class="guidage-rang">${esc(etat.nom)} &#183; contrôle ${etat.i + 1} sur ${n}`
      + `${c.verdict ? ` &#183; <span class="guidage-verdict ${c.verdict}">${NOMS[c.verdict]}</span>` : ''}</p>`
      + `<div class="guidage-barre"><span style="width:${Math.round(100 * (n - reste()) / n)}%"></span></div>`
      + `<h2>${esc(c.titre)}</h2><div class="texte">${markdown(c.texte)}</div>`
      + `<label class="guidage-note">Remarque (obligatoire si ça bloque)<textarea rows="3" maxlength="2000">${esc(c.note || '')}</textarea></label>`
      + `<p class="guidage-erreur" role="alert">${esc(etat.erreur || '')}</p>`
      + '<p class="guidage-boutons">'
      + `<button class="action" data-guidage="precedent" ${etat.i ? '' : 'disabled'}>&#8592; Précédent</button>`
      + '<button class="action guidage-ok" data-guidage="ok">Ça marche</button>'
      + '<button class="action guidage-bloque" data-guidage="bloque">Ça bloque</button>'
      + '<button class="action" data-guidage="passe">Plus tard</button>'
      + '<button class="action" data-guidage="bilan">Bilan</button>'
      + '<button class="action" data-guidage="fermer">Fermer</button></p>';
    viser();
  }

  function viser() {
    const bouton = dialogue.querySelector('[data-guidage="ok"]') || dialogue.querySelector('[data-guidage="fermer"]');
    if (bouton && dialogue.open) bouton.focus();
  }

  async function ouvrir(id, nom) {
    const reponse = await fetch(`/api/projets/${encodeURIComponent(id)}/guidage`);
    const corps = await reponse.json().catch(() => null);
    etat = { id, nom, controles: Array.isArray(corps) ? corps : [], i: 0, erreur: '' };
    if (!reponse.ok) {
      dialogue.innerHTML = `<h2>${esc(nom)}</h2><p role="alert">${esc((corps && corps.erreur) || 'Guidage indisponible.')}</p><p class="guidage-boutons"><button class="action" data-guidage="fermer">Fermer</button></p>`;
    } else {
      etat.i = premierSansVerdict();
      rendre();
    }
    if (!dialogue.open) dialogue.showModal();
    viser();
  }

  async function noter(verdict, bouton) {
    const c = etat.controles[etat.i];
    const champ = dialogue.querySelector('textarea');
    const note = champ ? champ.value.trim() : '';
    if (verdict === 'bloque' && !note) {
      etat.erreur = 'Écris en une phrase ce qui bloque.';
      c.note = note;
      rendre();
      dialogue.querySelector('textarea').focus();
      return;
    }
    bouton.disabled = true;
    const reponse = await fetch(`/api/projets/${encodeURIComponent(etat.id)}/guidage`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ titre: c.titre, verdict, note }),
    }).catch(() => null);
    if (!reponse || !reponse.ok) {
      const corps = reponse ? await reponse.json().catch(() => null) : null;
      etat.erreur = (corps && corps.erreur) || (reponse && reponse.status === 404
        ? 'Ce contrôle a été retiré de la liste : ferme puis rouvre le guidage.' : 'Verdict non enregistré.');
      c.note = note;
      rendre();
      return;
    }
    c.verdict = verdict;
    c.note = note;
    etat.erreur = '';
    etat.i += 1;
    rendre();
  }

  dialogue.addEventListener('click', e => {
    const aller = e.target.closest('[data-guidage-aller]');
    if (aller) {
      etat.i = Number(aller.dataset.guidageAller);
      etat.erreur = '';
      rendre();
      return;
    }
    const bouton = e.target.closest('[data-guidage]');
    if (!bouton || bouton.disabled) return;
    const action = bouton.dataset.guidage;
    if (action === 'fermer') dialogue.close();
    else if (action === 'precedent') { etat.i -= 1; etat.erreur = ''; rendre(); }
    else if (action === 'bilan') { etat.i = etat.controles.length; rendre(); }
    else noter(action, bouton);
  });

  document.addEventListener('click', e => {
    const bouton = e.target.closest('[data-guider]');
    if (bouton && !bouton.disabled) ouvrir(bouton.dataset.guider, bouton.dataset.nom || '');
  });
})();
