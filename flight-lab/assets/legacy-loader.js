/* Load the historical display only when its catalogue is requested.
   The data and its scientific provenance are unchanged. */
(function (global) {
  'use strict';
  var pending = null;
  var state = 'idle';
  var root = document.getElementById('earlier-terminal-catalogue');
  var content = document.getElementById('legacy-viewer-content');
  var message = document.getElementById('legacy-load-message');
  var retry = document.getElementById('legacy-load-retry');
  var status = document.getElementById('legacy-load-status');
  if (!root || !content || !message || !retry || !status) return;

  function script(src) {
    return new Promise(function (resolve, reject) {
      var node = document.createElement('script');
      node.src = src;
      node.async = true;
      node.dataset.atlasLegacy = 'true';
      node.onload = resolve;
      node.onerror = function () { node.remove(); reject(new Error('Historical display file could not load.')); };
      document.head.appendChild(node);
    });
  }
  function load() {
    if (state === 'ready') return Promise.resolve();
    if (pending) return pending;
    state = 'loading';
    root.setAttribute('aria-busy', 'true');
    status.hidden = false;
    retry.hidden = true;
    message.textContent = 'Loading the 12 November saved catalogue. The current cruise results remain available in the other tab.';
    pending = Promise.resolve()
      .then(function () { return global.MH370_DATA ? undefined : script('flight-lab/assets/data.js'); })
      .then(function () {
        if (!global.MH370_DATA) throw new Error('Historical data is unavailable.');
        return global.FLIGHT_LAB ? undefined : script('flight-lab/assets/app.js?v=readouts-1');
      })
      .then(function () {
        if (!global.FLIGHT_LAB) throw new Error('Historical viewer is unavailable.');
        state = 'ready';
        content.hidden = false;
        status.hidden = true;
        root.setAttribute('aria-busy', 'false');
        if (!root.hidden) global.dispatchEvent(new Event('resize'));
      })
      .catch(function (error) {
        state = 'error';
        pending = null;
        root.setAttribute('aria-busy', 'false');
        message.textContent = 'The earlier catalogue could not load. Try again, return to the current cruise catalogue, or use the offline viewer download.';
        retry.hidden = false;
        throw error;
      });
    return pending;
  }
  retry.addEventListener('click', function () { load().catch(function () {}); });
  global.ATLAS_LEGACY = {load: load, getState: function () { return state; }};
})(window);
