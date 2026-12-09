/* UTM link builder: runs entirely in the browser. */
(function () {
  var ids = ['base', 'source', 'medium', 'campaign', 'content', 'term'];
  var el = {};
  ids.forEach(function (k) { el[k] = document.getElementById('u_' + k); });
  var out = document.getElementById('u_out');
  var msg = document.getElementById('u_msg');

  function clean(v) {
    return (v || '').trim().toLowerCase().replace(/\s+/g, '-');
  }

  function build() {
    var base = (el.base.value || '').trim();
    if (!base) { out.value = ''; return; }
    var url;
    try { url = new URL(base); } catch (e) { out.value = 'Enter a full URL starting with https://'; return; }
    ['source', 'medium', 'campaign', 'content', 'term'].forEach(function (k) {
      var v = clean(el[k].value);
      if (v) url.searchParams.set('utm_' + k, v); else url.searchParams.delete('utm_' + k);
    });
    out.value = url.toString();
  }

  ids.forEach(function (k) {
    el[k].addEventListener('input', build);
    el[k].addEventListener('change', build);
  });

  document.getElementById('u_copy').addEventListener('click', function () {
    if (!out.value || out.value.indexOf('http') !== 0) return;
    var done = function () {
      msg.textContent = 'Copied';
      if (window.posthog) posthog.capture('utm_link_copied');
      if (window.gtag) gtag('event', 'utm_link_copied');
      setTimeout(function () { msg.textContent = ''; }, 2000);
    };
    if (navigator.clipboard) navigator.clipboard.writeText(out.value).then(done);
    else { out.select(); document.execCommand('copy'); done(); }
  });
})();
