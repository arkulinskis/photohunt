/* ph-print.js: everything PhotoHunt puts on paper, drawn in the browser. Loaded only on pages that print (PH.load('print')).

     PH.sheets(el, json)      shows a list of sheets, scaled to the width of el. json = [{type, ...}]
     PH.printSheets(el)       prints them, one per page, on white paper whatever the screen's colours are
   Sheets: qr, team, run, tasks, bingo, story, hide, clue (2 cards), map, picture, props, diploma, invite, bookcover, book.
   A sheet is 718 x 920 px = 190 x 243 mm, which fits both A4 and US Letter with 10 mm margins. Colours are literal: paper
   never follows dark mode. Words come from the server or from the grown-up and are always escaped. */
(function () {
  'use strict';
  var PH = window.PH, INK = '#3A1E2A', W = 718;
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function br(s) { return esc(s).replace(/\n/g, '<br>'); }
  function svg(w, h, body, cls) { return '<svg viewBox="0 0 ' + w + ' ' + h + '" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"' + (cls ? ' class="' + cls + '"' : '') + '>' + body + '</svg>'; }

  var THEME = {
    party:      { paper: '#FFFFFF', soft: '#FFE6EC', main: '#C2255C', second: '#FFC234', ink: INK },
    pirates:    { paper: '#FFFDF6', soft: '#F4E6C2', main: '#2B5C8A', second: '#D9483B', ink: '#22314A' },
    dinosaurs:  { paper: '#FCFEF8', soft: '#DDF0D2', main: '#2F7A4A', second: '#F08A3C', ink: '#26402E' },
    detectives: { paper: '#FFFDF9', soft: '#EFE2CF', main: '#8A4B22', second: '#3E6C8F', ink: '#2E2620' }
  };
  function th(k) { return THEME[k] || THEME.party; }

  /* ---- the eight places, 80 x 80, in the theme's colours */
  function place(key, t) {
    var m = t.main, s = t.second, p = t.soft, o = ' stroke="' + t.ink + '" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"';
    var P = {
      shoes: '<path d="M10 52V34c4 3 9 3 12 0l8 10c4 4 10 4 11 9v5H10z" fill="' + m + '"' + o + '/><path d="M8 58h34" ' + o + '/><path d="M24 38l5-3M28 43l5-3" ' + o + ' fill="none"/><path d="M40 62V42c4 3 9 3 12 0l8 11c4 4 11 4 12 9v6H40z" fill="' + s + '"' + o + '/><path d="M38 69h36M54 47l5-3M58 52l5-3" fill="none"' + o + '/>',
      books: '<path d="M8 66h64" ' + o + '/><rect x="13" y="22" width="12" height="44" rx="2" fill="' + m + '"' + o + '/><rect x="25" y="29" width="10" height="37" rx="2" fill="#fff"' + o + '/><rect x="35" y="18" width="13" height="48" rx="2" fill="' + s + '"' + o + '/><path d="M52 27l10-3 9 39-10 3z" fill="' + p + '"' + o + '/><path d="M16 30h6M16 35h6M38 27h7M38 32h7" fill="none"' + o + '/>',
      sofa: '<rect x="14" y="18" width="52" height="30" rx="9" fill="' + p + '"' + o + '/><path d="M40 18v24" ' + o + '/><path d="M6 38c0-9 13-9 13 0v8h42v-8c0-9 13-9 13 0v24H6z" fill="' + m + '"' + o + '/><path d="M14 62v7M66 62v7M19 52h42" fill="none"' + o + '/>',
      table: '<path d="M6 28h68l-5 9H11z" fill="' + s + '"' + o + '/><path d="M15 37v32M65 37v32M25 37v22M55 37v22" fill="none"' + o + ' /><path d="M31 47h18v14H31z" fill="#fff"' + o + '/><path d="M35 52h10M35 56h6" fill="none"' + o + '/>',
      toys: '<path d="M12 40h56v27H12z" fill="' + m + '"' + o + '/><path d="M12 40l-5-9h58l3 9" fill="' + p + '"' + o + '/><circle cx="28" cy="25" r="8" fill="' + s + '"' + o + '/><circle cx="22" cy="18" r="3" fill="' + s + '"' + o + '/><circle cx="34" cy="18" r="3" fill="' + s + '"' + o + '/><circle cx="26" cy="24" r="1" fill="' + t.ink + '"/><circle cx="31" cy="24" r="1" fill="' + t.ink + '"/><rect x="43" y="17" width="14" height="14" rx="2" fill="#fff"' + o + '/><path d="M40 50l2.500 5 5.500.8-4 4 1 5.400-5-2.600-5 2.600 1-5.400-4-4 5.500-.8z" fill="#fff"' + o + '/>',
      coats: '<path d="M10 14h60" ' + o + '/><circle cx="40" cy="14" r="3" fill="#fff"' + o + '/><path d="M40 17v5M32 24l8-4 8 4 13 9-4 26-8-2v13H31V57l-8 2-4-26z" fill="' + m + '"' + o + '/><path d="M40 22v48M34 24l6 7 6-7" fill="none"' + o + '/><rect x="45" y="48" width="8" height="9" rx="1.500" fill="' + s + '"' + o + '/><rect x="27" y="48" width="8" height="9" rx="1.500" fill="' + s + '"' + o + '/>',
      bed: '<path d="M8 20v48M8 54h64v14M72 54V44" fill="none"' + o + '/><path d="M8 40h62c2 0 3 6 2 14H8z" fill="' + m + '"' + o + '/><path d="M12 28c8-4 18-4 24 0 2 6 1 10-2 13-8 2-15 2-21 0-3-3-3-9-1-13z" fill="#fff"' + o + '/><path d="M50 26h7l-7 8h7M62 14h9l-9 10h9" fill="none"' + o + '/>',
      cake: '<path d="M6 66h68" ' + o + '/><path d="M16 46h48v20H16z" fill="' + p + '"' + o + '/><path d="M16 46c0-8 10-11 24-11s24 3 24 11c-3 6-7 1-10 5-4-6-9 1-14-2-4 5-9-1-13 3-3-5-8 0-11-6z" fill="' + s + '"' + o + '/><path d="M30 35V23M40 34V21M50 35V23" ' + o + '/><path d="M30 13c3 4 3 6 0 7-3-1-3-3 0-7zM40 11c3 4 3 6 0 7-3-1-3-3 0-7zM50 13c3 4 3 6 0 7-3-1-3-3 0-7z" fill="#FFC234"' + o + '/>'
    };
    return P[key] || P.cake;
  }

  /* ---- a border and corner drawings for each theme */
  function wave(x0, x1, y, step, amp) { var d = 'M' + x0 + ' ' + y, x = x0, up = 1; while (x < x1) { d += 'q' + step / 2 + ' ' + (-amp * up) + ' ' + step + ' 0'; x += step; up = -up; } return d; }
  function foot(x, y, r, c, s) { return '<g transform="translate(' + x + ' ' + y + ') rotate(' + r + ') scale(' + (s || 1) + ')" fill="' + c + '"><path d="M0 11c-5 0-7-5-5-9L-12-5c-2-3 0-6 3-5l6 4L-2-14c0-4 4-4 4 0l1 8 6-4c3-1 5 2 3 5L5 2c2 4 0 9-5 9z"/></g>'; }
  function fern(x, y, r, c, s) { var g = '<path d="M0 0C3-14 3-30-2-46" fill="none" stroke="' + c + '" stroke-width="2.500"/>'; for (var i = 0; i < 7; i++) { var yy = -5 - i * 6, l = 15 - i * 1.700; g += '<path d="M2 ' + yy + 'q' + l * .6 + ' -7 ' + l + ' -4q-6 6-' + l + ' 4zM1 ' + yy + 'q-' + l * .6 + ' -7-' + l + ' -4q6 6 ' + l + ' 4z" fill="' + c + '"/>'; } return '<g transform="translate(' + x + ' ' + y + ') rotate(' + r + ') scale(' + (s || 1) + ')">' + g + '</g>'; }
  function lens(x, y, s, t) { return '<g transform="translate(' + x + ' ' + y + ') scale(' + s + ')" stroke="' + t.ink + '" stroke-width="3" stroke-linecap="round"><path d="M12 12l17 17" stroke-width="9"/><path d="M12 12l17 17" stroke="' + t.second + '" stroke-width="4.500"/><circle r="15" fill="#EAF5FB"/><path d="M-8-4c2-4 5-5 8-5" stroke="#fff" fill="none"/></g>'; }
  function ship(x, y, s, t) { return '<g transform="translate(' + x + ' ' + y + ') scale(' + s + ')" stroke="' + t.ink + '" stroke-width="2.400" stroke-linejoin="round"><path d="M-34 6h68c-3 13-9 19-16 19h-36c-8 0-13-7-16-19z" fill="#A9714B"/><path d="M0 6v-52M-20 6v-34" fill="none"/><path d="M3-42c16 3 24 16 22 34H3z" fill="#fff"/><path d="M-3-30c-12 2-18 11-18 24H-3z" fill="' + t.soft + '"/><path d="M0-46l-14 5 14 5z" fill="' + t.second + '"/><circle cx="-12" cy="14" r="2.500" fill="#fff"/><circle cx="2" cy="14" r="2.500" fill="#fff"/><circle cx="16" cy="14" r="2.500" fill="#fff"/></g>'; }
  function gull(x, y, s, c) { return '<path transform="translate(' + x + ' ' + y + ') scale(' + s + ')" d="M-16 0c5-8 11-7 16 0 5-7 11-8 16 0" fill="none" stroke="' + c + '" stroke-width="2.600" stroke-linecap="round"/>'; }
  function frame(key, h) {   // drawn behind a sheet
    var t = th(key), H = h || 920, s = '';
    if (key === 'pirates') {
      s += '<rect x="10" y="10" width="698" height="' + (H - 20) + '" rx="10" fill="none" stroke="' + t.main + '" stroke-width="3" stroke-dasharray="16 9"/>';
      s += '<path d="' + wave(24, 690, H - 34, 37, 11) + '" fill="none" stroke="' + t.main + '" stroke-width="3" opacity=".55"/><path d="' + wave(42, 672, H - 22, 37, 11) + '" fill="none" stroke="' + t.main + '" stroke-width="3" opacity=".3"/>';
    } else if (key === 'dinosaurs') {
      s += '<rect x="10" y="10" width="698" height="' + (H - 20) + '" rx="26" fill="none" stroke="' + t.main + '" stroke-width="3"/>';
      s += fern(34, H - 14, 12, '#5FA56C', 1.700) + fern(66, H - 12, 34, '#83C083', 1.300) + fern(686, H - 14, -14, '#5FA56C', 1.700) + fern(652, H - 12, -36, '#83C083', 1.300);
    } else if (key === 'detectives') {
      s += '<rect x="10" y="10" width="698" height="' + (H - 20) + '" rx="4" fill="none" stroke="' + t.main + '" stroke-width="2.500"/><rect x="18" y="18" width="682" height="' + (H - 36) + '" rx="2" fill="none" stroke="' + t.main + '" stroke-width="1"/>' + lens(668, H - 56, 1, t);
    } else {
      s += '<rect x="10" y="10" width="698" height="' + (H - 20) + '" rx="26" fill="none" stroke="' + t.main + '" stroke-width="3"/>';
      for (var i = 0; i < 26; i++) { var a = (i * 137) % 360, side = i % 4, k = 40 + (i * 97) % 620; var x = side === 0 ? k : side === 1 ? 700 : side === 2 ? k : 18, y = side === 0 ? 18 : side === 1 ? 40 + (i * 131) % (H - 80) : side === 2 ? H - 18 : 40 + (i * 71) % (H - 80); s += '<rect x="' + (x - 7) + '" y="' + (y - 2.500) + '" width="14" height="5" rx="2.500" fill="' + ['#FF6FA3', '#22B07F', '#4A7BF0', '#F5B700', '#FF8A3D'][i % 5] + '" transform="rotate(' + a + ' ' + x + ' ' + y + ')"/>'; }
    }
    return svg(W, H, s, 'pps-frame');
  }

  /* ---- the picture that is cut in eight */
  function flagArt(t) {
    return '<rect width="640" height="320" fill="#DCEFF7"/><path d="' + wave(-10, 660, 292, 40, 14) + 'V330H-10z" fill="#8FC1DA"/><path d="M50 20v290" stroke="#7A5136" stroke-width="16" stroke-linecap="round"/><circle cx="50" cy="16" r="13" fill="#FFC234" stroke="' + t.ink + '" stroke-width="4"/>' +
      '<path d="M60 38c90-30 170 34 270 8s170-30 250-4c-10 60 14 120 0 196-80-26-160-16-250 6s-180-34-270-6z" fill="' + t.second + '" stroke="' + t.ink + '" stroke-width="6" stroke-linejoin="round"/>' +
      '<path d="M64 98c88-28 170 34 268 10s166-28 246-6M62 176c90-28 170 34 270 8s170-28 252-4" fill="none" stroke="#fff" stroke-width="16"/>' +
      '<circle cx="322" cy="146" r="66" fill="#fff" stroke="' + t.ink + '" stroke-width="5"/>' +
      '<g stroke="' + t.ink + '" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"><path d="M306 188v12M328 188v12" fill="none"/><path d="M270 150l22 6c4-14 22-20 36-14 4-26 42-28 46-2 2 30-20 52-50 52-28 0-46-16-54-42z" fill="#fff"/><path d="M294 158c6 18 28 20 40 4-10-2-20-8-24-14-8 0-14 4-16 10z" fill="' + t.soft + '"/><path d="M373 138l20 5-19 8z" fill="#FFB020"/><circle cx="358" cy="139" r="3" fill="' + t.ink + '" stroke="none"/><path d="M330 130c0-18 34-22 42-2z" fill="' + t.main + '"/><path d="M330 131l-14 8" fill="none"/></g>';
  }
  function dinoArt(t) {
    return '<rect width="640" height="320" fill="#EAF6E0"/><circle cx="560" cy="66" r="34" fill="#FFD96B"/><path d="M0 230c80-70 150-60 220-20s170-60 260-10 130 10 170-10v140H0z" fill="#BFE0AE"/><path d="M0 268c120-34 230 10 340-8s210-16 310 4v70H0z" fill="#94C98A"/>' + fern(70, 300, 6, '#4F9460', 2.300) + fern(590, 304, -8, '#4F9460', 2.500) + fern(120, 306, 26, '#6FB276', 1.600) +
      '<g stroke="' + t.ink + '" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"><path d="M232 222c-8-16 12-20 14-10M408 222c10-16-10-22-14-10" fill="#8CCB6F"/><path d="M256 238c-20-70 0-146 66-150 66 2 86 78 62 150z" fill="#8CCB6F"/><path d="M276 104l-10-20 24 8zM306 88l2-26 20 20zM346 92l20-20 6 28z" fill="#F08A3C"/><path d="M290 238c-8-30 2-54 32-54s38 24 30 54z" fill="#F2F7D9"/><circle cx="296" cy="142" r="15" fill="#fff"/><circle cx="350" cy="142" r="15" fill="#fff"/><circle cx="299" cy="145" r="7" fill="' + t.ink + '"/><circle cx="347" cy="145" r="7" fill="' + t.ink + '"/><path d="M302 172c10 12 32 12 42 0" fill="#FF9DBD"/><circle cx="278" cy="166" r="5" fill="#FF9DBD" stroke="none"/><circle cx="368" cy="166" r="5" fill="#FF9DBD" stroke="none"/><path d="M316 160h1M330 160h1" fill="none"/>' +
      '<path d="M216 214l24 20 20-22 24 24 22-24 24 24 24-24 22 22 24-22 24 20c2 62-46 90-104 90s-106-30-104-108z" fill="#FFF6E2"/><path d="M250 268h1M284 288h1M352 282h1M392 262h1" stroke="#E2B77D" stroke-width="16"/></g>';
  }
  function crownArt(t) {
    return '<rect width="640" height="320" fill="#F3E8D6"/><g stroke="#E2D0B4" stroke-width="3">' + [40, 80, 120, 160, 200].map(function (y) { return '<path d="M0 ' + y + 'h640"/>'; }).join('') + '</g><path d="M0 236h640v84H0z" fill="#B9835A"/><path d="M0 236h640" stroke="' + t.ink + '" stroke-width="5"/>' +
      '<g stroke="' + t.ink + '" stroke-width="5" stroke-linejoin="round"><path d="M196 236c0-22 248-22 248 0 6 26-254 26-248 0z" fill="#C2255C"/><path d="M212 220l-22-132 68 56 62-92 62 92 68-56-22 132c-50 20-166 20-216 0z" fill="#FFC93C"/><path d="M212 220c50 20 166 20 216 0l4-26c-56 20-168 20-224 0z" fill="#F2A71B"/><circle cx="190" cy="84" r="12" fill="#4A7BF0"/><circle cx="320" cy="50" r="14" fill="#FF6FA3"/><circle cx="450" cy="84" r="12" fill="#22B07F"/><path d="M320 132l10 20 22 3-16 16 4 22-20-10-20 10 4-22-16-16 22-3z" fill="#fff"/></g>' +
      '<g stroke="#fff" stroke-width="5" stroke-linecap="round"><path d="M120 90v24M108 102h24M530 60v20M520 70h20M560 150v16M552 158h16"/></g>' + lens(108, 214, 2.300, t);
  }
  function art(key) { var t = th(key); return key === 'pirates' ? flagArt(t) : key === 'dinosaurs' ? dinoArt(t) : crownArt(t); }

  /* ---- the map */
  var SPOT = [[120, 640], [270, 560], [130, 440], [300, 370], [470, 470], [590, 330], [420, 215], [560, 120]];
  function mapArt(d, secret) {   // secret = the circles stay empty, so the map doesn't tell the riddles' answers
    var t = th(d.key), s = '', path = 'M' + SPOT[0].join(' ');
    for (var i = 1; i < SPOT.length; i++) { var a = SPOT[i - 1], b = SPOT[i], mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, bend = i % 2 ? 26 : -26; path += 'Q' + (mx + bend) + ' ' + (my + bend) + ' ' + b.join(' '); }
    if (d.key === 'pirates') {
      s += '<rect width="690" height="740" rx="14" fill="#BFE1EE"/>';
      for (var w = 0; w < 13; w++) s += '<path d="' + wave(16 + (w * 53) % 40, 670, 30 + w * 57, 26, 7) + '" fill="none" stroke="#fff" stroke-width="2.500" opacity=".55" stroke-dasharray="52 60"/>';
      s += '<path d="M70 700c-40-70-20-120-30-190S20 330 90 300s90-20 120-90S330 60 430 50s190 0 210 80-20 130 6 210-30 150-90 200-90 30-150 90-240 130-336 70z" fill="#F6E3AE" stroke="#D9B871" stroke-width="7"/><path d="M96 668c-30-60-10-100-20-160s-10-150 40-172 100-24 130-90S350 90 440 82s150 6 166 60-18 120 6 190-30 130-80 172-90 34-146 88-210 120-290 76z" fill="#CFE3A4"/>';
      s += '<g stroke="' + t.ink + '" stroke-width="2.400" stroke-linejoin="round"><path d="M210 505c4-20 2-34-4-46" fill="none" stroke="#7A5136" stroke-width="7"/><path d="M206 460c-22-14-36-6-42 8 14-4 26-4 42-8zM206 460c22-14 36-6 42 8-14-4-26-4-42-8zM206 460c-6-22 4-34 18-38 0 14-4 26-18 38z" fill="#5FA56C"/></g>' + ship(86, 130, 1.350, t) + gull(200, 90, 1, t.ink) + gull(236, 118, .7, t.ink) + gull(640, 610, .9, t.ink);
      s += '<g transform="translate(608 676)" stroke="' + t.ink + '" stroke-width="2.200"><circle r="38" fill="#fff"/><path d="M0-32l8 24 24 8-24 8-8 24-8-24-24-8 24-8z" fill="' + t.second + '"/><text y="-42" text-anchor="middle" stroke="none" font-size="17" font-weight="800" fill="' + t.ink + '">N</text></g>';
    } else if (d.key === 'dinosaurs') {
      s += '<rect width="690" height="740" rx="14" fill="#E6F4D8"/><path d="M0 180c90-90 170-70 250-40S410 40 500 60s130 60 190 30V0H0z" fill="#CBE8E4"/><path d="M0 200c70-70 150-60 230-30s150-90 260-70 150 40 200 20v620H0z" fill="#CDE9B5"/><path d="M0 330c120-50 200 20 330-10s210-70 360-20v440H0z" fill="#B7DD9C"/><path d="M0 560c150-40 230 30 370 0s210-20 320 10v170H0z" fill="#A2D08A"/>';
      s += fern(40, 330, -4, '#4F9460', 1.500) + fern(660, 470, 6, '#4F9460', 1.700) + fern(400, 640, -10, '#5FA56C', 1.700) + fern(440, 655, 14, '#4F9460', 1.300) + fern(210, 250, 4, '#5FA56C', 1.300) + fern(640, 700, 2, '#4F9460', 1.900) + fern(30, 720, 10, '#4F9460', 1.800);
      s += '<g transform="translate(150 208)" stroke="' + t.ink + '" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"><path d="M-74 22c20 0 26-14 44-24 24-14 58-8 66 14 14-10 14-44 20-60 4-12 26-12 26 2 0 10-14 8-16 14-6 30-6 60-26 70l2 22H30l-4-16H-6l-4 16h-12l-2-20c-20 0-34-4-50-18z" fill="#7FC27A"/><circle cx="70" cy="-48" r="1.500" fill="' + t.ink + '"/><path d="M-22-2l6-12 10 8M4-10l8-12 8 12" fill="#F08A3C"/></g><circle cx="86" cy="66" r="26" fill="#FFD96B"/>';
    } else {
      s += '<rect width="690" height="740" rx="6" fill="#F7EEDF"/><g stroke="#E6D6BD" stroke-width="1.500">';
      for (var g = 1; g < 23; g++) s += '<path d="M' + g * 30 + ' 0v740"/>';
      for (g = 1; g < 25; g++) s += '<path d="M0 ' + g * 30 + 'h690"/>';
      s += '</g><g fill="#fff" fill-opacity=".72" stroke="' + t.ink + '" stroke-width="5" stroke-linejoin="round"><path d="M40 330h330v370H40z"/><path d="M370 330h280v370H370z"/><path d="M230 60h420v270H230z"/></g>';
      s += '<g stroke="#F7EEDF" stroke-width="9"><path d="M180 700h54M370 480v52M300 330h54M500 330h54"/></g><g fill="none" stroke="' + t.ink + '" stroke-width="2" stroke-dasharray="4 5"><path d="M180 700a54 54 0 0 1 54-54M370 532a52 52 0 0 0 52-52M300 330a54 54 0 0 0 54-54M554 330a54 54 0 0 0-54-54"/></g>' + lens(100, 140, 3, t);
      s += '<g transform="translate(588 640) rotate(-9)"><rect x="-46" y="-26" width="92" height="52" rx="4" fill="#fff" stroke="' + t.second + '" stroke-width="3"/><text y="7" text-anchor="middle" font-size="18" font-weight="800" fill="' + t.second + '">CASE 8</text></g>';
    }
    s += '<path d="' + path + '" fill="none" stroke="#fff" stroke-width="13" stroke-linecap="round" opacity=".85"/><path d="' + path + '" fill="none" stroke="' + t.main + '" stroke-width="5" stroke-linecap="round" stroke-dasharray="3 14"/>';
    SPOT.forEach(function (p, i) {
      var st = d.stops[i], below = p[1] < 640, name = esc(st.name), w = Math.max(74, st.name.length * 9.600 + 22);
      s += '<g transform="translate(' + p[0] + ' ' + p[1] + ')"><circle r="46" fill="#fff" stroke="' + t.main + '" stroke-width="4"/>' + (secret ? '' : '<g transform="translate(-31 -32) scale(.78)">' + place(st.place, t) + '</g>') +
        '<circle cx="-36" cy="-32" r="15" fill="' + t.main + '"/><text x="-36" y="-26" text-anchor="middle" font-size="17" font-weight="800" fill="#fff">' + (i + 1) + '</text>' +
        '<g transform="translate(0 ' + (below ? 62 : 60) + ')"><rect x="' + -w / 2 + '" y="-14" width="' + w + '" height="27" rx="13" fill="#fff" stroke="' + t.ink + '" stroke-width="1.500"/><text y="5" text-anchor="middle" font-size="15.500" font-weight="800" fill="' + t.ink + '">' + name + '</text></g></g>';
    });
    return svg(690, 740, s, 'pps-map');
  }

  /* ---- photo book borders */
  function bookFrame(d, h) {
    var a = d.accent, s = '<rect width="' + W + '" height="' + h + '" fill="' + d.paper + '"/>', i;
    if (d.motif === 'waves') { for (i = 0; i < 4; i++) s += '<path d="' + wave(-20 + i * 9, 740, h - 16 - i * 15, 34, 12) + '" fill="none" stroke="' + a + '" stroke-width="3" opacity="' + (.6 - i * .13) + '"/>'; s += '<path d="' + wave(-20, 740, 20, 34, 12) + '" fill="none" stroke="' + a + '" stroke-width="3" opacity=".35"/>' + gull(620, 66, 1.200, a) + gull(664, 92, .8, a); }
    else if (d.motif === 'ferns') { s += fern(26, h + 4, 10, a, 2.700) + fern(76, h + 8, 30, d.accent, 1.900) + fern(692, h + 4, -10, a, 2.700) + fern(640, h + 8, -30, a, 1.900); for (i = 0; i < 6; i++) s += foot(470 + i * 40, 34 + (i % 2) * 20, 82, a, 1).replace('<g ', '<g opacity=".45" '); }
    else if (d.motif === 'file') { s += '<path d="M0 0h230l22 34H718V' + h + 'H0z" fill="' + d.soft + '" opacity=".6"/><rect x="18" y="48" width="682" height="' + (h - 66) + '" fill="' + d.paper + '" stroke="' + a + '" stroke-width="2"/>'; }
    else if (d.motif === 'balloons') { [[40, 70, '#FF6FA3'], [92, 40, '#FFC234'], [676, 66, '#22B07F'], [628, 38, '#4A7BF0']].forEach(function (b) { s += '<path d="M' + b[0] + ' ' + (b[1] + 30) + 'c-9 26 10 44-3 74" fill="none" stroke="' + a + '" stroke-width="1.800" opacity=".6"/><ellipse cx="' + b[0] + '" cy="' + b[1] + '" rx="23" ry="28" fill="' + b[2] + '"/><path d="M' + (b[0] - 9) + ' ' + (b[1] - 12) + 'c2-5 5-7 9-7" stroke="#fff" stroke-width="3.500" fill="none" stroke-linecap="round" opacity=".8"/>'; }); s += '<path d="' + wave(0, 740, h - 18, 60, 22) + 'V' + h + 'H0z" fill="' + d.soft + '"/>'; }
    else { for (i = 0; i < 60; i++) { var x = (i * 173) % W, top = i % 2 ? 14 + (i * 29) % 30 : h - 14 - (i * 37) % 30; s += '<circle cx="' + x + '" cy="' + top + '" r="' + (2.500 + i % 4) + '" fill="' + ['#FF9DBD', '#FFC234', '#A9EED3', '#B6CBFF', a][i % 5] + '"/>'; } }
    return svg(W, h, s, 'pps-frame');
  }

  function topper(o, size) { return '<span class="pps-top" style="width:' + size + 'px">' + PH.topperSvg(o) + '</span>'; }
  function badge(k) {   // each story's own mark, on cards whose riddle should stay a riddle
    var t = th(k);
    return k === 'pirates' ? svg(80, 60, ship(40, 38, .8, t)) : k === 'dinosaurs' ? svg(80, 60, foot(34, 36, -14, t.main, 1.7) + foot(58, 26, 10, t.second, 1.2)) : svg(80, 60, lens(34, 24, 1.1, t));
  }
  function crew(members) {
    if (!members || !members.length) return '';
    return '<div class="pps-crew">' + PH.crewRoles(members).map(function (m) { return '<div>' + topper({ topper: m.badge, colour: PH.badgeColour(m.band) }, 62) + '<b>' + m.name + '</b><span>' + m.role + '</span><i></i></div>'; }).join('') + '</div>';
  }
  var tick = '<span class="pps-tick"></span>';

  var S = {
    qr: function (d) {
      return { theme: d.theme, html: '<div class="pps-mid"><h1>' + esc(d.title) + '</h1><p class="pps-big">Scan to join the hunt</p><div class="pps-qr">' + PH.qrSvg(d.url) + '</div><p>or open <b>' + esc(d.site) + '</b>, press Join a hunt and type</p><p class="pps-code">' + esc(d.code) + '</p>' + (d.days ? '<p class="pps-small">' + esc(d.days) + '</p>' : '') + '</div>' };
    },
    team: function (d) {
      return { theme: d.theme, half: true, html: '<div class="pps-team"><div>' + topper(d.team, 150) + '<h1>' + esc(d.team.name) + '</h1></div><div class="pps-qr s">' + (d.url ? PH.qrSvg(d.url) : '') + '</div></div>' + crew(d.team.members) + (d.school ? '<p class="pps-line">Grown-up with this group: <i></i></p>' : '') +
        '<p class="pps-small">' + (d.url ? 'One tablet for the team. Scan the code and tap your animal.' : 'Read each task out loud, then find it together.') + (d.team.members && d.team.members.length ? ' Write a name next to each picture if you like.' : '') + '</p>' };
    },
    run: function (d) {
      return { theme: d.theme, html: '<h1>' + esc(d.title) + '</h1>' + (d.sub ? '<p class="pps-lead">' + esc(d.sub) + '</p>' : '') + '<table class="pps-run">' + d.rows.map(function (r) { return '<tr><th>' + esc(r.at) + '</th><td><b>' + esc(r.what) + '</b><br>' + esc(r.tip) + '</td></tr>'; }).join('') + '</table>' + '' };
    },
    prep: function (d) {
      return { theme: d.theme, html: '<h1>Put ready before the party</h1><ul class="pps-prep">' + d.items.map(function (p) { return '<li>' + tick + esc(p) + '</li>'; }).join('') + '</ul>' + (d.stop ? '<h2>Teams</h2><p>' + esc(d.stop) + '</p>' : '') };
    },
    tasks: function (d) {
      return { theme: d.theme, html: '<h1>' + esc(d.title) + '</h1><p class="pps-lead">' + esc(d.sub || 'Tick a candle for every one you find.') + '</p><ol class="pps-tasks' + (d.items.length > 8 ? ' tight' : '') + '">' + d.items.map(function (t, i) { return '<li>' + (t.img ? '<img src="' + esc(t.img) + '" alt="">' : '<span class="pps-n">' + (i + 1) + '</span>') + '<span>' + esc(t.text) + '</span><span class="pps-candle">' + svg(26, 54, '<rect x="8" y="20" width="10" height="32" rx="3" fill="#fff" stroke="' + INK + '" stroke-width="2"/><path d="M13 20v-5" stroke="' + INK + '" stroke-width="2"/><path d="M13 2c5 6 5 10 0 12-5-2-5-6 0-12z" fill="#fff" stroke="' + INK + '" stroke-width="1.600" stroke-dasharray="2.500 2"/>') + '</span></li>'; }).join('') + '</ol>' + (d.foot ? '<p class="pps-small">' + esc(d.foot) + '</p>' : '') };
    },
    bingo: function (d) {
      var cells = d.items.slice(), n = cells.length, x = d.seed || 1; for (var i = n - 1; i > 0; i--) { x = (x * 16807) % 2147483647; var j = x % (i + 1), c = cells[i]; cells[i] = cells[j]; cells[j] = c; }
      return { theme: d.theme, html: '<h1>' + esc(d.title) + '</h1><p class="pps-lead">Find them and tick them. A whole row is a BINGO!</p><div class="pps-bingo" style="grid-template-columns:repeat(' + d.cols + ',1fr)">' + cells.map(function (t) { return '<div>' + (t.img ? '<img src="' + esc(t.img) + '" alt="">' : '') + '<b>' + esc(t.text) + '</b></div>'; }).join('') + '</div>' };
    },
    story: function (d) {
      var p = d.pack; return { theme: p.key, html: '<h1>' + esc(p.title) + '</h1><p class="pps-lead">Read this aloud when everybody is sitting down.</p><div class="pps-say">' + br(p.opening) + '</div><div class="pps-art">' + svg(640, 320, art(p.key)) + '</div><h2>And when the last card is found</h2><div class="pps-say">' + br(p.ending) + '</div>' };
    },
    hide: function (d) {
      var p = d.pack; return { theme: p.key, html: '<h1>For the grown-up only</h1><p class="pps-lead">Read card 1 aloud to start. Hide the other cards like this, with ' + esc(p.piece) + ' next to each. It takes about five minutes.</p><table class="pps-run">' +
        '<tr><th>Card 1</th><td><b>Keep it in your hand</b><br>It sends them to the first place.</td></tr>' +
        p.stops.map(function (s, i) { return '<tr><th>' + (i < 7 ? 'Card ' + (i + 2) : 'The end') + '</th><td><b>' + esc(s.where) + '</b><br>' + (i < 7 ? 'with piece ' + (i + 1) : 'piece 8 waits here, with the diplomas') + ' (' + esc(s.name) + ')</td></tr>'; }).join('') + '</table><p class="pps-small">Is one of these places out of bounds in your home? Pick another and tell the children. Keep every hiding place at child height, and away from the kitchen, stairs and windows.</p>' };
    },
    clue: function (d) {
      var p = d.pack, t = th(p.key);
      return { theme: p.key, plain: true, html: [d.i, d.i + 1].map(function (i) { var s = p.stops[i]; if (!s) return ''; return '<div class="pps-card">' + frame(p.key, 440) + '<div class="pps-card-in"><span class="pps-no">' + (i + 1) + '</span><div class="pps-pic">' + (d.band === 'little' ? svg(80, 80, place(s.place, t)) : badge(p.key)) + '</div><div><h2>' + esc(s.name) + '</h2><p class="pps-riddle">' + esc(d.band === 'little' ? s.short : s.riddle) + '</p>' + (d.band === 'little' ? '' : '') + '</div></div>' + (d.band === 'little' ? '' : '<p class="pps-turn"><b>Stuck? Turn the card.</b> ' + esc(s.short) + '</p>') + '</div>'; }).join('') };
    },
    map: function (d) { return { theme: d.pack.key, plain: true, html: '<h1 class="pps-maph">' + esc(d.pack.title) + '</h1>' + mapArt(d.pack, d.band !== 'little') + '<p class="pps-small c">' + (d.band === 'little' ? 'Cross off each place when you have found its card.' : 'Found a card? Draw its hiding place in the circle.') + '</p>' }; },
    picture: function (d) {
      var p = d.pack, s = art(p.key), n = ''; for (var i = 0; i < 8; i++) n += '<g><circle cx="' + (i % 4 * 160 + 18) + '" cy="' + (Math.floor(i / 4) * 160 + 18) + '" r="13" fill="#fff" stroke="' + INK + '" stroke-width="2"/><text x="' + (i % 4 * 160 + 18) + '" y="' + (Math.floor(i / 4) * 160 + 24) + '" text-anchor="middle" font-size="16" font-weight="800" fill="' + INK + '">' + (i + 1) + '</text></g>';
      s += '<path d="M160 0v320M320 0v320M480 0v320M0 160h640" stroke="' + INK + '" stroke-width="2.500" stroke-dasharray="9 7"/><rect x="1" y="1" width="638" height="318" fill="none" stroke="' + INK + '" stroke-width="2.500" stroke-dasharray="9 7"/>' + n;
      return { theme: p.key, html: '<h1>Eight pieces</h1><p class="pps-lead">Cut along the dotted lines and hide one piece with each card. ' + esc(p.prop) + '</p><div class="pps-art cut">' + svg(640, 320, s) + '</div>' + '<h2>Badges for everybody</h2><div class="pps-badges">' + [0, 1, 2, 3, 4, 5].map(function () { return '<div>' + badge(p.key) + '<b>' + esc(p.crew) + '</b><i></i></div>'; }).join('') + '</div>' };
    },
    diploma: function (d) {
      var p = d.pack; return { theme: p.key, html: '<div class="pps-mid dip"><p class="pps-lead">This is to say that</p><p class="pps-name">' + (d.name ? esc(d.name) : '<i></i>') + '</p><p class="pps-lead">' + esc(p.diploma_text) + '.</p><div class="pps-art small">' + svg(640, 320, art(p.key)) + '</div><h1>' + esc(p.diploma) + '</h1><p class="pps-line two"><span>Date <i></i></span><span>Signed by a grown-up <i></i></span></p></div>' };
    },
    invite: function (d) {
      return { theme: d.theme, html: '<div class="pps-mid inv"><h1>' + esc(d.headline) + '</h1><div class="pps-facts">' + [['When', d.when], ['Where', d.place]].filter(function (x) { return x[1]; }).map(function (x) { return '<p><b>' + x[0] + '</b>' + esc(x[1]) + '</p>'; }).join('') + '</div>' + (d.note ? '<p class="pps-note">' + br(d.note) + '</p>' : '') + '<div class="pps-teaser"><span>Your first clue</span><p>' + br(d.teaser) + '</p></div>' + (d.url ? '<div class="pps-qr s">' + PH.qrSvg(d.url) + '</div><p class="pps-small c">The clue is behind this code too, until the party is over.</p>' : '') + '</div>' };
    },
    bookcover: function (d) {
      return { book: d.look, html: '<div class="pps-mid"><div class="pps-cake">' + PH.cakeSvg({ flavour: d.flavour, total: d.total, lit: d.total }) + '</div><h1>' + esc(d.title) + '</h1><p class="pps-big">' + esc(d.when) + '</p><p class="pps-note">' + br(d.thanks) + '</p></div>' };
    },
    book: function (d) {
      var ph = d.photos, n = ph.length;
      return { book: d.look, html: '<div class="pps-bookhead">' + topper(d.who, 84) + '<div><h1>' + esc(d.who.name) + '</h1><p class="pps-lead">' + esc(d.line) + '</p></div></div>' + '<div class="pps-photos n' + Math.min(9, n) + '">' + ph.map(function (p) { return '<figure><img src="' + esc(p.url) + '" alt="" onerror="this.parentNode.classList.add(\'gone\')"><figcaption>' + esc(p.name) + '</figcaption></figure>'; }).join('') + '</div>' + (n ? '' : '<p class="pps-note">' + esc(d.empty) + '</p>') + '<div class="pps-thanks"><p>' + br(d.thanks) + '</p>' + (d.award ? '<p class="pps-aw"><b>' + esc(d.award.title) + '</b><br>' + esc(d.award.why) + '</p>' : '') + '</div>' };
    }
  };
  PH.SHEETS = Object.keys(S);
  PH.themeArt = function (key) { return svg(640, 320, art(key)); };

  function build(list) {
    var out = '', half = '';
    list.forEach(function (d) {
      var f = S[d.type]; if (!f) return;
      var r = f(d), k = r.theme && THEME[r.theme] ? r.theme : 'party', t = THEME[k], b = r.book;
      var style = b ? '--p-main:' + b.accent + ';--p-ink:' + b.ink + ';--p-soft:' + b.soft + ';--p-paper:' + b.paper : '--p-main:' + t.main + ';--p-ink:' + t.ink + ';--p-soft:' + t.soft + ';--p-paper:' + t.paper;
      if (r.half) {   // two team cards share a page
        half += '<div class="pps-half" style="' + style + '">' + frame(k, 450) + '<div class="pps-in">' + r.html + '</div></div>';
        if ((half.match(/class="pps-half"/g) || []).length === 2) { out += page(half, 'halves', ''); half = ''; }
        return;
      }
      if (half) { out += page(half, 'halves', ''); half = ''; }
      out += page((b ? bookFrame(b, 920) : r.plain ? '' : frame(k)) + '<div class="pps-in' + (r.plain ? ' plain' : '') + (b ? ' bk' : '') + '">' + r.html + '</div>', d.type, style);
    });
    if (half) out += page(half, 'halves', '');
    return out;
  }
  function page(html, type, style) { return '<div class="pps-wrap"><section class="pps ppt-' + type + '" style="' + style + '">' + html + '</section></div>'; }

  PH.sheets = function (el, json) {
    if (!el) return 0;
    var list = typeof json === 'string' ? JSON.parse(json) : json;
    el.innerHTML = build(list); el.classList.add('pps-list');
    function fit() { el.querySelectorAll('.pps-wrap').forEach(function (w) { var k = w.clientWidth / W; if (k) { w.style.height = Math.round(920 * k) + 'px'; w.firstChild.style.transform = 'scale(' + k + ')'; } }); }
    fit(); if (el.__ro) el.__ro.disconnect(); el.__ro = new ResizeObserver(fit); el.__ro.observe(el);
    return el.querySelectorAll('.pps').length;
  };
  PH.printSheets = function (el) {
    var old = document.getElementById('pp-root'); if (old) old.remove();
    var root = document.createElement('div'); root.id = 'pp-root';
    el.querySelectorAll('.pps').forEach(function (s) { var c = s.cloneNode(true); c.style.transform = ''; root.appendChild(c); });
    document.body.appendChild(root); document.documentElement.classList.add('pp-printing');
    var imgs = Array.prototype.slice.call(root.querySelectorAll('img'));
    return Promise.all(imgs.map(function (i) { return i.complete ? 1 : new Promise(function (ok) { i.onload = i.onerror = ok; setTimeout(ok, 8000); }); })).then(function () {
      if (window.PH_NO_PRINT) return root.children.length;   // tests make a PDF themselves
      // phones open the print window a moment later and return at once, so the paper copy stays until printing is over
      var done = function () { window.removeEventListener('afterprint', done); if (root.isConnected) { document.documentElement.classList.remove('pp-printing'); root.remove(); } };
      window.addEventListener('afterprint', done); setTimeout(done, 120000);
      window.print();
      return root.children.length;
    });
  };
})();
