/* ETouch Web Studio — contact form submit handler */
(function () {
  'use strict';

  var form = document.getElementById('contact-form');
  var status = document.getElementById('cf-status');
  if (!form || !status) return;

  var btn = form.querySelector('button[type="submit"]');
  var originalLabel = btn ? btn.textContent : '';

  function setStatus(msg, kind) {
    status.textContent = msg;
    status.className = 'form-status' + (kind ? ' ' + kind : '');
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();

    var data = {};
    var fd = new FormData(form);
    fd.forEach(function (v, k) { data[k] = v; });

    // Client-side check first, so obvious mistakes never hit the network.
    if (!String(data.name || '').trim()) { setStatus('Please add your name.', 'err'); return; }
    if (!String(data.email || '').trim()) { setStatus('Please add your email address.', 'err'); return; }
    if (!String(data.message || '').trim()) { setStatus('Please tell us a little about the project.', 'err'); return; }

    if (btn) { btn.disabled = true; btn.textContent = 'Sending…'; }
    setStatus('', '');

    fetch(form.getAttribute('data-endpoint') || '/api/contact', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    })
      .then(function (r) {
        return r.json().then(function (j) { return { ok: r.ok, body: j }; });
      })
      .then(function (res) {
        if (res.ok && res.body && res.body.ok) {
          setStatus(res.body.message || 'Thanks — we have your details.', 'ok');
          form.reset();
        } else {
          setStatus((res.body && res.body.error) || 'Something went wrong. Please try again.', 'err');
        }
      })
      .catch(function () {
        setStatus('Could not reach the server. Please check your connection and try again.', 'err');
      })
      .finally(function () {
        if (btn) { btn.disabled = false; btn.textContent = originalLabel; }
      });
  });
})();
