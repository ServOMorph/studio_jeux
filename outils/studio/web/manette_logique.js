// Logique manette sans DOM : tables de boutons, apprentissage, navigation spatiale, repetition.
// Roles, noms et dispositions repris de Nuit Cendree (scripts/gamepad.gd), indices propres au navigateur.
const Manette = (() => {
  const ZONE_MORTE = 0.2;
  const SEUIL_DIRECTION = 0.5;
  const SEUIL_GACHETTE = 0.5;
  const SEUIL_APPRIS = 0.7;
  const REPOS_CROIX = 1.1;
  const DELAI_REPETITION = 400;
  const PAS_REPETITION = 150;

  const EMPLACEMENTS = [
    ['face_bas', 'Bouton du bas (A) : valider'],
    ['face_droite', 'Bouton de droite (B) : retour'],
    ['face_gauche', 'Bouton de gauche (X) : micro'],
    ['face_haut', 'Bouton du haut (Y) : chat'],
    ['epaule_g', 'Épaule gauche (le petit bouton, en haut)'],
    ['epaule_d', 'Épaule droite (le petit bouton, en haut)'],
    ['gachette_g', 'Gâchette gauche (enfoncez à fond)'],
    ['gachette_d', 'Gâchette droite (enfoncez à fond)'],
    ['start', 'Bouton Start / Menu / + (au centre droit)'],
    ['select', 'Bouton Select / Vue / - (au centre gauche)'],
    ['croix_haut', 'Croix directionnelle : HAUT'],
    ['croix_bas', 'Croix directionnelle : BAS'],
    ['croix_gauche', 'Croix directionnelle : GAUCHE'],
    ['croix_droite', 'Croix directionnelle : DROITE'],
    ['stick_g_droite', 'Stick gauche : poussez vers la DROITE'],
    ['stick_g_bas', 'Stick gauche : poussez vers le BAS'],
    ['stick_d_droite', 'Stick droit : poussez vers la DROITE'],
    ['stick_d_bas', 'Stick droit : poussez vers le BAS']
  ];

  const bouton = index => ({ type: 'b', index });
  const axe = index => ({ type: 'a', index, sens: 1, repos: 0 });
  const table = (boutons, axes) => Object.fromEntries([
    ...boutons.map(([role, index]) => [role, bouton(index)]),
    ...axes.map(([role, index]) => [role, axe(index)])
  ]);

  const STICKS = [['stick_g_droite', 0], ['stick_g_bas', 1], ['stick_d_droite', 2], ['stick_d_bas', 3]];

  // mapping "standard" de l'API Gamepad.
  const STANDARD = table(
    [['face_bas', 0], ['face_droite', 1], ['face_gauche', 2], ['face_haut', 3], ['epaule_g', 4], ['epaule_d', 5],
      ['gachette_g', 6], ['gachette_d', 7], ['select', 8], ['start', 9], ['croix_haut', 12], ['croix_bas', 13],
      ['croix_gauche', 14], ['croix_droite', 15]], STICKS);

  // PowerA NSW, derive de NSW_MAPPING : a:b2 b:b1 x:b0 y:b3 back:b9 start:b12, croix sur l'axe de chapeau.
  const NSW = {
    ...table([['face_bas', 2], ['face_droite', 1], ['face_gauche', 0], ['face_haut', 3], ['epaule_g', 4],
      ['epaule_d', 5], ['gachette_g', 6], ['gachette_d', 7], ['select', 9], ['start', 12]], STICKS),
    croix_haut: { type: 'h', index: 9, valeur: -1 },
    croix_droite: { type: 'h', index: 9, valeur: -0.43 },
    croix_bas: { type: 'h', index: 9, valeur: 0.14 },
    croix_gauche: { type: 'h', index: 9, valeur: 0.71 }
  };

  const DISPOSITIONS = {
    Xbox: { face_bas: 'A', face_droite: 'B', face_gauche: 'X', face_haut: 'Y', epaule_g: 'LB', epaule_d: 'RB', gachette_g: 'LT', gachette_d: 'RT', start: 'Menu', select: 'Vue' },
    Nintendo: { face_bas: 'B', face_droite: 'A', face_gauche: 'Y', face_haut: 'X', epaule_g: 'L', epaule_d: 'R', gachette_g: 'ZL', gachette_d: 'ZR', start: '+', select: '-' },
    PlayStation: { face_bas: 'Croix', face_droite: 'Rond', face_gauche: 'Carré', face_haut: 'Triangle', epaule_g: 'L1', epaule_d: 'R1', gachette_g: 'L2', gachette_d: 'R2', start: 'Options', select: 'Share' }
  };
  const NOMS_NSW = { face_bas: 'A', face_droite: 'B', face_gauche: 'Y', face_haut: 'X', start: '+', select: '+' };

  function estNsw(identifiant) {
    const bas = String(identifiant).toLowerCase();
    return bas.includes('d620') && bas.includes('19a7');
  }

  function disposition(identifiant) {
    const bas = String(identifiant).toLowerCase();
    if (bas.includes('xbox') || bas.includes('xinput')) return 'Xbox';
    if (['playstation', 'dualsense', 'dualshock', 'ps4', 'ps5', 'sony', '054c'].some(m => bas.includes(m))) return 'PlayStation';
    if (['nintendo', 'switch', 'nsw', 'joy-con', 'pro controller', 'd620', '057e'].some(m => bas.includes(m))) return 'Nintendo';
    return 'Xbox';
  }

  function noms(identifiant) {
    const base = DISPOSITIONS[disposition(identifiant)];
    return estNsw(identifiant) ? { ...base, ...NOMS_NSW } : base;
  }

  // Profil appris d'abord, puis mapping standard, puis PowerA NSW ; sinon la manette est a apprendre.
  function controles(manette, profils) {
    const [origine, base] = manette.mapping === 'standard' ? ['standard', STANDARD]
      : estNsw(manette.id) ? ['nsw', NSW] : ['inconnue', {}];
    const appris = profils?.[manette.id];
    if (!appris) return { origine, table: base };
    // Une consigne passee garde le reglage par defaut, sauf si son bouton a ete attribue ailleurs.
    const pris = new Set(Object.values(appris).map(cle));
    const reste = Object.entries(base).filter(([role, c]) => !appris[role] && !pris.has(cle(c)));
    return { origine: 'profil', table: { ...Object.fromEntries(reste), ...appris } };
  }

  const zoneMorte = valeur => Math.abs(valeur) < ZONE_MORTE ? 0 : valeur;
  const appuye = b => Boolean(b && (b.pressed || b.value > SEUIL_GACHETTE));

  function valeurDe(manette, controle) {
    if (!controle) return 0;
    if (controle.type === 'b') return appuye(manette.buttons[controle.index]) ? 1 : 0;
    const lue = manette.axes[controle.index];
    if (lue === undefined) return 0;
    if (controle.type === 'h') return Math.abs(lue - controle.valeur) < 0.1 ? 1 : 0;
    const repos = controle.repos || 0;
    const sens = controle.sens || 1;
    return Math.max(-1, Math.min(1, (lue - repos) * sens / Math.max(0.1, 1 - repos * sens)));
  }

  function lire(manette, tableBoutons) {
    const v = role => valeurDe(manette, tableBoutons[role]);
    const roles = new Set(EMPLACEMENTS.map(e => e[0]).filter(r => !r.startsWith('stick') && v(r) > SEUIL_GACHETTE));
    return {
      roles,
      gx: zoneMorte(v('stick_g_droite')), gy: zoneMorte(v('stick_g_bas')),
      dx: zoneMorte(v('stick_d_droite')), dy: zoneMorte(v('stick_d_bas'))
    };
  }

  function direction(etat) {
    for (const [role, sens] of [['croix_haut', 'haut'], ['croix_bas', 'bas'], ['croix_gauche', 'gauche'], ['croix_droite', 'droite']]) {
      if (etat.roles.has(role)) return sens;
    }
    if (Math.max(Math.abs(etat.gx), Math.abs(etat.gy)) < SEUIL_DIRECTION) return '';
    if (Math.abs(etat.gx) > Math.abs(etat.gy)) return etat.gx > 0 ? 'droite' : 'gauche';
    return etat.gy > 0 ? 'bas' : 'haut';
  }

  // Un appui deplace aussitot, puis apres un delai se repete tant qu'il est maintenu.
  function repetition(memoire, sens, instant) {
    if (!sens) return { memoire: { sens: '', prochain: 0 }, agir: false };
    if (sens !== memoire.sens) return { memoire: { sens, prochain: instant + DELAI_REPETITION }, agir: true };
    if (instant >= memoire.prochain) return { memoire: { sens, prochain: instant + PAS_REPETITION }, agir: true };
    return { memoire, agir: false };
  }

  // Rectangles {left, top, right, bottom}. Renvoie l'indice le plus proche dans la direction, ou -1.
  function plusProche(depart, candidats, sens) {
    const horizontal = sens === 'gauche' || sens === 'droite';
    const signe = sens === 'droite' || sens === 'bas' ? 1 : -1;
    const [debut, fin, travers, traversFin] = horizontal ? ['left', 'right', 'top', 'bottom'] : ['top', 'bottom', 'left', 'right'];
    const centre = (r, a, b) => (r[a] + r[b]) / 2;
    let choisi = -1;
    let meilleur = Infinity;
    candidats.forEach((r, i) => {
      const avance = (centre(r, debut, fin) - centre(depart, debut, fin)) * signe;
      if (avance <= 1) return;
      const bord = Math.max(0, signe > 0 ? r[debut] - depart[fin] : depart[debut] - r[fin]);
      const ecart = Math.max(0, r[travers] - depart[traversFin], depart[travers] - r[traversFin]);
      const score = bord + avance * 0.1 + ecart * 3 + Math.abs(centre(r, travers, traversFin) - centre(depart, travers, traversFin)) * 0.2;
      if (score < meilleur) { meilleur = score; choisi = i; }
    });
    return choisi;
  }

  const instantane = manette => ({ boutons: manette.buttons.map(appuye), axes: [...manette.axes] });

  // Apprentissage : une consigne a la fois. L'etat de repos n'est releve qu'une fois tous les boutons
  // relaches, sinon le bouton qui a ouvert l'ecran ne pourrait jamais etre appris.
  function demarrerApprentissage() {
    return { etape: 0, controles: {}, repos: null, attendre: false };
  }

  const cle = c => `${c.type}${c.index}${c.type === 'a' ? c.sens : c.type === 'h' ? c.valeur.toFixed(2) : ''}`;

  function detecter(manette, repos, pris) {
    for (let index = 0; index < manette.buttons.length; index++) {
      const c = { type: 'b', index };
      if (appuye(manette.buttons[index]) && !repos.boutons[index] && !pris.has(cle(c))) return c;
    }
    for (let index = 0; index < manette.axes.length; index++) {
      const depart = repos.axes[index] ?? 0;
      const lue = manette.axes[index];
      if (Math.abs(lue - depart) < SEUIL_APPRIS) continue;
      const c = Math.abs(depart) > REPOS_CROIX
        ? { type: 'h', index, valeur: Math.round(lue * 100) / 100 }
        : { type: 'a', index, sens: lue > depart ? 1 : -1, repos: Math.abs(depart) > 0.5 ? Math.sign(depart) : 0 };
      if (Math.abs(lue) <= 1.05 && !pris.has(cle(c))) return c;
    }
    return null;
  }

  const auRepos = (manette, repos) => manette.buttons.every((b, i) => !appuye(b) || repos.boutons[i])
    && manette.axes.every((a, i) => Math.abs(a - (repos.axes[i] ?? 0)) < 0.35);

  const passer = a => ({ ...a, etape: a.etape + 1, attendre: Boolean(a.repos) });
  const termine = a => a.etape >= EMPLACEMENTS.length;

  function apprendre(a, manette) {
    if (termine(a)) return a;
    if (!a.repos) return manette.buttons.some(appuye) ? a : { ...a, repos: instantane(manette) };
    if (a.attendre) return auRepos(manette, a.repos) ? { ...a, attendre: false } : a;
    const trouve = detecter(manette, a.repos, new Set(Object.values(a.controles).map(cle)));
    if (!trouve) return a;
    return passer({ ...a, controles: { ...a.controles, [EMPLACEMENTS[a.etape][0]]: trouve } });
  }

  return {
    EMPLACEMENTS, STANDARD, NSW, DISPOSITIONS, ZONE_MORTE, DELAI_REPETITION, PAS_REPETITION,
    estNsw, disposition, noms, controles, zoneMorte, lire, direction, repetition, plusProche,
    demarrerApprentissage, apprendre, passer, termine
  };
})();

if (typeof module !== 'undefined') module.exports = Manette;
