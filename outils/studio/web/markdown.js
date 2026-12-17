function echapper(valeur) {
  return String(valeur).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function gras(texte) {
  return echapper(texte).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
}

// liens : fourni par le lecteur de documents seulement ; les autres pages gardent le texte brut des liens.
function avecLiens(texte, liens) {
  const motif = /(!?)\[([^\]\n]*)\]\(\s*<?([^)>\s]+)>?(?:\s+"[^"\n]*")?\s*\)/g;
  let sortie = '';
  let fin = 0;
  for (const m of texte.matchAll(motif)) {
    const [entier, image, libelleLien, adresse] = m;
    const cible = Object.hasOwn(liens.cibles, adresse) ? liens.cibles[adresse] : null;
    let rendu;
    if (cible && image && cible.image) rendu = `<img alt="${echapper(libelleLien)}" src="${liens.image(cible.id)}">`;
    else if (cible) rendu = `<a href="#" data-doc="${cible.id}" data-genre="${cible.image ? 'image' : 'texte'}" data-ancre="${echapper(cible.ancre)}">${gras(libelleLien || adresse)}</a>`;
    else if (adresse.startsWith('#')) rendu = gras(libelleLien);
    else rendu = `${gras(libelleLien)} <span class="muted">(${echapper(adresse)})</span>`;
    sortie += gras(texte.slice(fin, m.index)) + rendu;
    fin = m.index + entier.length;
  }
  return sortie + gras(texte.slice(fin));
}

function enLigne(texte, liens) {
  return String(texte).split(/(`[^`\n]+`)/).map((morceau, i) => i % 2
    ? `<code>${echapper(morceau.slice(1, -1))}</code>`
    : liens ? avecLiens(morceau, liens) : gras(morceau)).join('');
}

function cellules(ligne) {
  return ligne.trim().replace(/^\||\|$/g, '').split(/(?<!\\)\|/).map(c => c.trim().replace(/\\\|/g, '|'));
}

function marqueurs(texte, liens) {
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
  return debut + enLigne(reste, liens);
}

function markdown(texte, liens) {
  const sortie = [];
  let paragraphe = [];
  let liste = null;
  let code = null;

  function fermer() {
    if (paragraphe.length) sortie.push(`<p>${paragraphe.map(x => enLigne(x, liens)).join('<br>')}</p>`);
    if (liste) sortie.push(`<${liste.type}>${liste.lignes.map(x => `<li>${marqueurs(x, liens)}</li>`).join('')}</${liste.type}>`);
    paragraphe = [];
    liste = null;
  }

  const lignes = String(texte).split(/\r?\n/);
  for (let rang = 0; rang < lignes.length; rang++) {
    const ligne = lignes[rang];
    if (/^\s*```/.test(ligne)) {
      if (code === null) { fermer(); code = []; }
      else { sortie.push(`<pre>${echapper(code.join('\n'))}</pre>`); code = null; }
      continue;
    }
    if (code !== null) { code.push(ligne); continue; }
    if (liens && ligne.includes('|') && /^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$/.test(lignes[rang + 1] || '')) {
      fermer();
      const ligneHtml = (balise, l) => `<tr>${cellules(l).map(c => `<${balise}>${enLigne(c, liens)}</${balise}>`).join('')}</tr>`;
      let corps = '';
      let suivante = rang + 2;
      while (suivante < lignes.length && lignes[suivante].includes('|')) corps += ligneHtml('td', lignes[suivante++]);
      sortie.push(`<div class="tableau"><table><thead>${ligneHtml('th', ligne)}</thead><tbody>${corps}</tbody></table></div>`);
      rang = suivante - 1;
      continue;
    }
    const puce = ligne.match(/^\s*(?:([-*])|\d+[.)])\s+(.*)$/);
    const titre = ligne.match(/^(#{1,6})\s+(.*)$/);
    if (puce) {
      const type = puce[1] ? 'ul' : 'ol';
      if (paragraphe.length || (liste && liste.type !== type)) fermer();
      liste ||= { type, lignes: [] };
      liste.lignes.push(puce[2]);
    } else if (titre) {
      fermer();
      const niveau = Math.min(6, titre[1].length + 1);
      sortie.push(liens ? `<h${niveau}>${enLigne(titre[2], liens)}</h${niveau}>` : `<p><strong>${enLigne(titre[2])}</strong></p>`);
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
