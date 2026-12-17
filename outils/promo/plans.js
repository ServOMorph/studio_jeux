const B = 12, H = 6, Q = 3;
const img = (src, images, extra) => Object.assign({ src: src + '.jpg', images, secousse: 26 }, extra || {});
const noir = (images, mots, extra) => Object.assign({ images, fondUni: '#05060a', mots, flash: .5 }, extra || {});
const mot = (x, extra) => Object.assign({ x }, extra || {});
const rafale = noms => noms.map((n, i) => img(n, Q, { flash: .35, rvb: 18, zoom: [1.15, 1.3], rot: i % 2 ? 3 : -3 }));
const agent = (nom, fichier, couleur, de) => ({
  src: 'app_jeux.jpg', mode: 'carte', images: 18, secousse: 30, teinte: 'rgba(20,30,70,.55)', flashCouleur: couleur,
  decoupes: [{ src: fichier + '.png', de, x: 40, y: 330, l: 1000, h: 1250 }],
  mots: [mot(nom, { y: 1520, t: 250, c: 'or', r: -3 })],
});

const PLANS = [
  // 1. Accroche
  noir(B, [mot('TU\nJOUES.', { t: 300, y: 620 })]),
  ...rafale(['nc_fps_rouge_02', 'cd_biome4', 'nc_explosion_04', 'jeu_ponganoid_v6']),
  noir(B, [mot('TU\nCODES.', { t: 300, y: 620, c: 'cyan' })]),
  ...rafale(['nc_fps_titan_03', 'cd_hub', 'nc_horde_02', 'cd_biome3']),
  // 2. Promesse et logo
  noir(H, [mot('ALORS', { t: 330, y: 760 })]),
  noir(H, [mot('CRÉE', { t: 400, y: 720, c: 'rouge' })], { inverse: true }),
  img('nc_explosion_04', B, { mots: [mot('TON\nJEU.', { t: 380, y: 560, c: 'or' })], vitesse: .5, eclairs: 5, rvb: 22 }),
  { images: 2 * B, fondUni: 'radial-gradient(circle at 50% 42%, #1d2f6f 0%, #070b1c 70%)', secousse: 40, eclairs: 7, cadre: true,
    decoupes: [{ src: 'logo.png', de: 'haut', x: 60, y: 480, l: 960, h: 420 }],
    bandes: [{ x: 'LE STUDIO DE JEUX', y: 1010, a: 4 }, { x: 'PILOTÉ PAR DES AGENTS IA', y: 1140, a: 9, c: 'noir', sens: -1, t: 68 }] },
  // 3. Nuit Cendrée
  img('nc_lune_01', B, { mots: [mot('NUIT\nCENDRÉE', { t: 250, y: 660, c: 'rouge' })], zoom: [1.0, 1.2] }),
  img('nc_fps_02', H),
  img('nc_fps_rouge_02', H, { mots: [mot('HORDES', { t: 300 })] }),
  img('nc_horde_03', H, { rot: 4 }),
  img('nc_fps_titan_01', H, { mots: [mot('BOSS', { t: 420, c: 'or' })] }),
  img('nc_titan_02', H, { rot: -4 }),
  img('nc_explosion_02', Q, { flash: 1 }),
  img('nc_explosion_04', 9, { mots: [mot('BOOM', { t: 440, c: 'or' })], inverse: true, vitesse: .7, secousse: 60 }),
  img('nc_bestiaire_02', B, { mode: 'carte', bandes: [{ x: 'FPS · SURVIE · 2 JOUEURS', y: 1420, t: 70 }], pan: 60 }),
  img('nc_frappe_01', H),
  img('nc_rouge_lune_01', H, { rot: 3 }),
  img('nc_reliques_01', H),
  img('nc_neige_01', H, { rot: -3 }),
  img('nc_fps_titan_03', H, { vitesse: .4 }),
  // 4. CoreDive et les autres jeux
  img('cd_titre', B, { mode: 'carte', bandes: [{ x: 'COREDIVE 3D', y: 1420, t: 96 }], flashCouleur: '#38e8ff' }),
  img('cd_biome1', H),
  img('cd_biome1_boss', H, { mots: [mot('4 BIOMES', { t: 250, c: 'cyan' })] }),
  img('cd_biome3', H, { rot: 3 }),
  img('cd_biome3_boss', H),
  img('cd_biome4', H, { mots: [mot('4 BOSS', { t: 300, c: 'rouge' })] }),
  img('cd_biome4_boss', H, { rot: -3 }),
  img('cd_hub', B, { mots: [mot('ROGUELITE', { t: 230, c: 'or' })], vitesse: .35 }),
  img('cd_miroir', H),
  img('cd_voile', H, { rot: 4 }),
  img('jeu_ponganoid_v6', H, { mode: 'carte', mots: [mot('ARCADE', { t: 250, y: 1330 })], rot: -5 }),
  img('jeu_nino_2d', H, { mode: 'carte', mots: [mot('2D', { t: 420, y: 1300, c: 'cyan' })], rot: 5 }),
  img('jeu_pixelart', H, { mode: 'carte', mots: [mot('PIXEL', { t: 300, y: 1320, c: 'or' })], rot: -5 }),
  img('jeu_jeux_2d_auto', H, { mode: 'carte', mots: [mot('3D', { t: 420, y: 1300, c: 'rouge' })], rot: 5 }),
  // 5. Les agents
  noir(H, [mot('QUI', { t: 400 })]),
  noir(H, [mot('CODE', { t: 400, c: 'cyan' })]),
  noir(B, [mot('TOUT\nÇA ?', { t: 380, y: 560, c: 'or' })], { inverse: true }),
  agent('DESIGN', 'dec_design', '#ff4fd8', 'gauche'),
  agent('CODE', 'dec_code', '#38e8ff', 'droite'),
  agent('TESTS', 'dec_tests', '#7dff5a', 'gauche'),
  agent('DOC', 'dec_doc', '#ffc531', 'droite'),
  { src: 'app_jeux.jpg', mode: 'carte', images: 2 * B, secousse: 40, teinte: 'rgba(20,30,70,.6)', eclairs: 4,
    decoupes: [
      { src: 'dec_design.png', de: 'gauche', x: -60, y: 300, l: 560, h: 720 }, { src: 'dec_code.png', de: 'droite', x: 560, y: 300, l: 560, h: 720, a: 2 },
      { src: 'dec_tests.png', de: 'gauche', x: -60, y: 930, l: 560, h: 720, a: 4 }, { src: 'dec_doc.png', de: 'droite', x: 560, y: 930, l: 560, h: 720, a: 6 }],
    bandes: [{ x: "UNE ÉQUIPE D'AGENTS IA", y: 1680, a: 8, t: 80 }] },
  { src: 'nc_lune_01.jpg', images: 2 * B, secousse: 40, teinte: 'rgba(120,20,30,.5)', vitesse: .4,
    decoupes: [{ src: 'dec_dev.png', de: 'bas', x: 40, y: 560, l: 1000, h: 1360 }],
    mots: [mot('TOI', { t: 420, y: 150, c: 'or' }), mot('AUX COMMANDES', { t: 150, y: 520, a: 6 })] },
  // 6. Le produit
  img('app_jeux', 18, { mode: 'carte', mots: [mot('8 JEUX', { t: 330, y: 1300, c: 'or' })], bandes: [{ x: 'UN SEUL STUDIO', y: 400, t: 84, c: 'noir' }] }),
  img('app_fiche', 18, { mode: 'carte', mots: [mot('LANCE.', { t: 360, y: 1300 })], rot: 4 }),
  img('nc_fps_rouge_02', 18, { mots: [mot('TESTE.', { t: 360, y: 620, c: 'rouge' })], bandes: [{ x: '162 TESTS AUTOMATIQUES', y: 1180, a: 5, t: 70 }], vitesse: .4 }),
  img('app_assets', 18, { mode: 'carte', mots: [mot('ASSETS', { t: 330, y: 1300, c: 'cyan' })], rot: -5 }),
  img('app_jeux', 18, { x: 100, zoom: [1.6, 1.75], rvb: 4, mots: [mot('CHAT IA', { t: 320, y: 1380, c: 'or' })] }),
  { images: 18, fondUni: 'radial-gradient(circle at 50% 45%, #5a1020 0%, #07060a 70%)', secousse: 40, eclairs: 3,
    decoupes: [{ src: 'dec_manette.png', de: 'haut', x: 40, y: 380, l: 1000, h: 900 }], mots: [mot('MANETTE', { t: 300, y: 1340 })] },
  img('app_orchestrateur', 18, { mode: 'carte', mots: [mot('TOUT VOIR', { t: 260, y: 1320, c: 'cyan' })], rot: 4 }),
  noir(18, [mot('TOUT\nPILOTER', { t: 330, y: 600, c: 'or' })], { inverse: true, vitesse: .5 }),
  // 7. Montée
  noir(B, [mot('IDÉE', { t: 460 })]),
  ...rafale(['nc_bestiaire_05', 'cd_biome1', 'nc_orage_01', 'jeu_nino_2d', 'nc_titan_02', 'cd_miroir', 'nc_brume_02', 'cd_biome3_boss']),
  noir(B, [mot('PROTO', { t: 440, c: 'cyan' })], { inverse: true }),
  ...rafale(['nc_fps_02', 'cd_biome4_boss', 'jeu_pixelart', 'nc_horde_02', 'cd_voile', 'nc_explosion_02', 'jeu_ponganoid_v6', 'nc_fps_titan_01']),
  img('nc_explosion_04', 2 * B, { mots: [mot('JEU.', { t: 620, y: 600, c: 'or' })], vitesse: .8, eclairs: 8, secousse: 70, inverse: true, rvb: 26 }),
  // 8. Fin
  { images: 8 * B, fondUni: 'radial-gradient(circle at 50% 38%, #24388a 0%, #05060f 72%)', secousse: 50, eclairs: 9, cadre: true,
    decoupes: [{ src: 'logo.png', de: 'haut', x: 40, y: 300, l: 1000, h: 440 }, { src: 'dec_guitare.png', de: 'bas', x: 190, y: 1090, l: 700, h: 800, a: 10, r: -8 }],
    mots: [mot('CRÉE\nTON JEU.', { t: 250, y: 760, c: 'or', a: 6, tremble: 3 })],
    bandes: [{ x: 'STUDIO DE JEUX · AGENTS IA', y: 1270, a: 14, c: 'noir', t: 62, sens: -1, r: -3 }] },
];
