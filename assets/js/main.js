/* Demo Plumbing Co. - navigation + contact form validation. No dependencies. */
(function () {
  document.documentElement.classList.add('js');
  var btn = document.querySelector('.nav-btn'), nav = document.getElementById('site-nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) { nav.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); btn.focus(); }
    });
  }

  var form = document.getElementById('enquiry-form');
  if (!form) return;
  var result = document.getElementById('form-result');

  // Rules per field. UK phone: 10-11 digits once spaces/+44 are stripped.
  var rules = {
    name: function (v) { return v.trim().length < 2 ? 'Enter your name.' : ''; },
    email: function (v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim()) ? '' : 'Enter an email address like name@example.co.uk.'; },
    phone: function (v) { var d = v.replace(/[\s()-]/g, '').replace(/^\+44/, '0'); return /^0\d{9,10}$/.test(d) ? '' : 'Enter a UK phone number, for example 01632 960123.'; },
    service: function (v) { return v ? '' : 'Choose the service you need.'; },
    message: function (v) { return v.trim().length < 10 ? 'Tell us a little about the job (at least 10 characters).' : ''; }
  };

  function check(el) {
    var msg = rules[el.name] ? rules[el.name](el.value) : '';
    var wrap = el.closest('.field'), err = wrap.querySelector('.err');
    err.textContent = msg;
    wrap.classList.toggle('bad', !!msg);
    el.setAttribute('aria-invalid', msg ? 'true' : 'false');
    return !msg;
  }

  Array.prototype.forEach.call(form.elements, function (el) {
    if (!rules[el.name]) return;
    el.addEventListener('blur', function () { check(el); });
    el.addEventListener('input', function () { if (el.getAttribute('aria-invalid') === 'true') check(el); });
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    result.hidden = true;
    var firstBad = null;
    Array.prototype.forEach.call(form.elements, function (el) {
      if (rules[el.name] && !check(el) && !firstBad) firstBad = el;
    });
    if (firstBad) { firstBad.focus(); return; }
    // FRONTEND ONLY: nothing is sent anywhere. Real submission is built in a later phase.
    result.hidden = false;
    result.focus();
  });
})();
