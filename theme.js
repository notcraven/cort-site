/* Light/dark theme.
   Follows the visitor's device setting. The header toggle overrides it for the
   rest of the visit only (sessionStorage), so nothing about the visit is kept
   after the tab closes. Loaded in <head> so the page never flashes the wrong theme. */
(function () {
  var root = document.documentElement;
  var KEY = 'cmc-theme';
  var mq = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;

  function chosen() {
    try { return sessionStorage.getItem(KEY); } catch (e) { return null; }
  }
  function apply(theme) {
    root.setAttribute('data-theme', theme);
    var btns = document.querySelectorAll('.theme-btn');
    for (var i = 0; i < btns.length; i++) {
      btns[i].setAttribute('aria-pressed', theme === 'dark' ? 'true' : 'false');
    }
  }

  apply(chosen() || (mq && mq.matches ? 'dark' : 'light'));

  if (mq) {
    var follow = function (e) { if (!chosen()) apply(e.matches ? 'dark' : 'light'); };
    if (mq.addEventListener) mq.addEventListener('change', follow); else if (mq.addListener) mq.addListener(follow);
  }

  document.addEventListener('DOMContentLoaded', function () {
    apply(root.getAttribute('data-theme'));
    var btns = document.querySelectorAll('.theme-btn');
    for (var i = 0; i < btns.length; i++) {
      btns[i].addEventListener('click', function () {
        var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
        apply(next);
        try { sessionStorage.setItem(KEY, next); } catch (e) {}
      });
    }
  });
})();
