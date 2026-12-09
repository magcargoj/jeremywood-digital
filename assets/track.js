/* jeremywood.digital tracking: GA4 (consent mode v2), PostHog, first-touch UTMs, custom events.
   Both tools start with analytics storage denied/opted out and switch on only after "Accept".
   Add ?notrack=1 to any URL once to stop tracking your own visits in this browser (?notrack=0 undoes it). */
(function () {
  var GA_ID = 'G-DNJTR4388W';
  var PH_KEY = 'phc_xZz4QS6qdGHDMLe55WGUqhim4MUx5J85iDTURkvUj8rn';
  var CONSENT_KEY = 'jw_consent';

  function meta(n) {
    var m = document.querySelector('meta[name="' + n + '"]');
    return m ? m.getAttribute('content') : '';
  }

  /* ---- Own-visit exclusion ---- */
  var OFF = false;
  try {
    var qs = new URLSearchParams(location.search);
    if (qs.get('notrack') === '1') localStorage.setItem('jw_notrack', '1');
    if (qs.get('notrack') === '0') localStorage.removeItem('jw_notrack');
    OFF = localStorage.getItem('jw_notrack') === '1';
  } catch (e) {}

  /* ---- Newsletter form: submit in the background, then go to /thanks/ ---- */
  document.addEventListener('submit', function (ev) {
    var f = ev.target;
    if (!f.classList || !f.classList.contains('sub') || !window.fetch) return;
    ev.preventDefault();
    var done = function () { location.href = '/thanks/'; };
    fetch(f.action, { method: 'POST', mode: 'no-cors', body: new URLSearchParams(new FormData(f)) }).then(done, done);
  });

  if (OFF) {
    window.gtag = function () {};
    window.posthog = { capture: function () {}, register: function () {}, register_once: function () {}, opt_in_capturing: function () {} };
    return;
  }

  var group = meta('jw:content-group') || 'page';
  var slug = meta('jw:slug') || '';

  /* ---- GA4 with consent mode v2 (default denied) ---- */
  window.dataLayer = window.dataLayer || [];
  function gtag() { dataLayer.push(arguments); }
  window.gtag = gtag;
  var saved = null;
  try { saved = localStorage.getItem(CONSENT_KEY); } catch (e) {}
  gtag('consent', 'default', {
    analytics_storage: saved === 'granted' ? 'granted' : 'denied',
    ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied'
  });
  gtag('js', new Date());
  gtag('config', GA_ID, { content_group: group, page_slug: slug });
  var s = document.createElement('script');
  s.async = true;
  s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
  document.head.appendChild(s);

  /* ---- PostHog (opted out until consent) ---- */
  !function(t,e){var o,n,p,r;e.__SV||(window.posthog=e,e._i=[],e.init=function(i,s,a){function g(t,e){var o=e.split(".");2==o.length&&(t=t[o[0]],e=o[1]),t[e]=function(){t.push([e].concat(Array.prototype.slice.call(arguments,0)))}}(r=t.createElement("script")).type="text/javascript",r.async=!0,r.src=s.api_host+"/static/array.js",(p=t.getElementsByTagName("script")[0]).parentNode.insertBefore(r,p);var u=e;for(void 0!==a?u=e[a]=[]:a="posthog",u.people=u.people||[],u.toString=function(t){var e="posthog";return"posthog"!==a&&(e+="."+a),t||(e+=" (stub)"),e},u.people.toString=function(){return u.toString(1)+".people (stub)"},o="capture identify alias people.set people.set_once set_config register register_once unregister opt_out_capturing has_opted_out_capturing opt_in_capturing reset isFeatureEnabled onFeatureFlags getFeatureFlag getFeatureFlagPayload reloadFeatureFlags group updateEarlyAccessFeatureEnrollment getActiveMatchingSurveys getSurveys getNextSurveyStep onSessionId".split(" "),n=0;n<o.length;n++)g(u,o[n]);e._i.push([i,s,a])},e.__SV=1)}(document,window.posthog||[]);
  posthog.init(PH_KEY, {
    api_host: 'https://us.i.posthog.com',
    person_profiles: 'identified_only',
    opt_out_capturing_by_default: true
  });
  posthog.register({ content_group: group, page_slug: slug });
  if (saved === 'granted') posthog.opt_in_capturing();

  /* ---- First-touch UTMs (kept in localStorage, sent to PostHog) ---- */
  try {
    var q = new URLSearchParams(location.search), utm = {}, has = false;
    ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'].forEach(function (k) {
      if (q.get(k)) { utm[k] = q.get(k).toLowerCase(); has = true; }
    });
    var first = JSON.parse(localStorage.getItem('jw_first_touch') || 'null');
    if (!first && has) { first = utm; localStorage.setItem('jw_first_touch', JSON.stringify(first)); }
    if (first) {
      var props = {};
      Object.keys(first).forEach(function (k) { props['first_' + k] = first[k]; });
      posthog.register_once(props);
    }
  } catch (e) {}

  /* ---- Events ---- */
  function track(name, params) {
    gtag('event', name, params || {});
    posthog.capture(name, params || {});
  }
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('a[href]');
    if (!a) return;
    var href = a.getAttribute('href');
    if (href.indexOf('mailto:') === 0) {
      track('generate_lead', { method: 'email' });
    } else if (/^https?:\/\//.test(href) && a.hostname !== location.hostname) {
      /* GA4 Enhanced measurement already records outbound clicks as "click", so send to PostHog only. */
      posthog.capture('click', { link_url: a.href, link_domain: a.hostname, outbound: true });
    } else if (/\.(csv|pdf|xlsx?|zip)$/i.test(a.pathname)) {
      /* GA4 Enhanced measurement records file_download; mirror it to PostHog only. */
      posthog.capture('file_download', { file_name: a.pathname.split('/').pop(), link_url: a.href });
    }
  });

  /* Subscribe conversion: counted once per browser session on the /thanks/ page. */
  if (location.pathname.replace(/\/$/, '') === '/thanks') {
    try {
      if (!sessionStorage.getItem('jw_signup_sent')) {
        sessionStorage.setItem('jw_signup_sent', '1');
        track('sign_up', { method: 'newsletter' });
      }
    } catch (e) { track('sign_up', { method: 'newsletter' }); }
  }

  /* ---- Consent banner ---- */
  function grant() {
    try { localStorage.setItem(CONSENT_KEY, 'granted'); } catch (e) {}
    gtag('consent', 'update', { analytics_storage: 'granted' });
    posthog.opt_in_capturing();
  }
  function deny() {
    try { localStorage.setItem(CONSENT_KEY, 'denied'); } catch (e) {}
  }
  if (!saved) {
    document.addEventListener('DOMContentLoaded', function () {
      var b = document.getElementById('consent');
      if (!b) return;
      b.style.display = 'block';
      b.querySelector('.yes').onclick = function () { grant(); b.style.display = 'none'; };
      b.querySelector('.no').onclick = function () { deny(); b.style.display = 'none'; };
    });
  }
})();
