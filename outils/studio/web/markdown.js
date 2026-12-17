function echapper(valeur) {
  return String(valeur).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function enLigne(texte) {
  return String(texte).split(/(`[^`\n]+`)/).map((morceau, i) => i % 2
    ? `<code>${echapper(morceau.slice(1, -1))}</code>`
    : echapper(morceau).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')).join('');
}

function marqueurs(texte) {
  let reste = String(texte);
  let debut = '';
  const caseACocher = reste.match(/^\[([ xX])\]\s*/);
  if (caseACocher) {
    const cochee = caseACocher[1] !== ' ';
    debut += `<input type="checkbox" class="case" disabled ${cochee ? 'checked' : ''} aria-label="${cochee ? 'fait' : 'à faire'}"> `;
    reste = reste.slice(caseACocher[0].length);
  }
  const etiquette = reste.match(/^\[(P\d)((?:\|[^\]|]*)*)\]\s*/);
  if (etiquette) {
    debut += `<span class="pastille ${etiquette[1].toLowerCase()}">${etiquette[1]}</span> `;
    const statuts = etiquette[2].split('|').filter(Boolean).map(x => x.startsWith('source=') ? `via ${x.slice(7)}` : x);
    if (statuts.length) debut += `<span class="statut">${echapper(statuts.join(', '))}</span> `;
    reste = reste.slice(etiquette[0].length);
  }
  return debut + enLigne(reste);
}

function markdown(texte) {
  const sortie = [];
  let paragraphe = [];
  let liste = null;
  let code = null;

  function fermer() {
    if (paragraphe.length) sortie.push(`<p>${paragraphe.map(enLigne).join('<br>')}</p>`);
    if (liste) sortie.push(`<${liste.type}>${liste.lignes.map(x => `<li>${marqueurs(x)}</li>`).join('')}</${liste.type}>`);
    paragraphe = [];
    liste = null;
  }

  for (const ligne of String(texte).split(/\r?\n/)) {
    if (/^\s*```/.test(ligne)) {
      if (code === null) { fermer(); code = []; }
      else { sortie.push(`<pre>${echapper(code.join('\n'))}</pre>`); code = null; }
      continue;
    }
    if (code !== null) { code.push(ligne); continue; }
    const puce = ligne.match(/^\s*(?:([-*])|\d+[.)])\s+(.*)$/);
    const titre = ligne.match(/^#{1,6}\s+(.*)$/);
    if (puce) {
      const type = puce[1] ? 'ul' : 'ol';
      if (paragraphe.length || (liste && liste.type !== type)) fermer();
      liste ||= { type, lignes: [] };
      liste.lignes.push(puce[2]);
    } else if (titre) {
      fermer();
      sortie.push(`<p><strong>${enLigne(titre[1])}</strong></p>`);
    } else if (!ligne.trim()) {
      fermer();
    } else if (liste && /^\s/.test(ligne)) {
      liste.lignes[liste.lignes.length - 1] += ` ${ligne.trim()}`;
    } else {
      if (liste) fermer();
      paragraphe.push(ligne);
    }
  }
  if (code !== null) sortie.push(`<pre>${echapper(code.join('\n'))}</pre>`);
  fermer();
  return sortie.join('');
}
