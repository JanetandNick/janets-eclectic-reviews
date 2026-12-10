// Search for Janet's Eclectic Reviews. Reads /search-index.json, which build.py writes.
(function () {
  var box = document.getElementById('q2');
  var status = document.getElementById('search-status');
  var out = document.getElementById('search-results');
  if (!box || !out) return;
  var index = null;

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  function norm(s) {
    return String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/['’]/g, '');
  }
  function stars(n) {
    if (n === null || n === undefined) return '';
    return '<span class="rating" role="img" aria-label="' + n + ' out of 5">' +
      '★'.repeat(n) + '☆'.repeat(5 - n) + '</span>';
  }
  function score(r, words) {
    var total = 0;
    for (var i = 0; i < words.length; i++) {
      var w = words[i], s = 0;
      if (r._t.indexOf(w) !== -1) s += 6;
      if (r._s.indexOf(w) !== -1) s += 4;
      if (r._w.indexOf(w) !== -1) s += 2;
      if (r._x.indexOf(w) !== -1) s += 1;
      if (!s) return 0; // every word must appear somewhere
      total += s;
    }
    return total;
  }
  function run() {
    var q = box.value.trim();
    var words = norm(q).split(/\s+/).filter(Boolean);
    if (!words.length) {
      out.innerHTML = '';
      status.textContent = 'Type a word or two to search every review.';
      return;
    }
    var hits = [];
    index.forEach(function (r) {
      var s = score(r, words);
      if (s) hits.push([s, r]);
    });
    hits.sort(function (a, b) { return b[0] - a[0]; });
    status.textContent = hits.length
      ? hits.length + (hits.length === 1 ? ' review mentions ' : ' reviews mention ') + '“' + q + '”.'
      : 'No review mentions “' + q + '”. Try a shorter word, or one word at a time.';
    out.innerHTML = hits.length ? '<ol class="items">' + hits.map(function (h) {
      var r = h[1];
      return '<li class="item sec-' + r.c + '">' +
        '<time class="item-date">' + esc(r.d) + '</time>' +
        '<div class="item-body"><h2 class="item-title"><a href="' + r.u + '">' + esc(r.t) + '</a></h2>' +
        (r.s ? '<p class="item-sub">' + esc(r.s) + '</p>' : '') +
        '<span class="item-section">' + esc(r.w) + '</span>' + stars(r.r) +
        '<p class="item-summary">' + esc(r.m) + '</p></div></li>';
    }).join('') + '</ol>' : '';
  }

  var q0 = new URLSearchParams(location.search).get('q') || '';
  box.value = q0;
  var top = document.getElementById('q');
  if (top) top.value = q0;

  fetch('/search-index.json').then(function (r) { return r.json(); }).then(function (data) {
    index = data.map(function (r) {
      r._t = norm(r.t); r._s = norm(r.s); r._w = norm(r.w); r._x = norm(r.x);
      return r;
    });
    run();
    box.addEventListener('input', run);
    box.form.addEventListener('submit', function (e) {
      e.preventDefault();
      history.replaceState(null, '', '/search/?q=' + encodeURIComponent(box.value.trim()));
      run();
    });
  }).catch(function () {
    status.textContent = 'Search could not load. Refresh the page to try again.';
  });
})();
