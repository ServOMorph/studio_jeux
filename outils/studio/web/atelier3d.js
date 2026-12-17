// Visionneuse glTF 2.0 ecrite pour le studio (WebGL2, sans bibliotheque) : maillages, textures de base,
// couleurs de sommets, hierarchie, squelettes et animations.
const Atelier3D = (() => {
  const TAILLES = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
  const TYPES = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
  const MAXIMA = { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 };

  // Matrices 4x4 en colonnes.
  const identite = () => new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
  function produit(a, b) {
    const r = new Float32Array(16);
    for (let c = 0; c < 4; c++) for (let l = 0; l < 4; l++) r[c * 4 + l] = a[l] * b[c * 4] + a[4 + l] * b[c * 4 + 1] + a[8 + l] * b[c * 4 + 2] + a[12 + l] * b[c * 4 + 3];
    return r;
  }
  function composer(t, q, s) {
    const [x, y, z, w] = q;
    return new Float32Array([
      (1 - 2 * (y * y + z * z)) * s[0], 2 * (x * y + z * w) * s[0], 2 * (x * z - y * w) * s[0], 0,
      2 * (x * y - z * w) * s[1], (1 - 2 * (x * x + z * z)) * s[1], 2 * (y * z + x * w) * s[1], 0,
      2 * (x * z + y * w) * s[2], 2 * (y * z - x * w) * s[2], (1 - 2 * (x * x + y * y)) * s[2], 0,
      t[0], t[1], t[2], 1]);
  }
  const translation = (x, y, z) => composer([x, y, z], [0, 0, 0, 1], [1, 1, 1]);
  function rotation(axe, degres) {
    const a = degres * Math.PI / 360;
    const q = [0, 0, 0, Math.cos(a)];
    q[axe] = Math.sin(a);
    return composer([0, 0, 0], q, [1, 1, 1]);
  }
  function perspective(angle, ratio, pres, loin) {
    const f = 1 / Math.tan(angle / 2);
    return new Float32Array([f / ratio, 0, 0, 0, 0, f, 0, 0, 0, 0, (loin + pres) / (pres - loin), -1, 0, 0, 2 * loin * pres / (pres - loin), 0]);
  }
  const point = (m, p) => [0, 1, 2].map(i => m[i] * p[0] + m[4 + i] * p[1] + m[8 + i] * p[2] + m[12 + i]);

  async function lireOctets(url) {
    const reponse = await fetch(url);
    if (!reponse.ok) throw new Error('Fichier du modèle indisponible.');
    return reponse.arrayBuffer();
  }

  // url : fichier .glb ou .gltf ; dependance(uri) : adresse d'un fichier annexe d'un .gltf.
  async function charger(url, dependance) {
    let octets = await lireOctets(url);
    let binaire = null;
    let json;
    const vue = new DataView(octets);
    if (octets.byteLength > 20 && vue.getUint32(0, true) === 0x46546c67) {
      let position = 12;
      while (position + 8 <= octets.byteLength) {
        const longueur = vue.getUint32(position, true);
        const type = vue.getUint32(position + 4, true);
        const bloc = octets.slice(position + 8, position + 8 + longueur);
        if (type === 0x4e4f534a) json = JSON.parse(new TextDecoder().decode(bloc));
        else if (type === 0x004e4942) binaire = bloc;
        position += 8 + longueur;
      }
    } else json = JSON.parse(new TextDecoder().decode(octets));
    if (!json?.asset) throw new Error('Modèle glTF illisible.');
    const inconnue = (json.extensionsRequired || []).find(e => !['KHR_texture_transform', 'KHR_materials_emissive_strength'].includes(e));
    if (inconnue) throw new Error(`Extension non prise en charge : ${inconnue}.`);
    const adresse = uri => uri.startsWith('data:') ? uri : dependance(uri);
    const tampons = await Promise.all((json.buffers || []).map(b => b.uri ? lireOctets(adresse(b.uri)) : binaire));
    const images = await Promise.all((json.images || []).map(async image => {
      try {
        let blob;
        if (image.uri) blob = new Blob([await lireOctets(adresse(image.uri))]);
        else {
          const v = json.bufferViews[image.bufferView];
          blob = new Blob([new Uint8Array(tampons[v.buffer], v.byteOffset || 0, v.byteLength)], { type: image.mimeType });
        }
        return await createImageBitmap(blob, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
      } catch (erreur) {
        return null;
      }
    }));
    return preparer(json, tampons, images);
  }

  function preparer(json, tampons, images) {
    function accesseur(i) {
      const a = json.accessors[i];
      const n = TAILLES[a.type];
      const Type = TYPES[a.componentType];
      const sortie = new Float32Array(a.count * n);
      if (a.bufferView === undefined) return { n, valeurs: sortie };
      const v = json.bufferViews[a.bufferView];
      const octets = Type.BYTES_PER_ELEMENT;
      const pas = v.byteStride || n * octets;
      const debut = (v.byteOffset || 0) + (a.byteOffset || 0);
      const donnees = new DataView(tampons[v.buffer]);
      const lire = { 5120: 'getInt8', 5121: 'getUint8', 5122: 'getInt16', 5123: 'getUint16', 5125: 'getUint32', 5126: 'getFloat32' }[a.componentType];
      const diviseur = a.normalized ? MAXIMA[a.componentType] : 1;
      for (let e = 0; e < a.count; e++) for (let c = 0; c < n; c++) sortie[e * n + c] = donnees[lire](debut + e * pas + c * octets, true) / diviseur;
      return { n, valeurs: sortie };
    }

    const noeuds = (json.nodes || []).map(n => ({
      enfants: n.children || [], maillage: n.mesh, peau: n.skin, matrice: n.matrix ? new Float32Array(n.matrix) : null,
      t: n.translation || [0, 0, 0], r: n.rotation || [0, 0, 0, 1], s: n.scale || [1, 1, 1]
    }));
    const enfants = new Set(noeuds.flatMap(n => n.enfants));
    const racines = json.scenes?.[json.scene || 0]?.nodes || noeuds.map((_, i) => i).filter(i => !enfants.has(i));
    const maillages = (json.meshes || []).map(m => m.primitives.filter(p => (p.mode ?? 4) === 4 && p.attributes.POSITION !== undefined).map(p => {
      const attributs = {};
      for (const [nom, i] of Object.entries(p.attributes)) if (['POSITION', 'NORMAL', 'TEXCOORD_0', 'COLOR_0', 'JOINTS_0', 'WEIGHTS_0'].includes(nom)) attributs[nom] = accesseur(i);
      const indices = p.indices === undefined ? null : new Uint32Array(accesseur(p.indices).valeurs);
      const matiere = json.materials?.[p.material] || {};
      const pbr = matiere.pbrMetallicRoughness || {};
      const texture = pbr.baseColorTexture;
      const source = texture ? images[json.textures[texture.index].source] : null;
      const transforme = texture?.extensions?.KHR_texture_transform;
      const force = matiere.extensions?.KHR_materials_emissive_strength?.emissiveStrength ?? 1;
      return {
        attributs, indices, image: source, couleur: pbr.baseColorFactor || [1, 1, 1, 1],
        emission: (matiere.emissiveFactor || [0, 0, 0]).map(v => v * Math.min(force, 3)),
        coupure: matiere.alphaMode === 'MASK' ? matiere.alphaCutoff ?? 0.5 : 0, fondu: matiere.alphaMode === 'BLEND',
        uv: [...(transforme?.offset || [0, 0]), ...(transforme?.scale || [1, 1])]
      };
    }));
    const peaux = (json.skins || []).map(p => ({
      joints: p.joints,
      inverses: p.inverseBindMatrices === undefined ? null : accesseur(p.inverseBindMatrices).valeurs
    }));
    const animations = (json.animations || []).map((a, i) => {
      const pistes = a.channels.filter(c => c.target.node !== undefined && ['translation', 'rotation', 'scale'].includes(c.target.path)).map(c => {
        const s = a.samplers[c.sampler];
        return { noeud: c.target.node, cible: c.target.path[0], temps: accesseur(s.input).valeurs, valeurs: accesseur(s.output).valeurs, mode: s.interpolation || 'LINEAR' };
      });
      return { nom: a.name || `Animation ${i + 1}`, pistes, duree: Math.max(0, ...pistes.map(p => p.temps[p.temps.length - 1])) };
    });
    const modele = { noeuds, racines, maillages, peaux, animations };
    modele.boite = mesurer(modele);
    return modele;
  }

  function echantillon(piste, t) {
    const { temps, valeurs, mode, cible } = piste;
    const n = cible === 'r' ? 4 : 3;
    const groupes = mode === 'CUBICSPLINE' ? 3 : 1;
    const lire = k => Array.from(valeurs.subarray((k * groupes + (groupes === 3 ? 1 : 0)) * n, (k * groupes + (groupes === 3 ? 1 : 0)) * n + n));
    let j = 0;
    while (j < temps.length - 1 && temps[j + 1] <= t) j++;
    if (j === temps.length - 1 || t <= temps[j] || mode === 'STEP') return lire(j);
    const f = (t - temps[j]) / (temps[j + 1] - temps[j]);
    const a = lire(j);
    let b = lire(j + 1);
    if (n === 4 && a.reduce((s, v, i) => s + v * b[i], 0) < 0) b = b.map(v => -v);
    const r = a.map((v, i) => v + (b[i] - v) * f);
    if (n === 4) { const l = Math.hypot(...r); return r.map(v => v / l); }
    return r;
  }

  // Matrices monde de chaque noeud a l'instant t de l'animation choisie.
  function poser(modele, animation, t) {
    const poses = modele.noeuds.map(n => ({ t: n.t, r: n.r, s: n.s, matrice: n.matrice }));
    if (animation) for (const piste of animation.pistes) {
      poses[piste.noeud][piste.cible] = echantillon(piste, t);
      poses[piste.noeud].matrice = null;
    }
    const monde = [];
    const descendre = (i, parent) => {
      const p = poses[i];
      monde[i] = produit(parent, p.matrice || composer(p.t, p.r, p.s));
      modele.noeuds[i].enfants.forEach(e => descendre(e, monde[i]));
    };
    modele.racines.forEach(i => descendre(i, identite()));
    return monde;
  }

  const jointures = (modele, monde, peau) => modele.peaux[peau].joints.map((j, k) => {
    const inverses = modele.peaux[peau].inverses;
    return produit(monde[j] || identite(), inverses ? inverses.subarray(k * 16, k * 16 + 16) : identite());
  });

  function mesurer(modele) {
    const min = [Infinity, Infinity, Infinity];
    const max = [-Infinity, -Infinity, -Infinity];
    const monde = poser(modele, null, 0);
    modele.noeuds.forEach((noeud, i) => {
      if (noeud.maillage === undefined || !monde[i]) return;
      const os = noeud.peau === undefined ? null : jointures(modele, monde, noeud.peau);
      for (const primitive of modele.maillages[noeud.maillage]) {
        const { POSITION, JOINTS_0, WEIGHTS_0 } = primitive.attributs;
        for (let v = 0; v < POSITION.valeurs.length / 3; v++) {
          const p = POSITION.valeurs.subarray(v * 3, v * 3 + 3);
          let q;
          if (os && JOINTS_0 && WEIGHTS_0) {
            q = [0, 0, 0];
            for (let k = 0; k < 4; k++) {
              const poids = WEIGHTS_0.valeurs[v * 4 + k];
              if (poids) point(os[JOINTS_0.valeurs[v * 4 + k]], p).forEach((c, a) => { q[a] += c * poids; });
            }
          } else q = point(monde[i], p);
          for (let a = 0; a < 3; a++) { min[a] = Math.min(min[a], q[a]); max[a] = Math.max(max[a], q[a]); }
        }
      }
    });
    if (!Number.isFinite(min[0])) throw new Error('Aucune géométrie à afficher dans ce fichier.');
    return { min, max };
  }

  const SOMMETS = `#version 300 es
  layout(location=0) in vec3 position; layout(location=1) in vec3 normale; layout(location=2) in vec2 uv;
  layout(location=3) in vec4 couleur; layout(location=4) in vec4 joints; layout(location=5) in vec4 poids;
  uniform mat4 projection, modele, noeud; uniform bool peau; uniform sampler2D os; uniform vec4 transforme;
  out vec3 vNormale; out vec3 vPosition; out vec2 vUv; out vec4 vCouleur;
  mat4 osDe(float j) { int y = int(j); return mat4(texelFetch(os, ivec2(0, y), 0), texelFetch(os, ivec2(1, y), 0), texelFetch(os, ivec2(2, y), 0), texelFetch(os, ivec2(3, y), 0)); }
  void main() {
    mat4 m = noeud;
    if (peau) m = poids.x * osDe(joints.x) + poids.y * osDe(joints.y) + poids.z * osDe(joints.z) + poids.w * osDe(joints.w);
    mat4 total = modele * m;
    vec4 p = total * vec4(position, 1.0);
    vPosition = p.xyz; vNormale = mat3(total) * normale; vUv = uv * transforme.zw + transforme.xy; vCouleur = couleur;
    gl_Position = projection * p;
  }`;
  const FRAGMENTS = `#version 300 es
  precision highp float;
  in vec3 vNormale; in vec3 vPosition; in vec2 vUv; in vec4 vCouleur;
  uniform vec4 base; uniform vec3 emission, teinte; uniform sampler2D image; uniform bool avecNormale, uni;
  uniform float coupure; out vec4 sortie;
  void main() {
    if (uni) { sortie = base; return; }
    vec4 c = base * vCouleur * texture(image, vUv);
    if (c.a < coupure) discard;
    vec3 n = avecNormale ? normalize(vNormale) : normalize(cross(dFdx(vPosition), dFdy(vPosition)));
    if (!gl_FrontFacing && avecNormale) n = -n;
    float jour = 0.45 + 0.35 * (n.y * 0.5 + 0.5) + 0.8 * max(dot(n, normalize(vec3(0.5, 0.7, 0.6))), 0.0);
    vec3 r = c.rgb * teinte * jour + emission * teinte;
    sortie = vec4(pow(r, vec3(1.0 / 2.2)), c.a);
  }`;

  const lineaire = hex => [1, 3, 5].map(i => Math.pow(parseInt(hex.slice(i, i + 2), 16) / 255, 2.2));

  class Vue {
    constructor(toile) {
      this.toile = toile;
      const gl = this.gl = toile.getContext('webgl2', { antialias: true, preserveDrawingBuffer: true });
      if (!gl) throw new Error('Ce navigateur ne permet pas l\'affichage 3D (WebGL2).');
      const programme = gl.createProgram();
      for (const [type, source] of [[gl.VERTEX_SHADER, SOMMETS], [gl.FRAGMENT_SHADER, FRAGMENTS]]) {
        const s = gl.createShader(type);
        gl.shaderSource(s, source);
        gl.compileShader(s);
        gl.attachShader(programme, s);
      }
      gl.linkProgram(programme);
      if (!gl.getProgramParameter(programme, gl.LINK_STATUS)) throw new Error('Affichage 3D impossible sur ce navigateur.');
      gl.useProgram(programme);
      this.u = {};
      for (const nom of ['projection', 'modele', 'noeud', 'peau', 'os', 'transforme', 'base', 'emission', 'teinte', 'image', 'avecNormale', 'uni', 'coupure']) this.u[nom] = gl.getUniformLocation(programme, nom);
      this.blanc = this.texture(null);
      this.os = gl.createTexture();
      this.liberables = [];
      this.modele = null;
    }

    texture(image) {
      const gl = this.gl;
      const t = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, t);
      if (image) {
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.SRGB8_ALPHA8, gl.RGBA, gl.UNSIGNED_BYTE, image);
        gl.generateMipmap(gl.TEXTURE_2D);
      } else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([255, 255, 255, 255]));
      return t;
    }

    montrer(modele) {
      const gl = this.gl;
      this.liberables.splice(0).forEach(f => f());
      this.modele = modele;
      const textures = new Map();
      this.lots = modele.maillages.map(maillage => maillage.map(p => {
        const vao = gl.createVertexArray();
        gl.bindVertexArray(vao);
        ['POSITION', 'NORMAL', 'TEXCOORD_0', 'COLOR_0', 'JOINTS_0', 'WEIGHTS_0'].forEach((nom, rang) => {
          const a = p.attributs[nom];
          if (!a) return;
          const tampon = gl.createBuffer();
          gl.bindBuffer(gl.ARRAY_BUFFER, tampon);
          gl.bufferData(gl.ARRAY_BUFFER, a.valeurs, gl.STATIC_DRAW);
          gl.enableVertexAttribArray(rang);
          gl.vertexAttribPointer(rang, a.n, gl.FLOAT, false, 0, 0);
          this.liberables.push(() => gl.deleteBuffer(tampon));
        });
        if (p.indices) {
          const tampon = gl.createBuffer();
          gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, tampon);
          gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, p.indices, gl.STATIC_DRAW);
          this.liberables.push(() => gl.deleteBuffer(tampon));
        }
        if (p.image && !textures.has(p.image)) {
          const t = this.texture(p.image);
          textures.set(p.image, t);
          this.liberables.push(() => gl.deleteTexture(t));
        }
        this.liberables.push(() => gl.deleteVertexArray(vao));
        return { vao, p, texture: textures.get(p.image) || this.blanc };
      }));
      gl.bindVertexArray(null);
      if (!this.grille) this.grille = this.quadrillage();
    }

    quadrillage() {
      const gl = this.gl;
      const points = [];
      for (let i = -5; i <= 5; i++) points.push(i, 0, -5, i, 0, 5, -5, 0, i, 5, 0, i);
      const vao = gl.createVertexArray();
      gl.bindVertexArray(vao);
      const tampon = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, tampon);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(points), gl.STATIC_DRAW);
      gl.enableVertexAttribArray(0);
      gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
      gl.bindVertexArray(null);
      return { vao, nombre: points.length / 3 };
    }

    // r : reglage de la variante ; camera : { azimut, elevation, zoom } ; t : temps d'animation.
    dessiner(r, camera, t = 0, sol = true) {
      const gl = this.gl;
      const { modele, toile } = this;
      if (!modele) return;
      const densite = window.devicePixelRatio || 1;
      const largeur = Math.max(1, Math.round((toile.clientWidth || toile.width) * densite));
      const hauteur = Math.max(1, Math.round((toile.clientHeight || toile.height) * densite));
      if (toile.width !== largeur || toile.height !== hauteur) { toile.width = largeur; toile.height = hauteur; }
      gl.viewport(0, 0, largeur, hauteur);
      gl.clearColor(0.09, 0.14, 0.23, 1);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.enable(gl.DEPTH_TEST);
      const animation = modele.animations.find(a => a.nom === r.animation) || null;
      const monde = poser(modele, animation, animation?.duree ? t % animation.duree : 0);
      const { min, max } = modele.boite;
      const centre = [0, 1, 2].map(i => (min[i] + max[i]) / 2);
      const rayon = Math.hypot(max[0] - min[0], max[1] - min[1], max[2] - min[2]) / 2 || 1;
      // Le cadrage suit la taille d'origine : un changement d'echelle reste visible.
      const distance = rayon / Math.sin(Math.PI / 10) / Math.min(1, largeur / hauteur) / camera.zoom;
      const hauteurVisee = (max[1] - min[1]) / 2;
      const vue = [translation(0, 0, -distance), rotation(0, camera.elevation), rotation(1, camera.azimut), translation(0, -hauteurVisee, 0)].reduce(produit);
      const projection = produit(perspective(Math.PI / 5, largeur / hauteur, distance / 100, distance * 10 + rayon * 200), vue);
      const place = [translation(0, (max[1] - min[1]) / 2 * r.echelle, 0), rotation(1, r.rotation[1]), rotation(0, r.rotation[0]), rotation(2, r.rotation[2]),
        composer([0, 0, 0], [0, 0, 0, 1], [r.echelle, r.echelle, r.echelle]), translation(-centre[0], -centre[1], -centre[2])].reduce(produit);
      gl.uniformMatrix4fv(this.u.projection, false, projection);
      gl.uniform1i(this.u.image, 0);
      gl.uniform1i(this.u.os, 1);
      gl.vertexAttrib3f(1, 0, 1, 0);
      gl.vertexAttrib4f(3, 1, 1, 1, 1);
      if (sol) {
        const pas = Math.pow(10, Math.round(Math.log10(rayon)));
        gl.uniform1i(this.u.uni, 1);
        gl.uniform1i(this.u.peau, 0);
        gl.uniform4f(this.u.base, 0.45, 0.5, 0.62, 1);
        gl.uniformMatrix4fv(this.u.modele, false, composer([0, 0, 0], [0, 0, 0, 1], [pas / 2, 1, pas / 2]));
        gl.uniformMatrix4fv(this.u.noeud, false, identite());
        gl.bindVertexArray(this.grille.vao);
        gl.drawArrays(gl.LINES, 0, this.grille.nombre);
        this.pas = pas / 2;
      }
      gl.uniform1i(this.u.uni, 0);
      gl.uniform3fv(this.u.teinte, lineaire(r.teinte));
      gl.uniformMatrix4fv(this.u.modele, false, place);
      for (const fondu of [false, true]) {
        if (fondu) { gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); }
        modele.noeuds.forEach((noeud, i) => {
          if (noeud.maillage === undefined || !monde[i]) return;
          const avecPeau = noeud.peau !== undefined;
          if (avecPeau) {
            const matrices = jointures(modele, monde, noeud.peau);
            const donnees = new Float32Array(matrices.length * 16);
            matrices.forEach((m, k) => donnees.set(m, k * 16));
            gl.activeTexture(gl.TEXTURE1);
            gl.bindTexture(gl.TEXTURE_2D, this.os);
            gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, 4, matrices.length, 0, gl.RGBA, gl.FLOAT, donnees);
            gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
            gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
            gl.activeTexture(gl.TEXTURE0);
          }
          gl.uniformMatrix4fv(this.u.noeud, false, monde[i]);
          for (const { vao, p, texture } of this.lots[noeud.maillage]) {
            if (p.fondu !== fondu) continue;
            gl.uniform1i(this.u.peau, avecPeau && p.attributs.JOINTS_0 ? 1 : 0);
            gl.uniform1i(this.u.avecNormale, p.attributs.NORMAL ? 1 : 0);
            gl.uniform4fv(this.u.base, p.couleur);
            gl.uniform3fv(this.u.emission, p.emission);
            gl.uniform4fv(this.u.transforme, p.uv);
            gl.uniform1f(this.u.coupure, p.coupure);
            gl.bindTexture(gl.TEXTURE_2D, texture);
            gl.bindVertexArray(vao);
            if (p.indices) gl.drawElements(gl.TRIANGLES, p.indices.length, gl.UNSIGNED_INT, 0);
            else gl.drawArrays(gl.TRIANGLES, 0, p.attributs.POSITION.valeurs.length / 3);
          }
        });
      }
      gl.depthMask(true);
      gl.disable(gl.BLEND);
      gl.bindVertexArray(null);
    }
  }

  return { charger, Vue };
})();
