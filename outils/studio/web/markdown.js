function echapper(valeur) {
  return String(valeur).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function enLigne(texte) {
  return String(texte).split(/(`[^`\n]+`)/).map((morceau, i) => i % 2
    ? `<code>${echapper(morceau.slice(1, -1))}</code>`
    : echapper(morceau).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')).join('');
}

function markdown(texte) {
  const sortie = [];
  let paragraphe = [];
  let liste = null;
  let code = null;

  function fermer() {
    if (paragraphe.length) sortie.push(`<p>${paragraphe.map(enLigne).join('<br>')}</p>`);
    if (liste) sortie.push(`<${liste.type}>${liste.lignes.map(x => `<li>${enLigne(x)}</li>`).join('')}</${liste.type}>`);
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
