/* mandi.niveshsahayak.in/prices/: today's mandi prices by state and crop (gov-data, 3 Dec 2026). Reads /prices/index.json and
   /prices/<state>.json written each day by scripts/fetch_mandi.py from Agmarknet's data on data.gov.in (Government Open Data
   License - India). Designed & Developed by: Nivesh Sahayak (https://www.niveshsahayak.in/) */
(function () {
  'use strict';
  function $(s, r) { return (r || document).querySelector(s); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var M = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  function day(d) { return d ? +d.slice(8, 10) + ' ' + M[+d.slice(5, 7) - 1] + ' ' + d.slice(0, 4) : ''; }
  function rs(n) { return n == null ? '' : '₹' + Math.round(n).toLocaleString('en-IN'); }
  function go() {
    var box = $('[data-mp]'); if (!box) return;
    var st = $('[data-mp-st]', box), q = $('[data-mp-q]', box), out = $('[data-mp-out]', box), info = $('[data-mp-info]', box), cur = null;
    function draw() {
      if (!cur) return;
      var w = (q.value || '').toLowerCase().trim(), L = cur.rows.filter(function (r) { return !w || (r[2] + ' ' + r[3] + ' ' + r[0] + ' ' + r[1]).toLowerCase().indexOf(w) >= 0; });
      info.textContent = cur.state + ': ' + L.length + ' of ' + cur.rows.length + ' prices, arrivals of ' + day(cur.date) + '. Rs per quintal (100 kg).';
      out.innerHTML = L.length ? '<div class="tbl-wrap"><table class="tbl"><thead><tr><th>Crop</th><th>Market</th><th class="n">Lowest</th><th class="n">Highest</th><th class="n">Most sold at</th></tr></thead><tbody>' +
        L.slice(0, 400).map(function (r) { return '<tr><td><b>' + esc(r[2]) + '</b>' + (r[3] && r[3] !== r[2] ? '<br><span class="soft">' + esc(r[3]) + (r[4] ? ', ' + esc(r[4]) : '') + '</span>' : '') + '</td><td>' + esc(r[0]) + '<br><span class="soft">' + esc(r[1]) + '</span></td><td class="n">' + rs(r[6]) + '</td><td class="n">' + rs(r[7]) + '</td><td class="n"><b>' + rs(r[8]) + '</b></td></tr>'; }).join('') +
        '</tbody></table></div>' : '<p class="note">No price for that word in this state today.</p>';
    }
    function load(slug) {
      out.innerHTML = '<div class="shim" style="height:120px"></div>';
      fetch('/prices/' + slug + '.json').then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) { cur = j; draw(); try { localStorage.setItem('ns-mandi-st', slug); } catch (e) {} })
        .catch(function () { out.innerHTML = '<p class="note">The prices did not load. Check your internet connection.</p>'; });
    }
    fetch('/prices/index.json').then(function (r) { return r.json(); }).then(function (I) {
      var saved = ''; try { saved = localStorage.getItem('ns-mandi-st') || ''; } catch (e) {}
      st.innerHTML = I.states.map(function (s) { return '<option value="' + esc(s[0]) + '">' + esc(s[1]) + ' (' + s[2] + ')</option>'; }).join('');
      if (saved && I.states.some(function (s) { return s[0] === saved; })) st.value = saved;
      var dt = $('[data-mp-date]'); if (dt) dt.textContent = day(I.date);
      load(st.value);
    }).catch(function () { out.innerHTML = '<p class="note">The prices did not load. Check your internet connection.</p>'; });
    st.addEventListener('change', function () { load(st.value); });
    q.addEventListener('input', draw);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
})();
