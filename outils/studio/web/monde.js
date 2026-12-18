// Monde des agents, dans l'onglet Orchestrateur. Se greffe sur pageOrchestrateur et afficher sans modifier leurs fichiers.
const monde = (() => {
  const TUILE = { l: 180, h: 130 };
  const ECART = 230;
  const ZOOM_MIN = 0.3;
  const ZOOM_MAX = 2.5;
  const PAR_PAGE = 4;
  const LIBELLE = { travaille: 'travaille', attend: 'attend', inconnu: 'inconnu' };
  const POINT = { travaille: '#57c46a', attend: '#f8b521', inconnu: '#8d93a0' };
  const TOIT = { session: '#8a4b2a', pilote: '#9b2c1c', zone: '#2f5f7a', chat: '#5b4a8a', 'sous-agent': '#4c6b3c' };
  const CLAIR = { session: '#c07a4e', pilote: '#d4452f', zone: '#4d8fb0', chat: '#8b76c9', 'sous-agent': '#7aa35f' };
  const ETATS = {
    travaille: { libelle: 'EN ACTION', couleur: '#57c46a' },
    attend: { libelle: 'EN ATTENTE', couleur: '#f8b521' },
    inconnu: { libelle: 'INCONNU', couleur: '#8d93a0' },
    termine: { libelle: 'TERMINÉ', couleur: '#7fd4ff' }
  };
  const camera = { x: 0, y: 0, z: 1 };
  const replie = { plan: false, liste: false, fiche: false };
  const brouillons = {};
  const retours = {};
  const touches = new Set();
  let agents = [];
  let places = new Map();
  let actif = true;
  let choisi = null;
  let pageJournal = 0;
  let cadrer = true;
  let glisse = null;
  let boucle = 0;
  let precedent = 0;
  let erreur = '';
  let survol = null;
  let mouvement = true;
  try {
    const requete = matchMedia('(prefers-reduced-motion: reduce)');
    mouvement = !requete.matches;
    requete.addEventListener('change', e => { mouvement = !e.matches; });
  } catch (e) {
    mouvement = true;
  }

  const sansAccent = texte => String(texte || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim().toLowerCase();
  const etatDe = a => (sansAccent(a.etat_declare) === 'termine' ? 'termine' : (ETATS[a.etat] ? a.etat : 'inconnu'));

  const racine = document.createElement('article');
  racine.className = 'paper monde';
  racine.dataset.repere = 'monde';
  racine.dataset.ui = 'monde';
  racine.innerHTML = `<div class="monde-barre" data-ui="monde-barre"><h1>Monde des agents</h1>
<button type="button" class="action" data-monde="zoom-moins" aria-label="Dézoomer">-</button>
<button type="button" class="action" data-monde="zoom-plus" aria-label="Zoomer">+</button>
<button type="button" class="action" data-monde="centrer">Recentrer</button>
<button type="button" class="action" data-monde="classique">Tranches et attente</button></div>
<div class="monde-corps">
<section class="monde-plan" data-ui="monde-plan" data-panneau="plan"><button type="button" class="monde-titre" data-monde="plier" aria-expanded="true">Plan</button>
<div class="monde-contenu"><canvas aria-label="Plan des agents : glisser ou flèches pour se déplacer, molette pour zoomer"></canvas>
<p class="monde-legende"><span class="monde-ligne"><span class="monde-puce"><i class="monde-ico ico-action"></i>En action</span><span class="monde-puce"><i class="monde-ico attente"></i>En attente</span><span class="monde-puce"><i class="monde-ico inconnu"></i>Inconnu</span><span class="monde-puce"><i class="monde-ico termine"></i>Terminé</span></span><span class="monde-ligne"><span class="monde-puce"><i class="monde-trait plein"></i>Lien parent</span><span class="monde-puce"><i class="monde-trait pilote"></i>Lien PILOTE</span><span class="monde-puce"><kbd>ZQSD</kbd> déplacer</span><span class="monde-puce"><kbd>molette</kbd> zoom</span></span></p></div></section>
<div class="monde-cote" data-ui="monde-cote">
<section data-panneau="liste"><button type="button" class="monde-titre" data-monde="plier" aria-expanded="true">Répertoire</button><div class="monde-contenu" id="monde-liste"></div></section>
<section data-panneau="fiche" hidden><button type="button" class="monde-titre" data-monde="plier" aria-expanded="true">Fiche</button><div class="monde-contenu" id="monde-fiche">
<div id="monde-infos"></div>
<form id="monde-form"><label for="monde-texte">Lui confier un travail (mis en file)</label>
<textarea id="monde-texte" rows="2" maxlength="300"></textarea>
<button class="action" type="submit">Mettre en file</button><p id="monde-retour" role="status"></p></form></div></section>
</div></div>`;
  const trouver = s => racine.querySelector(s);
  const toile = trouver('canvas');
  const champ = trouver('#monde-texte');

  const visible = () => vue.page === 'orchestrateur' && actif && !orchestrateur.ouvert;
  const agent = id => agents.find(a => a.id === id);

  // Disposition : zone racine, sessions, zones, puis sous-agents.
  function disposer() {
    places = new Map();
    const rang = (liste, y, pas = ECART) => liste.forEach((a, i) => places.set(a.id, { x: (i - (liste.length - 1) / 2) * pas, y }));
    rang(agents.filter(a => a.id === 'studio_jeux'), 0);
    rang(agents.filter(a => a.genre === 'pilote' || a.genre === 'chat'), 210, ECART * 2);
    rang(agents.filter(a => a.genre === 'zone'), 440);
    const sous = agents.filter(a => a.genre === 'sous-agent');
    sous.sort((a, b) => (places.get(a.parent)?.x || 0) - (places.get(b.parent)?.x || 0));
    rang(sous, 660);
  }

  function recentrer() {
    const pts = [...places.values()];
    const l = toile.clientWidth;
    const h = toile.clientHeight;
    if (!pts.length || !l || !h) return false;
    const xs = pts.map(p => p.x);
    const ys = pts.map(p => p.y);
    const [g, d, t, b] = [Math.min(...xs) - TUILE.l / 2, Math.max(...xs) + TUILE.l / 2, Math.min(...ys) - TUILE.h / 2, Math.max(...ys) + TUILE.h / 2 + 50];
    camera.z = Math.max(ZOOM_MIN, Math.min(1.3, (l - 30) / (d - g), (h - 30) / (b - t)));
    camera.x = (g + d) / 2;
    camera.y = (t + b) / 2;
    return true;
  }

  const ecran = p => ({ x: toile.clientWidth / 2 + (p.x - camera.x) * camera.z, y: toile.clientHeight / 2 + (p.y - camera.y) * camera.z });

  // Point de la souris, en pixels du canvas avant la mise a l'echelle de l'application.
  function pointeur(e) {
    const r = toile.getBoundingClientRect();
    const echelle = r.width / toile.clientWidth || 1;
    return { x: (e.clientX - r.left) / echelle, y: (e.clientY - r.top) / echelle };
  }

  function zoomer(facteur, centre = { x: toile.clientWidth / 2, y: toile.clientHeight / 2 }) {
    const z = Math.max(ZOOM_MIN, Math.min(ZOOM_MAX, camera.z * facteur));
    const dx = centre.x - toile.clientWidth / 2;
    const dy = centre.y - toile.clientHeight / 2;
    camera.x += dx / camera.z - dx / z;
    camera.y += dy / camera.z - dy / z;
    camera.z = z;
  }

  // Dessin

  function personnage(c, a, t, etat) {
    const vif = etat === 'travaille';
    const attend = etat === 'attend';
    const inconnu = etat === 'inconnu';
    const termine = etat === 'termine';
    const phase = vif ? t / 200 : attend ? t / 800 : 0;
    const bond = mouvement ? (vif ? Math.abs(Math.sin(phase)) * 4 : attend ? Math.sin(phase) * 1.5 : 0) : 0;
    const corps = inconnu ? '#7d8492' : (TOIT[a.genre] || '#2f5f7a');
    const clair = inconnu ? '#aab0bd' : (CLAIR[a.genre] || '#7fb2d6');
    const decal = vif ? -22 : 0;
    c.save();
    c.fillStyle = 'rgba(0,0,0,0.45)';
    c.beginPath();
    c.ellipse(decal, 55, 28, 7, 0, 0, Math.PI * 2);
    c.fill();
    c.restore();
    c.save();
    c.translate(decal, 8 - bond);
    c.scale(1.15, 1.15);
    c.fillStyle = '#0c2942';
    c.fillRect(-14, 25, 10, 15);
    c.fillRect(4, 25, 10, 15);
    c.fillStyle = '#03182c';
    c.fillRect(-15, 37, 12, 3);
    c.fillRect(3, 37, 12, 3);
    const bras = vif && mouvement ? Math.sin(t / 90) * 4 : 0;
    c.fillStyle = corps;
    c.fillRect(-25, 5, 8, 18 + bras);
    c.fillRect(17, 5, 8, 18 - bras);
    c.fillRect(-18, 0, 36, 27);
    c.fillStyle = clair;
    c.fillRect(-18, 0, 36, 5);
    c.fillStyle = 'rgba(255,255,255,0.10)';
    c.fillRect(-18, 5, 36, 2);
    c.fillStyle = '#f8b521';
    c.fillRect(-3, 11, 6, 6);
    c.fillStyle = '#f3cf9a';
    c.fillRect(-15, -24, 30, 25);
    c.fillStyle = '#011a37';
    if (a.genre !== 'zone') {
      c.fillRect(-9, -14, 4, 5);
      c.fillRect(5, -14, 4, 5);
    }
    if (inconnu) {
      c.fillStyle = 'rgba(125,132,146,0.9)';
      c.fillRect(-18, -28, 36, 8);
      c.fillStyle = '#8d93a0';
      c.fillRect(-15, -17, 30, 3);
    }
    if (a.genre === 'pilote') {
      c.fillStyle = corps;
      c.fillRect(-17, -28, 34, 8);
      c.fillStyle = '#f8b521';
      c.beginPath();
      c.moveTo(-16, -28); c.lineTo(-11, -39); c.lineTo(-5, -28);
      c.lineTo(0, -40); c.lineTo(5, -28); c.lineTo(11, -39); c.lineTo(16, -28);
      c.closePath();
      c.fill();
      c.fillStyle = '#d4452f';
      c.fillRect(-2, -34, 4, 4);
    } else if (a.genre === 'session') {
      c.fillStyle = corps;
      c.fillRect(-16, -27, 32, 5);
      c.fillStyle = clair;
      c.fillRect(-2, -36, 4, 10);
      c.fillStyle = '#f8b521';
      c.fillRect(-4, -39, 8, 5);
    } else if (a.genre === 'zone') {
      c.fillStyle = corps;
      c.fillRect(-16, -28, 32, 6);
      c.fillStyle = '#0c2942';
      c.fillRect(-16, -21, 32, 8);
      c.fillStyle = '#9be6ff';
      c.fillRect(-13, -18, 26, 3);
    } else if (a.genre === 'chat') {
      c.fillStyle = clair;
      c.beginPath();
      c.moveTo(-14, -22); c.lineTo(-11, -35); c.lineTo(-3, -24);
      c.closePath();
      c.fill();
      c.beginPath();
      c.moveTo(14, -22); c.lineTo(11, -35); c.lineTo(3, -24);
      c.closePath();
      c.fill();
      c.strokeStyle = clair;
      c.lineWidth = 4;
      c.beginPath();
      c.arc(0, -16, 18, Math.PI * 1.05, Math.PI * 1.95);
      c.stroke();
      c.fillStyle = clair;
      c.fillRect(-23, -18, 5, 12);
      c.fillRect(18, -18, 5, 12);
    } else {
      c.fillStyle = clair;
      c.fillRect(-15, -27, 30, 5);
      c.fillStyle = '#f8b521';
      c.fillRect(-2, -32, 4, 6);
    }
    c.restore();
    if (vif) {
      c.save();
      c.fillStyle = '#0c2942';
      c.fillRect(24, -24, 56, 44);
      c.fillStyle = '#1b3a56';
      c.fillRect(27, -21, 50, 34);
      c.fillStyle = mouvement && Math.sin(t / 130) > 0 ? '#9be6ff' : '#5fc4ee';
      c.fillRect(29, -19, 46, 30);
      c.fillStyle = 'rgba(3,24,44,0.55)';
      c.fillRect(33, -14, 26, 3);
      c.fillRect(33, -8, 34, 3);
      c.fillRect(33, -2, 18, 3);
      c.fillStyle = '#03182c';
      c.fillRect(42, 20, 20, 6);
      c.fillRect(34, 26, 36, 4);
      for (let i = 0; i < 4; i++) {
        const p = mouvement ? (t / 900 + i / 4) % 1 : (i + 1) / 5;
        c.fillStyle = `rgba(248,181,33,${0.9 - p * 0.7})`;
        c.fillRect(30 + i * 12, -28 - p * 12, 4, 4);
      }
      c.restore();
    }
    if (attend) {
      c.save();
      c.fillStyle = '#fadba4';
      c.textAlign = 'left';
      const flot = mouvement ? Math.sin(t / 600) * 2 : 0;
      c.font = 'bold 20px Arial, sans-serif';
      c.fillText('z', 22, -16 + flot);
      c.font = 'bold 16px Arial, sans-serif';
      c.fillText('z', 35, -25 + flot);
      c.font = 'bold 13px Arial, sans-serif';
      c.fillText('z', 44, -33 + flot);
      c.restore();
    }
    if (inconnu) {
      c.save();
      c.fillStyle = '#fadba4';
      c.font = 'bold 26px Arial, sans-serif';
      c.textAlign = 'center';
      c.fillText('?', 40, -18);
      c.restore();
    }
    if (termine) {
      c.save();
      c.strokeStyle = '#7fd4ff';
      c.lineWidth = 3.5;
      c.lineCap = 'round';
      c.beginPath();
      c.moveTo(26, 4); c.lineTo(33, 11); c.lineTo(48, -6);
      c.stroke();
      c.restore();
    }
  }

  function pointLien(a, b, pilote, u) {
    const depart = a.y + TUILE.h / 2 - 6;
    const arrivee = b.y - TUILE.h / 2 + 4;
    const milieu = depart + (arrivee - depart) * (pilote ? 0.7 : 0.45);
    const x1 = a.x + (pilote ? 14 : 0);
    const x2 = b.x + (pilote ? 14 : 0);
    const v = 1 - u;
    return {
      x: v * v * v * x1 + 3 * v * v * u * a.x + 3 * v * u * u * b.x + u * u * u * x2,
      y: v * v * v * depart + 3 * v * v * u * milieu + 3 * v * u * u * milieu + u * u * u * arrivee,
      x1, x2, depart, arrivee, milieu
    };
  }

  function lien(c, a, b, pilote, actif, t) {
    const p = pointLien(a, b, pilote, 0);
    const trace = () => {
      c.beginPath();
      c.moveTo(p.x1, p.depart);
      c.bezierCurveTo(a.x, p.milieu, b.x, p.milieu, p.x2, p.arrivee);
    };
    c.save();
    c.lineCap = 'round';
    c.lineJoin = 'round';
    if (actif) {
      c.strokeStyle = pilote ? 'rgba(248,181,33,0.16)' : 'rgba(155,230,255,0.13)';
      c.lineWidth = pilote ? 11 : 9;
      trace();
      c.stroke();
    }
    c.strokeStyle = actif ? (pilote ? 'rgba(248,181,33,0.98)' : 'rgba(250,219,164,0.8)')
      : (pilote ? 'rgba(248,181,33,0.36)' : 'rgba(250,219,164,0.12)');
    c.lineWidth = actif ? (pilote ? 4.5 : 3.5) : (pilote ? 2.8 : 1.8);
    if (pilote) c.setLineDash([10, 7]);
    trace();
    c.stroke();
    c.setLineDash([]);
    if (pilote) {
      c.fillStyle = `rgba(248,181,33,${actif ? 0.98 : 0.45})`;
      c.beginPath();
      c.moveTo(p.x2, p.arrivee + 2);
      c.lineTo(p.x2 - 7, p.arrivee - 10);
      c.lineTo(p.x2 + 7, p.arrivee - 10);
      c.closePath();
      c.fill();
    }
    if (actif) {
      const flux = mouvement ? (t / 1200) % 1 : 0;
      for (let i = 0; i < 3; i++) {
        const q = pointLien(a, b, pilote, (flux + i / 3) % 1);
        c.fillStyle = pilote ? '#ffe08a' : '#9be6ff';
        c.globalAlpha = 0.95;
        c.beginPath();
        c.arc(q.x, q.y, pilote ? 4 : 3.5, 0, Math.PI * 2);
        c.fill();
      }
      c.globalAlpha = 1;
    }
    c.restore();
  }

  function panneau(c, x, y, l, h, coupe) {
    c.beginPath();
    c.moveTo(x + coupe, y);
    c.lineTo(x + l - coupe, y);
    c.lineTo(x + l, y + coupe);
    c.lineTo(x + l, y + h - coupe);
    c.lineTo(x + l - coupe, y + h);
    c.lineTo(x + coupe, y + h);
    c.lineTo(x, y + h - coupe);
    c.lineTo(x, y + coupe);
    c.closePath();
  }

  function iconeEtat(c, etat, x, y, taille, couleur) {
    const u = taille / 2;
    c.save();
    c.translate(x, y);
    c.fillStyle = couleur;
    c.strokeStyle = couleur;
    c.lineWidth = 2.5;
    c.lineCap = 'round';
    if (etat === 'travaille') {
      c.beginPath();
      c.moveTo(-u * 0.55, -u * 0.85);
      c.lineTo(u * 0.85, 0);
      c.lineTo(-u * 0.55, u * 0.85);
      c.closePath();
      c.fill();
    } else if (etat === 'attend') {
      c.fillRect(-u * 0.7, -u * 0.8, u * 0.5, u * 1.6);
      c.fillRect(u * 0.2, -u * 0.8, u * 0.5, u * 1.6);
    } else if (etat === 'termine') {
      c.beginPath();
      c.moveTo(-u * 0.75, 0);
      c.lineTo(-u * 0.15, u * 0.6);
      c.lineTo(u * 0.8, -u * 0.7);
      c.stroke();
    } else {
      c.font = `bold ${Math.round(taille * 1.3)}px Arial`;
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      c.fillText('?', 0, 1);
    }
    c.restore();
  }

  function iconeRole(c, genre, x, y, taille) {
    const u = taille / 2;
    c.save();
    c.translate(x, y);
    c.fillStyle = '#fadba4';
    c.strokeStyle = '#fadba4';
    c.lineWidth = 2;
    if (genre === 'pilote') {
      c.beginPath();
      c.moveTo(-u, u * 0.4); c.lineTo(-u * 0.6, -u * 0.5); c.lineTo(-u * 0.2, u * 0.1);
      c.lineTo(u * 0.2, -u * 0.6); c.lineTo(u * 0.6, u * 0.1); c.lineTo(u, -u * 0.4);
      c.lineTo(u * 0.8, u * 0.6); c.lineTo(-u * 0.8, u * 0.6);
      c.closePath();
      c.fill();
    } else if (genre === 'session') {
      c.fillRect(-u, -u * 0.7, u * 2, u * 0.5);
      c.fillRect(-u * 0.8, -u * 0.1, u * 1.6, u * 0.5);
      c.fillRect(-u * 0.6, u * 0.5, u * 1.2, u * 0.5);
    } else if (genre === 'zone') {
      c.beginPath();
      c.moveTo(-u * 0.8, -u * 0.6); c.lineTo(u * 0.8, -u * 0.6);
      c.lineTo(u * 0.5, u * 0.7); c.lineTo(-u * 0.5, u * 0.7);
      c.closePath();
      c.fill();
      c.fillStyle = '#08243f';
      c.fillRect(-u * 0.25, -u * 0.2, u * 0.5, u * 0.5);
    } else if (genre === 'chat') {
      c.fillRect(-u * 0.9, -u * 0.8, u * 1.8, u * 1.1);
      c.beginPath();
      c.moveTo(-u * 0.4, u * 0.3); c.lineTo(-u * 0.4, u * 0.9); c.lineTo(u * 0.1, u * 0.3);
      c.closePath();
      c.fill();
    } else {
      c.beginPath();
      c.arc(0, 0, u * 0.55, 0, Math.PI * 2);
      c.fill();
      c.beginPath();
      c.arc(0, 0, u * 0.9, 0, Math.PI * 2);
      c.stroke();
    }
    c.restore();
  }

  const ETOILES = (() => {
    let graine = 11;
    const alea = () => (graine = (graine * 16807) % 2147483647) / 2147483647;
    return Array.from({ length: 90 }, () => ({ x: alea(), y: alea() * 0.62, r: 0.6 + alea() * 1.6, phase: alea() * Math.PI * 2 }));
  })();

  function fond(c, l, h, t) {
    const g = c.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, '#021a33');
    g.addColorStop(0.42, '#052c50');
    g.addColorStop(0.43, '#031f3a');
    g.addColorStop(1, '#010b18');
    c.fillStyle = g;
    c.fillRect(0, 0, l, h);
    const horizon = h * 0.34;
    const halo = c.createRadialGradient(l / 2, horizon, 0, l / 2, horizon, Math.max(l, h) * 0.58);
    halo.addColorStop(0, 'rgba(248,181,33,0.12)');
    halo.addColorStop(1, 'rgba(248,181,33,0)');
    c.fillStyle = halo;
    c.fillRect(0, 0, l, h);
    const sec = mouvement ? t / 900 : 0;
    c.fillStyle = '#fadba4';
    for (const e of ETOILES) {
      const x = ((e.x * l - camera.x * 0.03) % l + l) % l;
      const y = ((e.y * horizon * 1.6 - camera.y * 0.02) % horizon + horizon) % horizon;
      c.globalAlpha = mouvement ? 0.25 + 0.55 * Math.abs(Math.sin(sec + e.phase)) : 0.55;
      c.fillRect(x, y, e.r, e.r);
    }
    c.globalAlpha = 1;
    const fuyant = l / 2 - camera.x * 0.06;
    c.strokeStyle = 'rgba(248,181,33,0.13)';
    c.lineWidth = 1;
    c.beginPath();
    for (let i = -8; i <= 8; i++) {
      c.moveTo(fuyant, horizon);
      c.lineTo(l / 2 + i * (l / 5) - camera.x * 0.2, h);
    }
    const decal = ((camera.y * 0.14) % 18 + 18) % 18;
    for (let k = 0; k <= 10; k++) {
      const f = k / 10;
      const y = horizon + (h - horizon) * f * f + decal * f;
      if (y < horizon || y > h) continue;
      c.moveTo(0, y);
      c.lineTo(l, y);
    }
    c.stroke();
    c.strokeStyle = 'rgba(248,181,33,0.2)';
    c.beginPath();
    c.moveTo(0, horizon);
    c.lineTo(l, horizon);
    c.stroke();
    const v = c.createRadialGradient(l / 2, h / 2, Math.min(l, h) * 0.2, l / 2, h / 2, Math.max(l, h) * 0.72);
    v.addColorStop(0, 'rgba(1,10,24,0)');
    v.addColorStop(1, 'rgba(1,8,18,0.76)');
    c.fillStyle = v;
    c.fillRect(0, 0, l, h);
  }

  function couper(c, texte, largeur) {
    if (c.measureText(texte).width <= largeur) return texte;
    let coupe = texte;
    while (coupe && c.measureText(`${coupe}...`).width > largeur) coupe = coupe.slice(0, -1);
    return `${coupe}...`;
  }

  function dessiner(t) {
    const l = toile.clientWidth;
    const h = toile.clientHeight;
    if (!l || !h) return;
    const densite = (toile.getBoundingClientRect().width / l || 1) * devicePixelRatio;
    if (toile.width !== Math.round(l * densite) || toile.height !== Math.round(h * densite)) {
      toile.width = Math.round(l * densite);
      toile.height = Math.round(h * densite);
    }
    const c = toile.getContext('2d');
    c.setTransform(densite, 0, 0, densite, 0, 0);
    fond(c, l, h, t);
    c.save();
    c.translate(l / 2, h / 2);
    c.scale(camera.z, camera.z);
    c.translate(-camera.x, -camera.y);
    const piloteId = places.has('orchestrateur') ? 'orchestrateur' : null;
    const pilote = piloteId ? places.get(piloteId) : null;
    for (const a of agents) {
      const p = places.get(a.id);
      if (!p) continue;
      const parent = a.parent ? places.get(a.parent) : null;
      const actif = etatDe(a) === 'travaille';
      const lienPilote = Boolean(a.equipe_pilote && pilote && a.id !== piloteId);
      if (parent && parent !== p && !(lienPilote && a.parent === piloteId)) lien(c, parent, p, false, actif, t);
      if (lienPilote) lien(c, pilote, p, true, actif, t);
    }
    // Pont entre deux projets : son nom est ecrit au milieu du lien.
    for (const a of agents) {
      const p = places.get(a.id);
      const parent = a.pont && a.parent ? places.get(a.parent) : null;
      if (!p || !parent) continue;
      const g = pointLien(parent, p, false, 0.78);
      const x = g.x, y = g.y;
      c.save();
      c.font = 'bold 19px Arial, sans-serif';
      const large = c.measureText(a.pont).width + 22;
      c.fillStyle = '#011a37';
      c.strokeStyle = '#f8b521';
      c.lineWidth = 2;
      c.beginPath();
      c.roundRect(x - large / 2, y - 16, large, 32, 16);
      c.fill();
      c.stroke();
      c.fillStyle = '#f8b521';
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      c.fillText(a.pont, x, y + 1);
      c.restore();
    }
    for (const a of agents) {
      const p = places.get(a.id);
      if (!p) continue;
      const etat = etatDe(a);
      const meta = ETATS[etat];
      const x = -TUILE.l / 2;
      const y = -TUILE.h / 2;
      const choisiIci = a.id === choisi;
      const survoleIci = a.id === survol;
      const actif = choisiIci || survoleIci;
      const pulsation = etat === 'travaille' && mouvement ? 0.5 + 0.5 * Math.sin(t / 320) : 0;
      c.save();
      c.translate(p.x, p.y);
      if (etat !== 'inconnu') {
        c.save();
        panneau(c, x, y, TUILE.l, TUILE.h, 14);
        c.strokeStyle = meta.couleur;
        c.globalAlpha = etat === 'travaille' ? 0.13 + pulsation * 0.14 : 0.12;
        c.lineWidth = 11 + (etat === 'travaille' ? pulsation * 3 : 0);
        c.stroke();
        c.restore();
      }
      c.save();
      panneau(c, x, y, TUILE.l, TUILE.h, 14);
      c.fillStyle = survoleIci ? '#0d3254' : '#08243f';
      c.fill();
      c.clip();
      const corps = c.createLinearGradient(0, y, 0, y + TUILE.h);
      corps.addColorStop(0, 'rgba(255,255,255,0.05)');
      corps.addColorStop(0.35, 'rgba(255,255,255,0)');
      corps.addColorStop(1, 'rgba(0,0,0,0.18)');
      c.fillStyle = corps;
      c.fillRect(x, y, TUILE.l, TUILE.h);
      c.fillStyle = TOIT[a.genre] || '#2f5f7a';
      c.fillRect(x, y, TUILE.l, 24);
      c.fillStyle = CLAIR[a.genre] || '#7fb2d6';
      c.fillRect(x, y, 4, 24);
      c.fillStyle = 'rgba(255,255,255,0.10)';
      c.fillRect(x, y + 23, TUILE.l, 1);
      c.restore();
      iconeRole(c, a.genre, x + 16, y + 12, 14);
      c.fillStyle = '#fadba4';
      c.font = 'bold 14px Arial, sans-serif';
      c.textAlign = 'left';
      c.textBaseline = 'middle';
      c.fillText(String(a.genre || '').toUpperCase(), x + 29, y + 12);
      c.fillStyle = '#03182c';
      c.beginPath();
      c.arc(x + TUILE.l - 17, y + 12, 12, 0, Math.PI * 2);
      c.fill();
      c.strokeStyle = meta.couleur;
      c.globalAlpha = etat === 'inconnu' ? 0.75 : 0.9;
      c.lineWidth = 1.5;
      if (etat === 'inconnu') c.setLineDash([3, 3]);
      c.beginPath();
      c.arc(x + TUILE.l - 17, y + 12, 12, 0, Math.PI * 2);
      c.stroke();
      c.setLineDash([]);
      c.globalAlpha = 1;
      iconeEtat(c, etat, x + TUILE.l - 17, y + 12, 11, meta.couleur);
      personnage(c, a, t + p.x * 7, etat);
      c.save();
      panneau(c, x, y, TUILE.l, TUILE.h, 14);
      c.strokeStyle = meta.couleur;
      c.globalAlpha = etat === 'inconnu' ? 0.9 : (etat === 'travaille' ? 0.72 + pulsation * 0.28 : 0.95);
      c.lineWidth = actif ? 5.5 : 4;
      if (etat === 'inconnu') c.setLineDash([10, 7]);
      c.stroke();
      c.restore();
      if (survoleIci && !choisiIci) {
        c.save();
        panneau(c, x + 6, y + 6, TUILE.l - 12, TUILE.h - 12, 10);
        c.strokeStyle = 'rgba(250,219,164,0.55)';
        c.lineWidth = 1.5;
        c.stroke();
        c.restore();
      }
      c.restore();
    }
    c.restore();
    // Textes en taille fixe, independante du zoom, pour rester lisibles.
    c.textAlign = 'center';
    c.textBaseline = 'alphabetic';
    for (const a of agents) {
      const p = places.get(a.id);
      if (!p) continue;
      const bas = ecran({ x: p.x, y: p.y + TUILE.h / 2 });
      const large = Math.max(60, Math.min(240, ECART * camera.z - 12));
      const etat = etatDe(a);
      const meta = ETATS[etat];
      const montreTache = Boolean(a.tache && camera.z >= 0.95);
      c.fillStyle = 'rgba(1,15,32,0.94)';
      c.fillRect(bas.x - large / 2, bas.y + 2, large, montreTache ? 60 : 40);
      c.fillStyle = meta.couleur;
      c.globalAlpha = 0.85;
      c.fillRect(bas.x - large / 2, bas.y + 2, large, 2);
      c.globalAlpha = 1;
      c.font = 'bold 18px Arial, sans-serif';
      const nom = couper(c, a.nom, large - 10);
      c.fillStyle = '#ffffff';
      c.fillText(nom, bas.x, bas.y + 19);
      c.font = 'bold 16px Arial, sans-serif';
      const lw = Math.min(large - 4, c.measureText(meta.libelle).width + 16);
      c.fillStyle = meta.couleur;
      c.fillRect(bas.x - lw / 2, bas.y + 24, lw, 17);
      c.fillStyle = '#011a37';
      c.fillText(meta.libelle, bas.x, bas.y + 36.5);
      if (montreTache) {
        c.font = '16px Arial, sans-serif';
        c.fillStyle = '#fadba4';
        c.fillText(couper(c, a.tache, large - 10), bas.x, bas.y + 57);
      }
    }
    if (choisi) {
      const p = places.get(choisi);
      if (p) {
        const o = ecran(p);
        const w = (TUILE.l / 2) * camera.z + 8;
        const hh = (TUILE.h / 2) * camera.z + 8;
        const puls = mouvement ? 3 + Math.sin(t / 260) * 3 : 3;
        c.save();
        c.strokeStyle = '#ffd979';
        c.lineWidth = 3;
        c.lineCap = 'round';
        const coin = 14;
        for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
          const cx = o.x + sx * (w + puls);
          const cy = o.y + sy * (hh + puls);
          c.beginPath();
          c.moveTo(cx - sx * coin, cy);
          c.lineTo(cx, cy);
          c.lineTo(cx, cy - sy * coin);
          c.stroke();
        }
        c.restore();
      }
    }
    if (erreur) {
      c.fillStyle = '#fadba4';
      c.font = '17px Arial, sans-serif';
      c.fillText(erreur, l / 2, 24);
    }
  }

  // Manette : stick droit et gachettes, inutilises par la navigation de cet ecran.
  function manette(dt) {
    const m = [...(navigator.getGamepads?.() || [])].find(x => x && x.connected !== false);
    if (!m || !document.hasFocus() || document.getElementById('manette-aide')?.hidden === false) return;
    const selection = typeof pad !== 'undefined' ? pad.selection() : null;
    if (selection && !contenu.contains(selection)) return;
    const reglage = Manette.controles(m, monde.profils);
    if (reglage.origine === 'inconnue') return;
    const etat = Manette.lire(m, reglage.table);
    camera.x += etat.dx * dt * 0.8 / camera.z;
    camera.y += etat.dy * dt * 0.8 / camera.z;
    if (etat.roles.has('gachette_g')) zoomer(1 - dt * 0.0015);
    if (etat.roles.has('gachette_d')) zoomer(1 + dt * 0.0015);
  }

  function image(t) {
    if (!racine.isConnected || !visible()) { boucle = 0; touches.clear(); return; }
    boucle = requestAnimationFrame(image);
    const dt = Math.min(50, t - precedent || 16);
    precedent = t;
    if (cadrer && recentrer()) cadrer = false;
    const sens = (a, b, c) => Number(touches.has(a) || touches.has(b)) - Number(c.some(x => touches.has(x)));
    camera.x += sens('arrowright', 'd', ['arrowleft', 'q']) * dt * 0.6 / camera.z;
    camera.y += sens('arrowdown', 's', ['arrowup', 'z']) * dt * 0.6 / camera.z;
    manette(dt);
    dessiner(t);
  }

  // Panneaux

  function dessinerListe() {
    const boite = trouver('#monde-liste');
    const actifId = boite.contains(document.activeElement) ? document.activeElement.dataset.cle : null;
    const etats = agents.map(etatDe);
    const actions = etats.filter(e => e === 'travaille').length;
    const attentes = etats.filter(e => e === 'attend').length;
    const lignes = agents.map(a => {
      const etat = etatDe(a);
      return `<button type="button" class="monde-agent monde-${etat}" data-monde="agent" data-cle="${echapper(a.id)}" aria-pressed="${a.id === choisi}">`
        + `<span class="monde-point monde-${etat}" aria-hidden="true"></span><strong>${echapper(a.nom)}</strong>`
        + `<span class="monde-pastille">${ETATS[etat].libelle}</span></button>`;
    }).join('');
    boite.innerHTML = `<p class="monde-compte">${actions} en action &#183; ${attentes} en attente</p>`
      + (lignes || `<p>${echapper(erreur || 'Lecture en cours.')}</p>`);
    if (actifId) boite.querySelector(`[data-cle="${CSS.escape(actifId)}"]`)?.focus();
    if (window.Fx?.agentState) {
      boite.querySelectorAll('.monde-point').forEach(p => Fx.agentState(p, p.classList.contains('monde-travaille') ? 'working' : p.classList.contains('monde-attend') ? 'waiting' : 'idle', { silent: true }));
      Fx.agentState(document.querySelector('.side button[data-groupe="agents"]'), actions ? 'working' : 'idle', { silent: true });
    }
  }

  function dessinerFiche() {
    const a = agent(choisi);
    trouver('[data-panneau="fiche"]').hidden = !a;
    if (!a) return;
    const pages = Math.max(1, Math.ceil(a.journal.length / PAR_PAGE));
    pageJournal = Math.min(pageJournal, pages - 1);
    const lignes = a.journal.slice(pageJournal * PAR_PAGE, (pageJournal + 1) * PAR_PAGE)
      .map(x => `<li title="${echapper(x.texte)}">${echapper(x.date.slice(5))} (${echapper(x.type)}) ${echapper(x.texte)}</li>`).join('');
    const parent = agent(a.parent);
    const etat = etatDe(a);
    trouver('#monde-infos').innerHTML = `<div class="monde-tete"><h2>${echapper(a.nom)}</h2><button type="button" class="back" data-monde="fermer">Fermer</button></div>`
      + `<p class="monde-court" title="${echapper(a.role)}">${echapper(a.role || 'Rôle inconnu.')}</p>`
      + `<p><span class="monde-point monde-${etat}"></span><strong>${ETATS[etat].libelle}</strong>${a.etat_declare ? ` (déclaré : ${echapper(libelle(a.etat_declare))})` : ''}${parent ? ` &#183; sous ${echapper(parent.nom)}` : ''}</p>`
      + `<p class="monde-court" title="${echapper(a.tache)}"><strong>Tâche :</strong> ${echapper(a.tache || 'inconnue')}</p>`
      + `<p><strong>Dernière déclaration :</strong> ${echapper(a.depuis || 'inconnue')}</p>`
      + `<h3>Journal</h3>${lignes ? `<ul class="monde-journal">${lignes}</ul>` : '<p>Aucune ligne de journal.</p>'}`
      + (pages > 1 ? `<p class="monde-pages"><button type="button" class="link" data-monde="recents" ${pageJournal ? '' : 'disabled'}>Plus récent</button> ${pageJournal + 1}/${pages} <button type="button" class="link" data-monde="anciens" ${pageJournal < pages - 1 ? '' : 'disabled'}>Plus ancien</button></p>` : '');
    trouver('#monde-retour').textContent = retours[a.id] || '';
  }

  function plier(nom, oui) {
    replie[nom] = oui;
    const section = trouver(`[data-panneau="${nom}"]`);
    section.classList.toggle('replie', oui);
    section.querySelector('.monde-titre').setAttribute('aria-expanded', String(!oui));
  }

  function ouvrir(id) {
    if (choisi) brouillons[choisi] = champ.value;
    choisi = id;
    pageJournal = 0;
    champ.value = brouillons[id] || '';
    plier('fiche', false);
    // La fiche prend la place du repertoire, qui se deplie d'un clic.
    plier('liste', Boolean(id));
    dessinerListe();
    dessinerFiche();
  }

  async function charger() {
    try {
      const lu = (await lireJson('/api/monde')).agents;
      erreur = '';
      if (JSON.stringify(lu) === JSON.stringify(agents)) return;
      const nouveaux = lu.map(a => a.id).join() !== agents.map(a => a.id).join();
      agents = lu;
      disposer();
      if (nouveaux) cadrer = true;
      dessinerListe();
      dessinerFiche();
    } catch (e) {
      erreur = `Le monde ne répond pas : ${e.message}`;
      if (!agents.length) dessinerListe();
    }
  }

  function monter() {
    if (!visible() || racine.isConnected) return;
    contenu.replaceChildren(racine);
    charger();
    if (!boucle) boucle = requestAnimationFrame(image);
  }

  // Greffe sur l'onglet existant.
  const pageClassique = pageOrchestrateur;
  pageOrchestrateur = () => {
    if (visible()) return '';
    const html = pageClassique();
    return orchestrateur.ouvert ? html
      : html.replace('</h1>', '</h1><p class="monde-retour-vue"><button type="button" class="action" data-monde="ouvrir">Voir le monde des agents</button></p>');
  };
  const afficherClassique = afficher;
  afficher = () => {
    if (visible() && racine.isConnected) return;
    afficherClassique();
    monter();
  };

  contenu.addEventListener('click', e => {
    const cible = e.target.closest('[data-monde]');
    if (!cible) return;
    const action = cible.dataset.monde;
    if (action === 'classique' || action === 'ouvrir') { actif = action === 'ouvrir'; afficher(); if (!actif) chargerOrchestrateur(); }
    else if (action === 'zoom-plus') zoomer(1.2);
    else if (action === 'zoom-moins') zoomer(1 / 1.2);
    else if (action === 'centrer') recentrer();
    else if (action === 'agent') {
      const p = places.get(cible.dataset.cle);
      ouvrir(cible.dataset.cle);
      // La vue ne bouge que si l'agent est hors champ.
      const c = p && ecran(p);
      if (c && (c.x < 0 || c.y < 0 || c.x > toile.clientWidth || c.y > toile.clientHeight)) Object.assign(camera, { x: p.x, y: p.y });
    } else if (action === 'fermer') ouvrir(null);
    else if (action === 'recents' || action === 'anciens') { pageJournal += action === 'anciens' ? 1 : -1; dessinerFiche(); }
    else if (action === 'plier') {
      const nom = cible.closest('[data-panneau]').dataset.panneau;
      plier(nom, !replie[nom]);
    }
  });

  toile.addEventListener('pointerdown', e => {
    if (e.button) return;
    const p = pointeur(e);
    survol = null;
    glisse = { depart: p, dernier: p, deplace: false };
    toile.setPointerCapture(e.pointerId);
  });
  toile.addEventListener('pointermove', e => {
    if (!glisse) {
      const p = pointeur(e);
      const dessus = agents.find(a => {
        const c = ecran(places.get(a.id));
        return Math.abs(p.x - c.x) <= TUILE.l / 2 * camera.z && Math.abs(p.y - c.y) <= TUILE.h / 2 * camera.z;
      });
      survol = dessus ? dessus.id : null;
      toile.style.cursor = survol ? 'pointer' : '';
      return;
    }
    const p = pointeur(e);
    glisse.deplace ||= Math.hypot(p.x - glisse.depart.x, p.y - glisse.depart.y) > 5;
    if (glisse.deplace) {
      camera.x -= (p.x - glisse.dernier.x) / camera.z;
      camera.y -= (p.y - glisse.dernier.y) / camera.z;
    }
    glisse.dernier = p;
  });
  toile.addEventListener('pointerleave', () => { survol = null; toile.style.cursor = ''; });
  toile.addEventListener('pointerup', e => {
    if (glisse && !glisse.deplace) {
      const p = pointeur(e);
      const touche = agents.find(a => {
        const c = ecran(places.get(a.id));
        return Math.abs(p.x - c.x) <= TUILE.l / 2 * camera.z && Math.abs(p.y - c.y) <= TUILE.h / 2 * camera.z;
      });
      if (touche) ouvrir(touche.id);
    }
    glisse = null;
  });
  toile.addEventListener('pointercancel', () => { glisse = null; });
  toile.addEventListener('wheel', e => { e.preventDefault(); zoomer(e.deltaY < 0 ? 1.1 : 1 / 1.1, pointeur(e)); }, { passive: false });

  addEventListener('keydown', e => {
    const k = e.key.toLowerCase();
    if (!racine.isConnected || e.ctrlKey || e.altKey || e.metaKey || e.target.closest?.('input, textarea, select')) return;
    if (!['arrowup', 'arrowdown', 'arrowleft', 'arrowright', 'z', 'q', 's', 'd'].includes(k)) return;
    e.preventDefault();
    touches.add(k);
  });
  addEventListener('keyup', e => touches.delete(e.key.toLowerCase()));
  addEventListener('blur', () => touches.clear());
  addEventListener('resize', () => { cadrer = true; });

  champ.addEventListener('keydown', e => {
    if (e.key === 'Enter') { e.preventDefault(); trouver('#monde-form').requestSubmit(); }
  });

  trouver('#monde-form').addEventListener('submit', async e => {
    e.preventDefault();
    const id = choisi;
    const texte = champ.value.trim();
    const dire = message => { retours[id] = message; if (choisi === id) trouver('#monde-retour').textContent = message; };
    if (!texte) { dire('Écrivez le travail à confier.'); return; }
    const bouton = e.target.querySelector('button');
    bouton.disabled = true;
    try {
      await lireJson('/api/monde/travail', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ agent: id, texte }) });
      brouillons[id] = '';
      if (choisi === id) champ.value = '';
      dire('Ajouté à la boîte d\'entrée de la roadmap, à trier.');
    } catch (echec) {
      dire(echec.message);
    }
    bouton.disabled = false;
  });

  setInterval(() => { if (racine.isConnected && !document.hidden) charger(); }, 5000);

  const interface_ = { profils: {} };
  lireJson('/api/manette').then(r => { interface_.profils = r.profils || {}; }).catch(e => console.error(e));
  return interface_;
})();
