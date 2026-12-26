/* ph-party.js: the small always-loaded part of the party tools. Team animals (drawn like the cake toppers: topper "a-fox"),
   the calm switch for sounds and confetti, saving photos as one .zip made in the browser, printing sheets, and PH.load(name),
   which fetches the bigger engines only on the pages that use them (print: ph-print.js, nd: ph-nd.js), so the children's
   play pages stay light. */
(function () {
  'use strict';
  var PH = window.PH = window.PH || {}, INK = '#3A1E2A';

  /* ---- animals */
  var eyes = function (y, dx, c) { return '<circle cx="' + (24 - dx) + '" cy="' + y + '" r="1.9" fill="' + (c || INK) + '" stroke="none"/><circle cx="' + (24 + dx) + '" cy="' + y + '" r="1.9" fill="' + (c || INK) + '" stroke="none"/>'; };
  var nose = function (y, c) { return '<ellipse cx="24" cy="' + y + '" rx="2.6" ry="1.9" fill="' + (c || INK) + '" stroke="none"/><path d="M24 ' + (y + 2) + 'v1.6m-3 1c1.6 1.4 3 .8 3-1c0 1.8 1.4 2.4 3 1" fill="none"/>'; };
  var A = {
    fox: '<path d="M11 10l9 7h8l9-7v15c0 8-7 14-13 14S11 33 11 25z" fill="#F58A3C"/><path d="M11 26c5-1 10 2 13 8 3-6 8-9 13-8-1 8-8 13-13 13S12 34 11 26z" fill="#fff" stroke="none"/><path d="M13 13l5 4-4 3zM35 13l-5 4 4 3z" fill="#5B2A17" stroke="none"/>' + eyes(23, 6) + '<circle cx="24" cy="34" r="2.3" fill="' + INK + '" stroke="none"/>',
    frog: '<circle cx="15" cy="15" r="5.5" fill="#7ED28A"/><circle cx="33" cy="15" r="5.5" fill="#7ED28A"/><ellipse cx="24" cy="27" rx="15" ry="12" fill="#7ED28A"/><circle cx="15" cy="15" r="3" fill="#fff" stroke="none"/><circle cx="33" cy="15" r="3" fill="#fff" stroke="none"/><circle cx="15.5" cy="15.5" r="1.7" fill="' + INK + '" stroke="none"/><circle cx="32.5" cy="15.5" r="1.7" fill="' + INK + '" stroke="none"/><path d="M15 28c4 6 14 6 18 0" fill="none"/><circle cx="13.5" cy="27" r="2" fill="#FF9DBD" stroke="none"/><circle cx="34.5" cy="27" r="2" fill="#FF9DBD" stroke="none"/>',
    owl: '<path d="M12 11c4 0 6 2 12 2s8-2 12-2c-1 3-1 5-1 14 0 9-5 14-11 14s-11-5-11-14c0-9 0-11-1-14z" fill="#B58A63"/><circle cx="18" cy="22" r="5.6" fill="#fff"/><circle cx="30" cy="22" r="5.6" fill="#fff"/><circle cx="18.6" cy="22.4" r="2.4" fill="' + INK + '" stroke="none"/><circle cx="29.4" cy="22.4" r="2.4" fill="' + INK + '" stroke="none"/><path d="M22 26h4l-2 4z" fill="#FFC234"/><path d="M18 33l2 1.6 2-1.6 2 1.6 2-1.6 2 1.6 2-1.6" fill="none"/>',
    rabbit: '<path d="M18 20C13 12 14 5 17 5s5 7 4.500 13M30 20c5-8 4-15 1-15s-5 7-4.500 13" fill="#F4E6EA"/><path d="M17.500 17c-2-5-1.500-8-.5-8s2 4 2 8zM30.500 17c2-5 1.500-8 .5-8s-2 4-2 8z" fill="#FF9DBD" stroke="none"/><ellipse cx="24" cy="28" rx="12.500" ry="11.500" fill="#F4E6EA"/>' + eyes(26, 5.5) + nose(30, '#FF6FA3'),
    bear: '<circle cx="14" cy="14" r="5" fill="#A9714B"/><circle cx="34" cy="14" r="5" fill="#A9714B"/><circle cx="24" cy="25" r="14" fill="#A9714B"/><ellipse cx="24" cy="30" rx="7" ry="5.600" fill="#F1D3B0" stroke="none"/>' + eyes(22, 6) + nose(28),
    penguin: '<ellipse cx="24" cy="25" rx="14" ry="14.500" fill="#3E4C6E"/><path d="M24 17c3-4 10-3 10 4 0 9-5 16-10 16s-10-7-10-16c0-7 7-8 10-4z" fill="#fff" stroke="none"/>' + eyes(22, 4.6) + '<path d="M20.500 26h7L24 30.500z" fill="#FFB020"/>',
    cat: '<path d="M12 9l7 6h10l7-6v16c0 8-6 14-12 14S12 33 12 25z" fill="#C9B6D9"/>' + eyes(23, 6) + nose(28, '#FF6FA3') + '<path d="M9 26l6 1M9 31l6-1M39 26l-6 1M39 31l-6-1" fill="none"/>',
    lion: '<path d="M24 5l4 3 5-1 2 5 5 2-1 5 3 4-3 4 1 5-5 2-2 5-5-1-4 3-4-3-5 1-2-5-5-2 1-5-3-4 3-4-1-5 5-2 2-5 5 1z" fill="#E0862B"/><circle cx="24" cy="24" r="11.500" fill="#FFD27A"/>' + eyes(22, 4.600) + nose(27),
    koala: '<circle cx="11.500" cy="18" r="6.500" fill="#A7B3C2"/><circle cx="36.500" cy="18" r="6.500" fill="#A7B3C2"/><circle cx="11.500" cy="18" r="3.200" fill="#F4E6EA" stroke="none"/><circle cx="36.500" cy="18" r="3.200" fill="#F4E6EA" stroke="none"/><ellipse cx="24" cy="25" rx="13" ry="13.500" fill="#A7B3C2"/>' + eyes(22, 6.200) + '<ellipse cx="24" cy="27" rx="3.200" ry="5" fill="' + INK + '" stroke="none"/><path d="M20 34c2 1.800 6 1.800 8 0" fill="none"/>',
    panda: '<circle cx="14" cy="13" r="5" fill="' + INK + '"/><circle cx="34" cy="13" r="5" fill="' + INK + '"/><circle cx="24" cy="25" r="14" fill="#fff"/><ellipse cx="17.500" cy="23" rx="4" ry="5" fill="' + INK + '" transform="rotate(20 17.500 23)" stroke="none"/><ellipse cx="30.500" cy="23" rx="4" ry="5" fill="' + INK + '" transform="rotate(-20 30.500 23)" stroke="none"/>' + eyes(22.500, 6, '#fff') + nose(29),
    tiger: '<circle cx="14" cy="14" r="4.500" fill="#FFA63D"/><circle cx="34" cy="14" r="4.500" fill="#FFA63D"/><circle cx="24" cy="25" r="14" fill="#FFA63D"/><path d="M24 11v6M19 12l1.500 4M29 12l-1.500 4M10.500 23l5 1M10.500 28l5-.5M37.500 23l-5 1M37.500 28l-5-.5" fill="none" stroke-width="2.200"/><ellipse cx="24" cy="31" rx="6.500" ry="5" fill="#fff" stroke="none"/>' + eyes(23, 5.600) + nose(29),
    mouse: '<circle cx="12.500" cy="15" r="7" fill="#C7BFC6"/><circle cx="35.500" cy="15" r="7" fill="#C7BFC6"/><circle cx="12.500" cy="15" r="4" fill="#FFB9CF" stroke="none"/><circle cx="35.500" cy="15" r="4" fill="#FFB9CF" stroke="none"/><path d="M11 25c0-8 6-11 13-11s13 3 13 11-8 14-13 14-13-6-13-14z" fill="#C7BFC6"/>' + eyes(24, 5.500) + nose(31, '#FF6FA3')
  };
  PH.ANIMALS = Object.keys(A);
  var plain = PH.topperSvg;
  PH.topperSvg = function (o) {
    o = o || {};
    var k = String(o.topper || '').indexOf('a-') === 0 ? o.topper.slice(2) : '';
    if (!A[k]) return plain(o);
    var col = PH.COLOURS[o.colour] || PH.COLOURS.pink;
    return '<svg viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><circle cx="24" cy="24" r="22.5" fill="#fff"/>' +
      '<circle cx="24" cy="24" r="22.500" fill="' + col + '" fill-opacity=".26" stroke="' + col + '" stroke-width="3"/>' +
      '<g stroke="' + INK + '" stroke-width="1.300" stroke-linejoin="round" stroke-linecap="round" transform="translate(3.400 3.600) scale(.86)">' + A[k] + '</g></svg>';
  };
  PH.topper = function (el, o) { if (el) el.innerHTML = PH.topperSvg(o); };

  /* ---- who does what in a relay: a picture and a word for every child, no names */
  var BADGE = { star: 'Star', heart: 'Heart', moon: 'Moon', flower: 'Flower', fish: 'Fish', rocket: 'Rocket' }, RANK = { little: 0, middle: 1, big: 2 };
  PH.badgeColour = function (band) { return band === 'little' ? 'pink' : band === 'big' ? 'blue' : 'mint'; };
  PH.crewRoles = function (members) {   // -> [{badge, band, name, role}]
    var best = Math.max.apply(null, members.map(function (m) { return RANK[m.band]; })), mixed = members.some(function (m) { return RANK[m.band] < best; });
    return members.map(function (m) { return { badge: m.badge, band: m.band, name: BADGE[m.badge], role: members.length < 2 ? 'reads and finds' : !mixed ? 'reads and finds in turn' : RANK[m.band] === best ? 'reads the clue' : 'finds the thing' }; });
  };
  PH.crew = function (el, json) {
    if (el) el.innerHTML = PH.crewRoles(JSON.parse(json)).map(function (m) { return '<li><span class="pn-badge">' + PH.topperSvg({ topper: m.badge, colour: PH.badgeColour(m.band) }) + '</span><b>' + m.name + '</b> ' + m.role + '</li>'; }).join('');
  };

  /* ---- calm: fewer sounds, no confetti, no countdown. Set by the calm version, by a hunt or by one tablet. */
  var calm = false, sfx = PH.sfx, confetti = PH.confetti, countdown = PH.countdown, banner = PH.banner;
  PH.setCalm = function (on) { calm = !!on; };
  PH.isCalm = function () { return calm; };
  function shutter() {   // two soft clicks, like a camera
    if (PH.muted()) return;
    try {
      var ac = shutter.ac || (shutter.ac = new (window.AudioContext || window.webkitAudioContext)()), t = ac.currentTime + .01;
      if (ac.state === 'suspended') ac.resume();
      [0, .07].forEach(function (d, k) {
        var b = ac.createBuffer(1, 1400, ac.sampleRate), a = b.getChannelData(0), s = ac.createBufferSource(), g = ac.createGain();
        for (var i = 0; i < a.length; i++) a[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / a.length, 6);
        g.gain.value = k ? .3 : .45; s.buffer = b; s.connect(g); g.connect(ac.destination); s.start(t + d);
      });
    } catch (e) { /* sound is a nicety */ }
  }
  PH.sfx = function (name) { if (name === 'shutter') return shutter(); if (calm && name !== 'ding' && name !== 'pop') return; sfx(calm ? 'pop' : name); };
  PH.confetti = function (ms) { if (!calm) confetti(ms); };
  PH.countdown = function (n, done) { if (calm) { if (done) done(); } else countdown(n, done); };
  PH.banner = function (text) { if (!calm) banner(text); };

  /* ---- big engines only where they are used */
  var loads = {};
  PH.load = function (name) {
    if (!loads[name]) loads[name] = new Promise(function (ok, no) {
      var m = document.querySelector('meta[name="ph-' + name + '"]'), s = document.createElement('script');
      if (!m) return no(new Error('unknown engine ' + name));
      s.src = m.content; s.onload = function () { ok(true); };
      s.onerror = function () { loads[name] = null; no(new Error('This part of the page did not load. Check the connection and try again.')); };
      document.head.appendChild(s);
    });
    return loads[name];
  };
  PH.utcOffset = function () { return -new Date().getTimezoneOffset(); };
  PH.longDate = function (iso) { var d = new Date(iso); return isNaN(d) ? '' : d.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }); };
  PH.dayTime = function (iso) { var d = new Date(iso); return isNaN(d) ? '' : d.toLocaleString('en-GB', { weekday: 'long', hour: '2-digit', minute: '2-digit' }); };
  PH.dayName = function (ymd) { var d = new Date(ymd + 'T12:00:00'); return isNaN(d) ? '' : d.toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' }); };

  /* ---- all photos of a party in one .zip, packed here in the browser (stored, not compressed: JPEGs don't shrink) */
  var crcT = null;
  function crc(b) {
    if (!crcT) { crcT = []; for (var n = 0; n < 256; n++) { var c = n; for (var k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; crcT[n] = c >>> 0; } }
    var x = 0xFFFFFFFF; for (var i = 0; i < b.length; i++) x = crcT[(x ^ b[i]) & 255] ^ (x >>> 8);
    return (x ^ 0xFFFFFFFF) >>> 0;
  }
  function le(n, v) { var o = []; for (var i = 0; i < n; i++) o.push((v >>> (8 * i)) & 255); return o; }
  PH.zip = function (files) {   // [{name, bytes: Uint8Array}] -> Blob
    var parts = [], dir = [], at = 0, enc = new TextEncoder(), d = new Date();
    var time = d.getHours() << 11 | d.getMinutes() << 5 | d.getSeconds() >> 1, date = (d.getFullYear() - 1980) << 9 | (d.getMonth() + 1) << 5 | d.getDate();
    files.forEach(function (f) {
      var nm = enc.encode(f.name), head = [].concat(le(2, 20), le(2, 0x800), le(2, 0), le(2, time), le(2, date), le(4, crc(f.bytes)), le(4, f.bytes.length), le(4, f.bytes.length), le(2, nm.length), le(2, 0));
      parts.push(new Uint8Array([0x50, 0x4B, 3, 4].concat(head)), nm, f.bytes);
      dir.push(new Uint8Array([0x50, 0x4B, 1, 2].concat(le(2, 20), head, le(2, 0), le(2, 0), le(2, 0), le(4, 0), le(4, at))), nm);
      at += 30 + nm.length + f.bytes.length;
    });
    var size = dir.reduce(function (s, x) { return s + x.length; }, 0);
    return new Blob(parts.concat(dir, [new Uint8Array([0x50, 0x4B, 5, 6].concat(le(2, 0), le(2, 0), le(2, files.length), le(2, files.length), le(4, size), le(4, at), le(2, 0)))]), { type: 'application/zip' });
  };
  PH.savePhotos = function (json, name) {   // json [{url, name}] -> how many were saved (a photo that is gone is skipped)
    var list = JSON.parse(json), seen = {}, out = [], miss = 0;
    return list.reduce(function (p, f) {
      return p.then(function () { return fetch(f.url, { cache: 'no-store' }); }).then(function (r) { if (!r.ok) throw new Error('gone'); return r.arrayBuffer(); })
        .then(function (b) {
          var base = f.name.replace(/[^\p{L}\p{N} _-]+/gu, '').trim().slice(0, 60) || 'photo', n = seen[base] = (seen[base] || 0) + 1;
          out.push({ name: base + (n > 1 ? ' ' + n : '') + '.jpg', bytes: new Uint8Array(b) });
        }).catch(function () { miss++; });
    }, Promise.resolve()).then(function () {
      if (!out.length) throw new Error('None of the photos could be opened. They may be deleted already.');
      var a = document.createElement('a'); a.href = URL.createObjectURL(PH.zip(out)); a.download = name + '.zip';
      document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 60000);
      return JSON.stringify({ saved: out.length, missing: miss });
    });
  };
})();
