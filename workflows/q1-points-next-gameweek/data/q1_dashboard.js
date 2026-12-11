// Q1 dashboard: source for the Generic JavaScript View node "Q1 dashboard".
// The node holds a copy of this code; edit here, then paste into the node.
(function () {
  var cols = knimeDataTable.getColumnNames();
  var rows = knimeDataTable.getRows().map(function (r) {
    var o = {};
    cols.forEach(function (c, i) { o[c] = r.data[i]; });
    return o;
  });

  var MODELS = [
    { key: 'A', name: 'Model A', label: 'Model A (main model)', blurb: 'Our main model. Learned from the 2017/18 season, tested on all of 2018/19 (37 gameweeks). Uses FPL data only.' },
    { key: 'B', name: 'Model B', blurb: 'Learned from 2017/18 gameweeks 2 to 28, tested on gameweeks 29 to 38. Adds match-event data (Wyscout).' },
    { key: 'L', name: 'Simple linear model', blurb: 'Same weeks as model B. A simpler model that adds up the effect of 12 inputs.' }
  ];
  var SHAPE = [['GK', 1], ['DEF', 4], ['MID', 4], ['FWD', 2]];
  var POS_NAME = { GK: 'Goalkeeper', DEF: 'Defender', MID: 'Midfielder', FWD: 'Forward' };

  function num(x) { return typeof x === 'number' && isFinite(x); }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function f1(x) { return num(x) ? x.toFixed(1) : '–'; }
  function f0(x) { return num(x) ? String(Math.round(x)) : '–'; }

  // Pick a 4-4-2 from players with a fixture who average 60+ minutes over the last 5 gameweeks.
  // Highest forecast captains; captain points count twice. Same rules as analysis/q1_score_442.py.
  function pickTeam(players, key) {
    var pool = players.filter(function (r) { return r.next_n_fix > 0 && r.minutes_last5 >= 60 && num(r[key]); })
      .sort(function (a, b) { return b[key] - a[key] || a.element - b.element; });
    var team = [];
    SHAPE.forEach(function (s) { team = team.concat(pool.filter(function (r) { return r.position === s[0]; }).slice(0, s[1])); });
    var captain = team.slice().sort(function (a, b) { return b[key] - a[key] || a.element - b.element; })[0];
    var points = team.reduce(function (t, r) { return t + r.target_points_next; }, 0) + (captain ? captain.target_points_next : 0);
    var forecast = team.reduce(function (t, r) { return t + r[key]; }, 0) + (captain ? captain[key] : 0);
    return { team: team, captain: captain, points: points, forecast: forecast };
  }

  // Precompute every model's weeks.
  var data = {};
  MODELS.forEach(function (m) {
    var mine = rows.filter(function (r) { return r.method === m.key && num(r.target_points_next); });
    var byWeek = {};
    mine.forEach(function (r) { (byWeek[r.next_gw] = byWeek[r.next_gw] || []).push(r); });
    var weeks = Object.keys(byWeek).map(Number).sort(function (a, b) { return a - b; });
    var results = weeks.map(function (w) {
      return { gw: w, model: pickTeam(byWeek[w], 'pred_points_next'), base: pickTeam(byWeek[w], 'baseline_points_next') };
    });
    var miss = 0, missBase = 0;
    mine.forEach(function (r) {
      miss += Math.abs(r.pred_points_next - r.target_points_next);
      missBase += Math.abs(r.baseline_points_next - r.target_points_next);
    });
    data[m.key] = {
      season: mine.length ? mine[0].season : '', weeks: weeks, byWeek: byWeek, results: results, rows: mine.length,
      miss: miss / mine.length, missBase: missBase / mine.length
    };
  });

  var state = { model: 'A', gw: null };

  document.body.innerHTML =
    '<main>' +
    '<header><h1>Who should I pick next gameweek?</h1>' +
    '<p>Each week the model forecasts every player\'s points for the next gameweek and picks a team: ' +
    'a 4-4-2 of players who have played at least 60 minutes a game recently, with the top forecast as captain (captain points count double). ' +
    'It is compared with a <b>simple pick</b>: the same rules, but ranking players by their average points over the last 5 gameweeks.</p></header>' +
    '<div class="controls"><label>Model <select id="model"></select></label>' +
    '<label>Gameweek <select id="gw"></select></label></div>' +
    '<p id="blurb" class="blurb"></p>' +
    '<section class="cards" id="cards"></section>' +
    '<section class="panel"><h2 id="teamsTitle"></h2><div class="teams" id="teams"></div></section>' +
    '<section class="panel"><h2>Team points every gameweek</h2><p class="sub">Actual points scored by the model\'s team and the simple pick\'s team, captain doubled.</p><div id="weekly"></div></section>' +
    '<section class="panel"><h2>Do higher forecasts mean more points?</h2><p class="sub">Players grouped by their forecast. Bars show the points they actually scored on average. Players with no fixture or few recent minutes are included.</p><div id="bands"></div></section>' +
    '</main>';

  var modelSel = document.getElementById('model');
  modelSel.innerHTML = MODELS.map(function (m) { return '<option value="' + m.key + '">' + esc(m.label || m.name) + '</option>'; }).join('');
  modelSel.onchange = function () { state.model = modelSel.value; state.gw = null; render(); };
  document.getElementById('gw').onchange = function (e) { state.gw = Number(e.target.value); renderWeek(); };

  function render() {
    var m = MODELS.filter(function (x) { return x.key === state.model; })[0];
    var d = data[state.model];
    if (state.gw === null) state.gw = d.weeks[d.weeks.length - 1];
    document.getElementById('blurb').textContent = m.blurb;
    document.getElementById('gw').innerHTML = d.weeks.map(function (w) {
      return '<option value="' + w + '"' + (w === state.gw ? ' selected' : '') + '>GW' + w + ' ' + esc(d.season) + '</option>';
    }).join('');

    var tot = 0, totBase = 0, wins = 0;
    d.results.forEach(function (r) { tot += r.model.points; totBase += r.base.points; if (r.model.points > r.base.points) wins++; });
    var n = d.results.length;
    document.getElementById('cards').innerHTML =
      card(f1(tot / n), 'points per gameweek from the model\'s team', 'Simple pick: ' + f1(totBase / n)) +
      card(f0(tot - totBase), 'extra points over ' + n + ' gameweeks', 'Model ' + f0(tot) + ' against simple pick ' + f0(totBase)) +
      card(wins + ' of ' + n, 'gameweeks where the model\'s team beat the simple pick', '') +
      card(f1(d.miss), 'points: average miss of a forecast for one player', 'Simple pick misses by ' + f1(d.missBase));
    renderWeek();
    drawWeekly(d);
    drawBands(d);
  }

  function card(big, label, note) {
    return '<div class="card"><div class="big">' + big + '</div><div>' + esc(label) + '</div>' + (note ? '<div class="note">' + esc(note) + '</div>' : '') + '</div>';
  }

  function teamTable(title, t, key) {
    var body = t.team.map(function (r) {
      var cap = r === t.captain;
      return '<tr' + (cap ? ' class="cap"' : '') + '><td>' + r.position + '</td><td class="name">' + esc(r.web_name) + (cap ? ' <span class="tag">Captain</span>' : '') +
        '</td><td>' + f1(r[key]) + '</td><td>' + f0(r.target_points_next) + '</td></tr>';
    }).join('');
    return '<div class="team"><h3>' + esc(title) + '</h3><table><thead><tr><th></th><th class="name">Player</th><th>Forecast</th><th>Scored</th></tr></thead><tbody>' +
      body + '</tbody></table><p class="total">Team scored <b>' + f0(t.points) + '</b> points (forecast ' + f1(t.forecast) + ')</p></div>';
  }

  function renderWeek() {
    var d = data[state.model];
    var r = d.results.filter(function (x) { return x.gw === state.gw; })[0];
    if (!r) return;
    document.getElementById('teamsTitle').textContent = 'Teams picked for GW' + state.gw + ' (picked at the end of GW' + (state.gw - 1) + ')';
    document.getElementById('teams').innerHTML =
      teamTable(MODELS.filter(function (x) { return x.key === state.model; })[0].name + '\'s team', r.model, 'pred_points_next') +
      teamTable('Simple pick\'s team', r.base, 'baseline_points_next');
  }

  // Small SVG charts, no external libraries.
  function drawWeekly(d) {
    var W = 900, H = 260, L = 44, R = 12, T = 14, B = 34;
    var res = d.results, n = res.length;
    var max = Math.max.apply(null, res.map(function (r) { return Math.max(r.model.points, r.base.points); })) * 1.1;
    var x = function (i) { return L + (n === 1 ? 0 : i * (W - L - R) / (n - 1)); };
    var y = function (v) { return T + (H - T - B) * (1 - v / max); };
    var line = function (k) { return res.map(function (r, i) { return (i ? 'L' : 'M') + x(i).toFixed(1) + ',' + y(r[k].points).toFixed(1); }).join(''); };
    var g = '';
    for (var v = 0; v <= max; v += 20) g += '<line x1="' + L + '" x2="' + (W - R) + '" y1="' + y(v) + '" y2="' + y(v) + '" class="grid"/><text x="' + (L - 6) + '" y="' + (y(v) + 4) + '" class="ax" text-anchor="end">' + v + '</text>';
    var step = n > 20 ? 4 : 1;
    res.forEach(function (r, i) { if (i % step === 0) g += '<text x="' + x(i) + '" y="' + (H - 12) + '" class="ax" text-anchor="middle">' + r.gw + '</text>'; });
    var dots = res.map(function (r, i) {
      return '<circle cx="' + x(i) + '" cy="' + y(r.model.points) + '" r="3.5" class="m"><title>GW' + r.gw + ': model ' + f0(r.model.points) + ', simple pick ' + f0(r.base.points) + '</title></circle>';
    }).join('');
    document.getElementById('weekly').innerHTML =
      '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img">' + g +
      '<path d="' + line('base') + '" class="lb"/><path d="' + line('model') + '" class="lm"/>' + dots +
      '<text x="' + ((L + W - R) / 2) + '" y="' + (H - 1) + '" class="ax" text-anchor="middle">Gameweek</text></svg>' +
      '<div class="legend"><span class="km"></span>Model\'s team <span class="kb"></span>Simple pick\'s team</div>';
  }

  function drawBands(d) {
    var bands = [[-99, 1, 'under 1'], [1, 2, '1 to 2'], [2, 3, '2 to 3'], [3, 4, '3 to 4'], [4, 5, '4 to 5'], [5, 99, '5 or more']];
    var all = [];
    d.weeks.forEach(function (w) { all = all.concat(d.byWeek[w]); });
    var stats = bands.map(function (b) {
      var g = all.filter(function (r) { return r.pred_points_next >= b[0] && r.pred_points_next < b[1]; });
      var s = g.reduce(function (t, r) { return t + r.target_points_next; }, 0);
      return { label: b[2], n: g.length, avg: g.length ? s / g.length : 0 };
    });
    var W = 900, H = 240, L = 44, T = 14, B = 46, bw = (W - L - 20) / stats.length;
    var max = Math.max.apply(null, stats.map(function (s) { return s.avg; })) * 1.2 || 1;
    var y = function (v) { return T + (H - T - B) * (1 - v / max); };
    var svg = '';
    stats.forEach(function (s, i) {
      var x0 = L + i * bw + bw * 0.2;
      svg += '<rect x="' + x0 + '" y="' + y(s.avg) + '" width="' + (bw * 0.6) + '" height="' + (y(0) - y(s.avg)) + '" class="bar"><title>' + s.n + ' players</title></rect>' +
        '<text x="' + (x0 + bw * 0.3) + '" y="' + (y(s.avg) - 5) + '" text-anchor="middle" class="val">' + f1(s.avg) + '</text>' +
        '<text x="' + (x0 + bw * 0.3) + '" y="' + (H - 26) + '" text-anchor="middle" class="ax">' + s.label + '</text>' +
        '<text x="' + (x0 + bw * 0.3) + '" y="' + (H - 12) + '" text-anchor="middle" class="ax faint">' + s.n.toLocaleString() + ' players</text>';
    });
    svg += '<line x1="' + L + '" x2="' + (W - 20) + '" y1="' + y(0) + '" y2="' + y(0) + '" class="grid"/>';
    document.getElementById('bands').innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img">' + svg +
      '</svg><p class="sub">Forecast points (groups along the bottom) against average points actually scored (bars).</p>';
  }

  render();
})();
