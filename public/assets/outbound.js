// Outbound click beacon. Loaded by the SPA and by every generated post page.
//
// A click that leaves shobyde.com posts one row to /api/out (the outbound
// worker, which writes it to Analytics Engine). Same-origin clicks, in-page
// anchors, and mailto/tel links are ignored. Respects Do Not Track and Global
// Privacy Control: with either switched on, nothing is sent.
(function () {
  var dnt = navigator.doNotTrack === '1' || window.doNotTrack === '1';
  var gpc = navigator.globalPrivacyControl === true;
  if (dnt || gpc) return;
  if (typeof navigator.sendBeacon !== 'function') return;

  function anchorOf(node) {
    while (node && node.nodeType !== 1) node = node.parentNode;
    while (node && node.tagName !== 'A') node = node.parentNode;
    return node;
  }

  function report(href) {
    var body = JSON.stringify({
      l: href,
      p: location.pathname,
      r: document.referrer || ''
    });
    try {
      // text/plain keeps this a simple request; the worker parses the body.
      navigator.sendBeacon('/api/out', new Blob([body], { type: 'text/plain' }));
    } catch (err) {
      /* tracking must never break a click */
    }
  }

  document.addEventListener(
    'click',
    function (event) {
      if (event.defaultPrevented) return;
      var a = anchorOf(event.target);
      if (!a || !a.getAttribute) return;
      var raw = a.getAttribute('href') || '';
      if (!raw || raw.charAt(0) === '#') return;
      var url;
      try {
        url = new URL(raw, location.href);
      } catch (err) {
        return;
      }
      if (url.protocol !== 'http:' && url.protocol !== 'https:') return;
      if (url.hostname === location.hostname) return;
      report(url.href);
    },
    true
  );
})();
