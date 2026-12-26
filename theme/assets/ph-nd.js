/* ph-nd.js: PhotoHunt in 3D, on ND.stage (nd-stage.js). Loaded only by the landing page and the live board (PH.load('nd')).

     h = PH.party3d(el, onFind)     the little party room on a cake: five things hide in it. onFind(key) after a tap.
         h.find(key)                the same as a tap (for the plain buttons)   h.blow()  candles out   h.again()
     h = PH.cake3d(el, {flavour, total, lit})   one big cake with the party's real candles.
         h.set({flavour, total, lit, blown})
   Every object is one mesh with vertex colours, so a whole room is about 20 draw calls. Reduced motion: things jump to
   their final place and the picture is redrawn once per change. */
(function () {
  'use strict';
  var PH = window.PH, TAU = Math.PI * 2;
  var FL = {   // sponge, icing, drip, plate edge
    strawberry: ['#FFE2B8', '#FF8FB4', '#FF6FA3'], chocolate: ['#A9714B', '#6A3F2C', '#54301F'], vanilla: ['#FFE9BF', '#FFF6E2', '#FFD98A'],
    mint: ['#8A5A44', '#A9EED3', '#5FCFA6'], blueberry: ['#FFE6C4', '#A9B9FF', '#6F86F2'], lemon: ['#FFF0B8', '#FFE169', '#FFC93C']
  };
  var STRIPE = ['#FF6FA3', '#22B07F', '#4A7BF0', '#F5B700', '#FF8A3D', '#C2255C'];

  /* ---- a small modelling kit: many shapes -> one mesh with vertex colours */
  function Kit(T) {
    var v = new T.Vector3(), n = new T.Vector3(), nm = new T.Matrix3(), e = new T.Euler(), q = new T.Quaternion(), s = new T.Vector3();
    function Bag() { this.p = []; this.n = []; this.c = []; }
    Bag.prototype.add = function (geo, col, x, y, z, rx, ry, rz, sx, sy, sz) {
      var g = geo.index ? geo.toNonIndexed() : geo, P = g.attributes.position, N = g.attributes.normal, c = new T.Color(col);
      var m = new T.Matrix4().compose(v.set(x || 0, y || 0, z || 0), q.setFromEuler(e.set(rx || 0, ry || 0, rz || 0)), s.set(sx || 1, sy || sx || 1, sz || sx || 1));
      nm.getNormalMatrix(m);
      for (var i = 0; i < P.count; i++) {
        v.fromBufferAttribute(P, i).applyMatrix4(m); n.fromBufferAttribute(N, i).applyMatrix3(nm).normalize();
        this.p.push(v.x, v.y, v.z); this.n.push(n.x, n.y, n.z); this.c.push(c.r, c.g, c.b);
      }
      g.dispose(); if (g !== geo) geo.dispose();
      return this;
    };
    Bag.prototype.mesh = function (mat) {
      var g = new T.BufferGeometry();
      g.setAttribute('position', new T.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(this.n, 3)); g.setAttribute('color', new T.Float32BufferAttribute(this.c, 3));
      var m = new T.Mesh(g, mat); m.castShadow = m.receiveShadow = true; return m;
    };
    var K = { bag: function () { return new Bag(); } };
    K.ball = function (r, d) { return new T.SphereGeometry(r, d || 18, Math.round((d || 18) * .7)); };
    K.tube = function (a, b, h, seg) { return new T.CylinderGeometry(a, b, h, seg || 24); };
    K.ring = function (R, r, arc) { return new T.TorusGeometry(R, r, 10, 28, arc || TAU); };
    K.lathe = function (pts, seg) { return new T.LatheGeometry(pts.map(function (p) { return new T.Vector2(p[0], p[1]); }), seg || 36); };
    K.box = function (w, h, d, r) {   // rounded box, centred
      r = Math.min(r == null ? .06 : r, w / 2.01, h / 2.01, d / 2.01);
      var a = w / 2 - r, b = h / 2 - r, sh = new T.Shape(), k = Math.max(.0001, r * .001);
      sh.moveTo(-a, -b - k); sh.lineTo(a, -b - k); sh.lineTo(a + k, -b); sh.lineTo(a + k, b); sh.lineTo(a, b + k); sh.lineTo(-a, b + k); sh.lineTo(-a - k, b); sh.lineTo(-a - k, -b);
      var g = new T.ExtrudeGeometry(sh, { depth: Math.max(.001, d - 2 * r), bevelEnabled: true, bevelThickness: r, bevelSize: r, bevelSegments: 3, curveSegments: 1 });
      g.translate(0, 0, -(d - 2 * r) / 2); return g;
    };
    K.path = function (pts, r, seg) { return new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(function (p) { return new T.Vector3(p[0], p[1], p[2]); })), seg || 24, r, 8); };
    return K;
  }

  /* icing with drips: a lathe whose lower edge runs down unevenly */
  function icing(T, r, h, drip, seed) {
    var seg = 96, rings = 9, g = new T.BufferGeometry(), p = [], idx = [];
    function low(a) { var w = Math.sin(a * 9 + seed) * .5 + Math.sin(a * 5 + seed * 2) * .35 + Math.sin(a * 14 + seed * 3) * .3; return -drip * (.62 + .5 * w); }
    for (var i = 0; i <= seg; i++) {
      var a = i / seg * TAU, c = Math.cos(a), s = Math.sin(a), l = low(a), t = .07 * Math.min(1.3, h * 2 + .6);
      [[0, h], [r * .5, h], [r - .07, h], [r + t * .35, h - .02], [r + t, h - .1], [r + t, (l + h) * .4], [r + t, l + .05], [r + t * .55, l], [r - .05, l + .04]].forEach(function (q) { p.push(q[0] * c, q[1], q[0] * s); });
    }
    for (i = 0; i < seg; i++) for (var j = 0; j < rings - 1; j++) { var A = i * rings + j, B = A + rings; idx.push(A, B, A + 1, B, B + 1, A + 1); }
    g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setIndex(idx); g.computeVertexNormals();
    for (i = 0; i <= seg; i++) for (j = 0; j < 2; j++) g.attributes.normal.setXYZ(i * rings + j, 0, 1, 0);
    // close the seam so the light doesn't show a line
    var N = g.attributes.normal; for (j = 0; j < rings; j++) { N.setXYZ(seg * rings + j, N.getX(j), N.getY(j), N.getZ(j)); }
    return g;
  }

  /* a cake with candles whose flames can be lit one by one. Returns {group, set(lit), blow(), frame(t, dt)} */
  function Cake(T, K, o) {
    var f = FL[o.flavour] || FL.strawberry, r = o.r, h = o.h, n = o.total, G = new T.Group(), b = K.bag();
    b.add(K.lathe([[0, 0], [r * 1.18, 0], [r * 1.42, .05], [r * 1.44, .09], [r * 1.18, .07], [0, .07]], 56), '#FFFFFF');
    b.add(K.lathe([[0, .07], [r - .03, .07], [r, .12], [r, h], [0, h]], 56), f[0]);
    b.add(K.tube(r + .012, r + .012, h * .13, 56), f[2], 0, h * .36, 0);
    b.add(icing(T, r, .09, h * .42, o.seed || 1), f[1], 0, h, 0);
    for (var i = 0; i < 18; i++) { var a = i / 18 * TAU; b.add(K.ball(r * .085, 10), f[2], Math.cos(a) * r * 1.03, .12, Math.sin(a) * r * 1.03); }
    var two = n > 14, R1 = r * .74, spots = [];
    for (i = 0; i < n; i++) {
      var inner = two && i % 3 === 2, k = two ? (inner ? Math.floor(i / 3) / Math.floor(n / 3) : (i - Math.floor(i / 3)) / (n - Math.floor(n / 3))) : i / n;
      var an = k * TAU + Math.PI / 2 + (inner ? .3 : 0), rr = n === 1 ? 0 : inner ? r * .38 : R1;
      spots.push([Math.cos(an) * rr, h + .08, Math.sin(an) * rr]);
    }
    spots.sort(function (p, q) { return p[0] - q[0]; });   // they light from left to right, easy to count
    var cr = Math.min(.055, r * (n > 14 ? .05 : .062)) * (o.fat || 1), ch = o.candle || .46;
    spots.forEach(function (p, i) {
      var c = STRIPE[i % 6];
      b.add(K.tube(cr, cr, ch, 14), '#FFFFFF', p[0], p[1] + ch / 2, p[2]);
      for (var j = 0; j < 4; j++) b.add(K.ring(cr * 1.01, cr * .33), c, p[0], p[1] + ch * (.16 + j * .22), p[2], Math.PI / 2 + .32, 0, 0);
      b.add(K.tube(.009, .009, .07, 6), '#3A1E2A', p[0], p[1] + ch + .03, p[2]);
    });
    for (i = 0; i < 34; i++) { var x = ((i * 137.5) % 360) / 360 * TAU, d = r * (.12 + .5 * ((i * 61) % 100) / 100); b.add(K.box(.07, .022, .022, .01), STRIPE[i % 5], Math.cos(x) * d, h + .1, Math.sin(x) * d, 0, i, 0); }
    var body = b.mesh(o.mat); G.add(body);
    var fl = K.lathe([[0, 0], [.05, .03], [.075, .09], [.06, .16], [.028, .24], [0, .32]], 14), inn = K.lathe([[0, .03], [.032, .06], [.04, .1], [.02, .16], [0, .2]], 12);
    var A = new T.InstancedMesh(fl, new T.MeshBasicMaterial({ color: '#FF9A1F' }), Math.max(1, n)), B = new T.InstancedMesh(inn, new T.MeshBasicMaterial({ color: '#FFF1A8' }), Math.max(1, n));
    A.frustumCulled = B.frustumCulled = false; B.renderOrder = 2; G.add(A, B);
    var lamp = new T.PointLight('#FFB347', 0, 7, 1.6); lamp.position.set(0, h + ch + .5, .2); G.add(lamp);
    var want = [], now = [], M = new T.Matrix4(), S = o.flame || 1, puffs = [], pm = new T.MeshBasicMaterial({ color: '#FFFFFF', transparent: true, opacity: .85 }), pg = K.ball(.05, 8);
    for (i = 0; i < n; i++) { want.push(0); now.push(0); }
    function place(t) {
      var on = 0;
      for (var i = 0; i < n; i++) {
        var p = spots[i], k = now[i], w = 1 + Math.sin(t * 11 + i * 2.3) * .07 + Math.sin(t * 17 + i) * .04; on += k;
        M.makeScale(k * S, k * S * w, k * S); M.setPosition(p[0] + Math.sin(t * 6 + i) * .006 * k, p[1] + ch + .035, p[2]); A.setMatrixAt(i, M);
        M.makeScale(k * S, k * S * w, k * S); M.setPosition(p[0], p[1] + ch + .035, p[2] + .055 * S * k); B.setMatrixAt(i, M);
      }
      A.instanceMatrix.needsUpdate = B.instanceMatrix.needsUpdate = true; lamp.intensity = n ? on / n * (o.lamp || 5) : 0;
    }
    return {
      group: G, body: body, lit: 0, top: h + ch,
      set: function (k) { this.lit = k; for (var i = 0; i < n; i++) want[i] = i < k ? 1 : 0; },
      blow: function () {
        this.set(0); if (window.ND.calm()) return;
        for (var i = 0; i < n; i++) if (now[i] > .3) { var m = new T.Mesh(pg, pm); m.position.set(spots[i][0], spots[i][1] + ch + .1, spots[i][2]); m.userData.a = 0; G.add(m); puffs.push(m); }
      },
      frame: function (t, dt) {
        var still = window.ND.calm();
        for (var i = 0; i < n; i++) now[i] = still ? want[i] : now[i] + (want[i] - now[i]) * Math.min(1, dt * (want[i] ? 7 : 14));
        for (i = puffs.length - 1; i >= 0; i--) { var m = puffs[i], a = m.userData.a += dt; m.position.y += dt * .5; m.scale.setScalar(Math.max(.001, Math.sin(Math.min(1, a / 1.1) * Math.PI))); if (a > 1.1) { G.remove(m); puffs.splice(i, 1); } }
        place(still ? 0 : t);
      },
      dispose: function () { pg.dispose(); pm.dispose(); }
    };
  }

  function dark() { var a = document.documentElement.getAttribute('data-theme'); return a === 'dark' || (a !== 'light' && matchMedia('(prefers-color-scheme: dark)').matches); }
  function onTheme(fn) {
    var o = new MutationObserver(fn), m = matchMedia('(prefers-color-scheme: dark)'); o.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    m.addEventListener('change', fn); return function () { o.disconnect(); m.removeEventListener('change', fn); };
  }
  function lights(ctx, size) {
    var T = ctx.THREE, sun = new T.DirectionalLight('#FFF3E2', 2.4), sky = new T.HemisphereLight('#FFFFFF', '#FFC9DA', 1.7);
    sun.position.set(-4.5, 8, 5.5); sun.castShadow = true; sun.shadow.mapSize.set(ctx.small ? 1024 : 2048, ctx.small ? 1024 : 2048);
    var c = sun.shadow.camera; c.left = c.bottom = -size; c.right = c.top = size; c.near = 1; c.far = 24; sun.shadow.bias = -.0006; sun.shadow.normalBias = .03; sun.shadow.radius = 4;
    ctx.scene.add(sun, sky); ctx.renderer.shadowMap.enabled = true; ctx.renderer.shadowMap.type = T.PCFSoftShadowMap;
    ctx.renderer.toneMapping = T.NoToneMapping;
    return function () { var d = dark(); sun.intensity = d ? 1.75 : 2.1; sun.color.set(d ? '#FFEEDF' : '#FFF6EA'); sky.intensity = d ? 1.4 : 1.75; sky.color.set(d ? '#FFF0F5' : '#FFFFFF'); sky.groundColor.set(d ? '#8A4A64' : '#FFD3E0'); return d; };
  }

  /* ================================================================ the party room */
  function room(T, K, mat) {
    var s = K.bag(), i, a;
    // the floor is a cake: sponge, cream, sponge, strawberry icing with drips
    s.add(K.lathe([[0, -1.02], [4.16, -1.02], [4.2, -.98], [4.2, -.62], [0, -.62]], 72), '#FFDDAE').add(K.tube(4.24, 4.24, .14, 72), '#FFF7EA', 0, -.56, 0).add(K.lathe([[0, -.5], [4.2, -.5], [4.2, -.05], [0, -.05]], 72), '#FFDDAE');
    s.add(icing(T, 4.2, 0, .46, 2.2), '#FF9FBE');
    for (i = 0; i < 46; i++) { a = i / 46 * TAU; s.add(K.ball(.13, 10), i % 2 ? '#FFFFFF' : '#FFE1EA', Math.cos(a) * 4.02, .03, Math.sin(a) * 4.02); }
    // rug
    s.add(K.lathe([[2.3, 0], [2.3, .02], [2.25, .035], [0, .035]], 64), '#FFF6E2').add(K.lathe([[2.1, .045], [1.98, .045]], 64), '#4A7BF0').add(K.lathe([[1.8, .045], [1.72, .045]], 64), '#FFC234');
    // confetti on the floor
    for (i = 0; i < 40; i++) { a = i * 2.399; var d = 1.2 + 2.5 * Math.sqrt(((i * 37) % 100) / 100); s.add(K.box(.13, .02, .05, .008), STRIPE[i % 6], Math.cos(a) * d, .05, Math.sin(a) * d, 0, i * 1.7, 0); }
    var floor = s.mesh(mat);

    var f = K.bag();
    // table: striped cloth, scallops, four legs
    [[-.95, -.55], [.95, -.55], [-.95, .75], [.95, .75]].forEach(function (p) { f.add(K.tube(.075, .06, .98, 12), '#C98A5E', p[0], .5, p[1]); });
    f.add(K.lathe([[1.5, .8], [1.57, .82], [1.56, 1.02], [1.5, 1.06], [0, 1.06]], 56), '#FFFFFF', 0, 0, .1);
    for (i = 0; i < 24; i++) { a = i / 24 * TAU; f.add(K.ball(.2, 12), i % 2 ? '#FF6FA3' : '#FFFFFF', Math.cos(a) * 1.5, .82, .1 + Math.sin(a) * 1.5, 0, -a, 0, .35, 1, 1); }
    // sofa, back left, turned to the middle
    var sx = -2.45, sz = -1.75, ry = .5;
    function rot(x, z) { return [sx + x * Math.cos(ry) + z * Math.sin(ry), sz - x * Math.sin(ry) + z * Math.cos(ry)]; }
    function so(w, h, dd, r, c, x, y, z, tilt) { var p = rot(x, z); f.add(K.box(w, h, dd, r), c, p[0], y, p[1], tilt || 0, ry, 0); }
    so(2.1, .4, .95, .14, '#3FB98C', 0, .36, 0); so(2.1, .95, .34, .16, '#2FA67B', 0, .72, -.42); so(.34, .62, 1, .16, '#2FA67B', -1.05, .5, .02); so(.34, .62, 1, .16, '#2FA67B', 1.05, .5, .02);
    so(.86, .2, .74, .09, '#5ACBA1', -.44, .62, .08); so(.86, .2, .74, .09, '#5ACBA1', .44, .62, .08); so(.5, .46, .2, .09, '#FFC234', -.62, .92, -.12, -.25);
    // bookcase, back right
    var bx = 2.55, bz = -1.6, br = -.48;
    function rb(x, z) { return [bx + x * Math.cos(br) + z * Math.sin(br), bz - x * Math.sin(br) + z * Math.cos(br)]; }
    function bo(w, h, dd, r, c, x, y, z, rz) { var p = rb(x, z); f.add(K.box(w, h, dd, r), c, p[0], y, p[1], 0, br, rz || 0); }
    bo(1.9, 2.25, .1, .03, '#E9B27F', 0, 1.13, -.27); bo(.1, 2.3, .62, .04, '#D99B66', -.92, 1.15, 0); bo(.1, 2.3, .62, .04, '#D99B66', .92, 1.15, 0);
    [.08, .82, 1.54, 2.28].forEach(function (y) { bo(1.86, .09, .62, .035, '#D99B66', 0, y, 0); });
    var cols = ['#4A7BF0', '#FF6FA3', '#FFC234', '#22B07F', '#FF8A3D', '#8E6BD8'];
    function books(y, x0, k, hh) { var x = x0; for (var i = 0; i < k; i++) { var w = .11 + ((i * 7) % 3) * .025, H = hh - ((i * 5) % 4) * .05; bo(w, H, .42, .02, cols[(i + Math.round(y * 3)) % 6], x + w / 2, y + H / 2 + .045, .02); x += w + .008; } }
    books(.08, -.84, 6, .56); books(.08, .22, 5, .52); books(.82, -.84, 4, .55); books(.82, .44, 3, .52); books(1.54, -.84, 10, .54);
    // toy box, front left
    var tx = -2.35, tz = 1.45, tr = .35;
    function rt(x, z) { return [tx + x * Math.cos(tr) + z * Math.sin(tr), tz - x * Math.sin(tr) + z * Math.cos(tr)]; }
    function to(w, h, dd, r, c, x, y, z, ax, az) { var p = rt(x, z); f.add(K.box(w, h, dd, r), c, p[0], y, p[1], ax || 0, tr, az || 0); }
    to(1.45, .1, .95, .04, '#3B68DA', 0, .08, 0); to(1.45, .72, .1, .04, '#4A7BF0', 0, .42, .44); to(1.45, .72, .1, .04, '#4A7BF0', 0, .42, -.44); to(.1, .72, .95, .04, '#3B68DA', -.7, .42, 0); to(.1, .72, .95, .04, '#3B68DA', .7, .42, 0);
    to(1.5, .1, .95, .04, '#6A93F6', 0, 1.16, -.62, -1.15); to(.36, .36, .36, .05, '#FFC234', -.4, .78, -.05, .3, .3); to(.32, .32, .32, .05, '#FF6FA3', .3, .76, -.12, -.3, .5); to(.3, .3, .3, .05, '#22B07F', -.02, .88, -.2, .5, -.4);
    var star = rt(0, .5); f.add(K.ball(.17, 14), '#FFFFFF', star[0], .42, star[1], 0, tr, 0, 1, 1, .2);
    // presents, front right
    function gift(x, z, w, h, c, rib, r) { f.add(K.box(w, h, w, .04), c, x, h / 2 + .03, z, 0, r, 0).add(K.box(w + .02, h + .015, .13, .02), rib, x, h / 2 + .03, z, 0, r, 0).add(K.box(.13, h + .015, w + .02, .02), rib, x, h / 2 + .03, z, 0, r, 0); f.add(K.ring(.12, .04), rib, x - .1, h + .12, z, .3, r, .5).add(K.ring(.12, .04), rib, x + .1, h + .12, z, .3, r, -.5); }
    gift(2.62, 1.05, .95, .72, '#FFC234', '#C2255C', .3); gift(1.72, 1.98, .66, .5, '#FF6FA3', '#FFFFFF', -.25); gift(3.05, 1.95, .52, .42, '#5ACBA1', '#FFF6E2', .7);
    // plates and a jug of juice on the table
    f.add(K.lathe([[0, 0], [.2, 0], [.27, .05], [.25, .06], [.18, .025], [0, .025]], 24), '#A9EED3', -1.12, 1.07, .62).add(K.lathe([[0, 0], [.2, 0], [.27, .05], [.25, .06], [.18, .025], [0, .025]], 24), '#FFE169', 1.14, 1.07, .55);
    // cactus, far back
    f.add(K.lathe([[0, 0], [.26, 0], [.34, .42], [.28, .42], [0, .4]], 20), '#FF8A3D', .35, .03, -2.95).add(K.box(.3, .95, .3, .15), '#2FA67B', .35, .9, -2.95).add(K.box(.17, .46, .17, .08), '#2FA67B', .66, 1.05, -2.95).add(K.box(.17, .36, .17, .08), '#2FA67B', .05, .92, -2.95).add(K.ball(.09, 10), '#FF6FA3', .35, 1.42, -2.95);
    // party hat on the floor
    f.add(K.lathe([[.26, 0], [.02, .6], [0, .6]], 28), '#4A7BF0', .5, .05, 2.75).add(K.ball(.09, 10), '#FFFFFF', .5, .68, 2.75).add(K.ring(.2, .025), '#FFC234', .5, .18, 2.75, Math.PI / 2).add(K.ring(.13, .025), '#FFC234', .5, .37, 2.75, Math.PI / 2);
    // bunting on two poles
    f.add(K.tube(.05, .05, 3.7, 10), '#FFFFFF', -3.35, 1.85, -1.15).add(K.tube(.05, .05, 3.7, 10), '#FFFFFF', 3.4, 1.85, -1.05).add(K.ball(.1, 12), '#FFC234', -3.35, 3.74, -1.15).add(K.ball(.1, 12), '#FFC234', 3.4, 3.74, -1.05);
    var rope = []; for (i = 0; i <= 20; i++) { var u = i / 20; rope.push([-3.35 + 6.75 * u, 3.6 - Math.sin(u * Math.PI) * .72, -1.15 - Math.sin(u * Math.PI) * 1.25]); }
    f.add(K.path(rope, .022, 50), '#C2255C');
    for (i = 1; i < 14; i++) { var w = i / 14, y = 3.6 - Math.sin(w * Math.PI) * .72; f.add(new T.CylinderGeometry(.24, 0, .46, 3, 1), STRIPE[i % 5], -3.35 + 6.75 * w, y - .24, -1.15 - Math.sin(w * Math.PI) * 1.25, 0, Math.PI, 0, 1, 1, .16); }
    return [floor, f.mesh(mat)];
  }
  function balloons(T, K, mat) {
    var b = K.bag();
    [[0, 0, 0, '#FF6FA3'], [.42, -.3, .1, '#FFC234'], [-.36, -.36, -.05, '#4A7BF0']].forEach(function (p) { b.add(K.ball(.36, 20), p[3], p[0], p[1] + 2.9, p[2], 0, 0, 0, 1, 1.18, 1).add(K.tube(0, .06, .08, 8), p[3], p[0], p[1] + 2.44, p[2]).add(K.path([[p[0], p[1] + 2.42, p[2]], [p[0] * .6 + .06, 1.7, p[2]], [0, 1, 0]], .01, 12), '#75505F'); });
    return b.mesh(mat);
  }
  /* the five hidden things, each around its own origin */
  function things(T, K, mat) {
    var o = {}, b, i;
    b = K.bag(); var F = '#B77B50', L = '#E9BE93';
    b.add(K.ball(.36, 22), F, 0, .36, 0, 0, 0, 0, 1, 1.08, .92).add(K.ball(.25, 18), L, 0, .36, .2, 0, 0, 0, 1, 1.05, .7).add(K.ball(.3, 22), F, 0, .9, .02).add(K.ball(.105, 14), F, -.23, 1.14, 0).add(K.ball(.105, 14), F, .23, 1.14, 0).add(K.ball(.06, 10), L, -.23, 1.14, .07).add(K.ball(.06, 10), L, .23, 1.14, .07);
    b.add(K.ball(.14, 14), L, 0, .83, .24, 0, 0, 0, 1, .8, .8).add(K.ball(.045, 10), '#3A1E2A', 0, .88, .35).add(K.ball(.036, 8), '#3A1E2A', -.11, .97, .27).add(K.ball(.036, 8), '#3A1E2A', .11, .97, .27);
    b.add(K.ball(.13, 14), F, -.38, .5, .12, 0, 0, .6, 1, 1.6, 1).add(K.ball(.13, 14), F, .38, .5, .12, 0, 0, -.6, 1, 1.6, 1).add(K.ball(.15, 14), F, -.22, .1, .28, 0, 0, 0, 1, 1, 1.35).add(K.ball(.15, 14), F, .22, .1, .28, 0, 0, 0, 1, 1, 1.35).add(K.box(.3, .1, .08, .04), '#C2255C', 0, .64, .27);
    o.teddy = b.mesh(mat);
    b = K.bag(); var P = '#FF8FB4';
    b.add(K.lathe([[0, 0], [.2, 0], [.33, .12], [.36, .26], [.28, .42], [.16, .48], [0, .48]], 30), P).add(K.lathe([[0, .1], [.17, .08], [.19, .03], [0, 0]], 24), '#FFFFFF', 0, .46, 0).add(K.ball(.055, 12), '#FFC234', 0, .6, 0).add(K.path([[.28, .18, 0], [.46, .22, 0], [.52, .42, 0], [.6, .46, 0]], .055, 16), P).add(K.path([[-.28, .38, 0], [-.52, .4, 0], [-.52, .14, 0], [-.3, .13, 0]], .042, 18), '#FFFFFF');
    for (i = 0; i < 7; i++) { var a = i / 7 * TAU + .3; b.add(K.ball(.05, 10), '#FFFFFF', Math.cos(a) * .335, .26 + (i % 2) * .08 - .04, Math.sin(a) * .335, 0, 0, 0, 1, 1, 1); }
    o.teapot = b.mesh(mat);
    b = K.bag(); var SC = ['#FF6FA3', '#FFC234', '#22B07F', '#4A7BF0'];
    for (i = 0; i < 6; i++) b.add(K.tube(.135, .135, .125, 20), SC[i % 4], 0, .82 - i * .12, 0, 0, 0, 0, 1, 1, .62);
    b.add(K.ball(.15, 16), '#FFFFFF', 0, .13, .02, 0, 0, 0, 1, 1, .8).add(K.box(.26, .22, .36, .1), SC[2], 0, .1, .2).add(K.ball(.13, 14), '#FFFFFF', 0, .1, .37, 0, 0, 0, 1, .82, .9).add(K.tube(.15, .15, .09, 20), '#FFFFFF', 0, .92, 0, 0, 0, 0, 1, 1, .66);
    o.sock = b.mesh(mat);
    b = K.bag(); var BC = ['#FF6FA3', '#FFFFFF', '#4A7BF0', '#FFFFFF', '#FFC234', '#FFFFFF'];
    for (i = 0; i < 6; i++) b.add(new T.SphereGeometry(.34, 6, 18, i / 6 * TAU, TAU / 6), BC[i], 0, .34, 0, .5, 0, .35);
    o.ball = b.mesh(mat);
    b = K.bag(); var Y = '#FFD23F';
    b.add(K.ball(.32, 22), Y, 0, .24, 0, 0, 0, 0, .85, .75, 1.1).add(K.ball(.21, 18), Y, 0, .58, .2).add(K.ball(.12, 12), Y, 0, .38, -.32, -.6, 0, 0, .8, .6, 1.2).add(K.ball(.14, 12), '#F5B700', -.25, .28, -.02, 0, 0, .2, .45, .75, 1.15).add(K.ball(.14, 12), '#F5B700', .25, .28, -.02, 0, 0, -.2, .45, .75, 1.15).add(K.ball(.1, 12), '#FF8A3D', 0, .54, .4, 0, 0, 0, 1, .42, 1).add(K.ball(.032, 8), '#3A1E2A', -.1, .65, .36).add(K.ball(.032, 8), '#3A1E2A', .1, .65, .36);
    o.duck = b.mesh(mat);
    return o;
  }
  var SPOT = {   // where each thing hides: x, y, z, turn, size, tilt
    teddy: [-1.36, .06, -1.86, .25, 1.28, 0], teapot: [2.5, .87, -1.44, -.48, .95, 0], sock: [-1.72, .22, 1.72, .5, .95, 0], ball: [.35, .04, .72, 0, 1, 0], duck: [2.28, .06, 1.88, -.35, 1, 0]
  };

  PH.party3d = function (el, onFind) {
    var api = {}, st = { found: {}, order: 0 };
    var h = window.ND.stage(el, { fov: 27, camera: [0, 7.4, 15], look: [0, .9, 0], build: function (ctx) {
      var T = ctx.THREE, K = Kit(T), mat = new T.MeshStandardMaterial({ vertexColors: true, roughness: .72, metalness: 0 }), W = new T.Group(); ctx.scene.add(W);
      var tint = lights(ctx, 5.4), parts = room(T, K, mat); parts.forEach(function (m) { W.add(m); });
      var bal = balloons(T, K, mat); bal.position.set(-3.1, 0, -.9); W.add(bal);
      var cake = Cake(T, K, { flavour: 'strawberry', total: 5, r: .82, h: .56, candle: .5, fat: 1.35, flame: 1.35, mat: mat, lamp: 9, seed: 4 }); cake.group.position.set(0, 1.07, .1); W.add(cake.group);
      var obj = things(T, K, mat), hop = {}, keys = Object.keys(SPOT);
      keys.forEach(function (k) { var s = SPOT[k], m = obj[k]; m.position.set(s[0], s[1], s[2]); m.rotation.y = s[3]; m.scale.setScalar(s[4]); m.userData.key = k; W.add(m);
        var hit = new T.Mesh(new T.SphereGeometry(ctx.small ? .95 : .6, 8, 6), new T.MeshBasicMaterial({ visible: false })); hit.position.set(s[0], s[1] + .5 * s[4], s[2]); hit.userData.key = k; W.add(hit); ctx.pickables.push(hit); });
      var off = onTheme(function () { tint(); sh(); if (h) h.redraw(); }), px = 0, pz = 0, tx = 0, ty = 0, v = new T.Vector3(), base = 15;
      tint(); ctx.renderer.shadowMap.autoUpdate = false; function sh() { ctx.renderer.shadowMap.needsUpdate = true; } sh();
      function move(e) { var b = el.getBoundingClientRect(); tx = ((e.clientX - b.left) / b.width - .5); ty = ((e.clientY - b.top) / b.height - .5); }
      el.addEventListener('pointermove', move);
      api.spot = function (k) { var m = obj[k]; v.set(m.position.x, SPOT[k][1] + .5 * SPOT[k][4], m.position.z); W.localToWorld(v); v.project(ctx.camera); return { x: (v.x + 1) / 2 * el.clientWidth, y: (1 - v.y) / 2 * el.clientHeight }; };
      var vf = document.createElement('div'); vf.className = 'pn-finder'; vf.setAttribute('aria-hidden', 'true'); vf.innerHTML = '<i></i><i></i><i></i><i></i>'; el.appendChild(vf);
      function aim(x, y) { vf.style.transform = 'translate(' + Math.round(x) + 'px,' + Math.round(y) + 'px)'; vf.classList.add('on'); }
      el.addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse') { var b = el.getBoundingClientRect(); aim(e.clientX - b.left, e.clientY - b.top); } });
      el.addEventListener('pointerleave', function () { vf.classList.remove('on'); });
      api.aim = function (k) { var s = api.spot(k); aim(s.x, s.y); vf.classList.remove('snap'); void vf.offsetWidth; vf.classList.add('snap'); };
      api.sync = function () { var n = Object.keys(st.found).length; if (!st.out) cake.set(n); };
      api.go = function (k) { hop[k] = 0; };
      api.puff = function () { cake.blow(); vf.classList.remove('on'); };
      api.sync();
      return {
        resize: function (w, hh) { var asp = w / hh, need = 4.75, t = Math.tan(27 / 2 * Math.PI / 180); base = Math.max(need / (t * asp), (asp < 1.4 ? 3.95 : 3.55) / t); ctx.camera.position.set(0, base * .46, base * .89); ctx.camera.lookAt(0, asp < 1.4 ? .3 : .62, 0); },
        pick: function (o) { var k = o.userData.key; if (k) api.find(k); },
        frame: function (t, dt) {
          var still = window.ND.calm(); px += (tx - px) * Math.min(1, dt * 3); pz += (ty - pz) * Math.min(1, dt * 3);
          W.rotation.y = still ? 0 : px * .3 + Math.sin(t * .35) * .05; W.rotation.x = still ? 0 : pz * .06;
          if (!still) { bal.position.y = Math.sin(t * .9) * .07; bal.rotation.y = Math.sin(t * .5) * .15; }
          var moving = false;
          keys.forEach(function (k) { if (hop[k] == null) return; var s = SPOT[k], m = obj[k], a = hop[k] += dt / .9; moving = true;
            if (still || a >= 1) { hop[k] = null; m.position.set(s[0], s[1], s[2]); m.rotation.y = s[3]; m.scale.setScalar(s[4]); return; }
            m.position.y = s[1] + Math.sin(a * Math.PI) * .95; m.position.z = s[2] + Math.sin(a * Math.PI) * .35; m.rotation.y = s[3] + (1 - Math.pow(1 - a, 3)) * TAU; m.scale.setScalar(s[4] * (1 + Math.sin(a * Math.PI) * .22)); });
          if (moving) sh();
          cake.frame(t, dt);
        },
        dispose: function () { off(); cake.dispose(); el.removeEventListener('pointermove', move); }
      };
    } });
    api.find = function (k) {
      if (st.found[k] || st.out) return; st.found[k] = 1;
      if (api.go) { api.aim(k); api.go(k); api.sync(); h.redraw(); }
      if (onFind) onFind(k);
    };
    api.blow = function () { st.out = true; if (api.puff) { api.puff(); h.redraw(); } };
    api.again = function () { st.found = {}; st.out = false; if (api.sync) { api.sync(); var f = el.querySelector('.pn-finder'); if (f) f.classList.remove('on'); h.redraw(); } };
    api.ready = function () { return !!(h && h.ctx && el.classList.contains('nd-on')); };
    api.dispose = function () { if (h) h.dispose(); var f = el.querySelector('.pn-finder'); if (f) f.remove(); };
    return api;
  };

  /* ================================================================ one big cake with the party's candles */
  PH.cake3d = function (el, o) {
    var cur = { flavour: 'strawberry', total: 0, lit: 0, blown: false }, api = {}, make = null;
    var h = window.ND.stage(el, { fov: 26, camera: [0, 3, 8], look: [0, .9, 0], build: function (ctx) {
      var T = ctx.THREE, K = Kit(T), mat = new T.MeshStandardMaterial({ vertexColors: true, roughness: .7 }), tint = lights(ctx, 3), cake = null, sig = '', W = new T.Group(); ctx.scene.add(W);
      var off = onTheme(function () { tint(); ctx.renderer.shadowMap.needsUpdate = true; if (h) h.redraw(); }); tint(); ctx.renderer.shadowMap.autoUpdate = false;
      make = function () {
        var s = cur.flavour + cur.total;
        if (s !== sig) {
          if (cake) { W.remove(cake.group); cake.dispose(); cake.group.traverse(function (x) { if (x.geometry) x.geometry.dispose(); }); }
          sig = s; cake = Cake(T, K, { flavour: cur.flavour, total: cur.total, r: 1.5, h: .95, candle: .7, fat: 1.7, flame: 2, mat: mat, lamp: 10, seed: 3 }); W.add(cake.group); ctx.renderer.shadowMap.needsUpdate = true;
        }
        if (cur.blown && cake.lit) cake.blow(); else cake.set(cur.blown ? 0 : cur.lit);
      };
      make();
      return {
        resize: function (w, hh) { var t = Math.tan(13 * Math.PI / 180), d = Math.max(2.35 / (t * w / hh), 1.9 / t); ctx.camera.position.set(0, d * .32 + .8, d * .95); ctx.camera.lookAt(0, .74, 0); },
        frame: function (t, dt) { W.rotation.y = window.ND.calm() || PH.isCalm() ? 0 : Math.sin(t * .4) * .16; if (cake) cake.frame(t, dt); },
        dispose: function () { off(); if (cake) cake.dispose(); }
      };
    } });
    api.set = function (n) { for (var k in cur) if (n[k] != null) cur[k] = n[k]; if (make) { make(); h.redraw(); } };
    api.dispose = function () { if (h) h.dispose(); };
    if (o) api.set(o);
    return api;
  };
})();
