// Menu mobile, en-tête au défilement, apparitions, galerie, formulaire de devis avec photos.
(function () {
  var d = document;
  // Menu mobile
  var btn = d.querySelector('header .mobile'), menu = d.getElementById('menu');
  if (btn && menu) btn.addEventListener('click', function () {
    var open = menu.classList.toggle('open');
    btn.setAttribute('aria-expanded', open);
    btn.setAttribute('aria-label', open ? 'Fermer le menu' : 'Ouvrir le menu');
  });
  // En-tête compact
  var head = d.getElementById('top');
  var onScroll = function () { head && head.classList.toggle('scrolled', scrollY > 30); };
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
  // Apparitions discrètes
  var els = d.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var io = new IntersectionObserver(function (en) {
      en.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    els.forEach(function (el) { io.observe(el); });
  } else els.forEach(function (el) { el.classList.add('in'); });
  // Galerie : zoom
  var dlg = d.getElementById('photo');
  if (dlg) {
    d.querySelectorAll('.gallery .zoom').forEach(function (b) {
      b.addEventListener('click', function () {
        var im = dlg.querySelector('img'), src = b.querySelector('img');
        im.src = b.dataset.full; im.alt = src.alt; dlg.showModal();
      });
    });
    dlg.querySelector('.close').addEventListener('click', function () { dlg.close(); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
  }
  // Filtres
  d.querySelectorAll('.filters button').forEach(function (b) {
    b.addEventListener('click', function () {
      var cat = b.dataset.cat;
      d.querySelectorAll('.filters button').forEach(function (x) { x.classList.toggle('active', x === b); x.setAttribute('aria-pressed', x === b); });
      d.querySelectorAll('.gallery figure[data-cat]').forEach(function (f) {
        f.hidden = cat !== 'all' && cat.split(' ').indexOf(f.dataset.cat) < 0;
      });
    });
  });
  // Formulaire de devis
  var wanted = new URLSearchParams(location.search).get('service');
  d.querySelectorAll('#quote').forEach(function (f) {
    var sel = f.querySelector('select');
    if (wanted) [].forEach.call(sel.options, function (o) { if (o.dataset.k === wanted) sel.value = o.value; });
    var input = f.querySelector('input[type=file]'), box = f.querySelector('.previews');
    var files = [];
    function shrink(file) {
      return new Promise(function (ok) {
        if (!/^image\//.test(file.type) || !window.createImageBitmap) return ok(file);
        createImageBitmap(file).then(function (bmp) {
          var max = 1600, r = Math.min(1, max / Math.max(bmp.width, bmp.height));
          var c = d.createElement('canvas'); c.width = Math.round(bmp.width * r); c.height = Math.round(bmp.height * r);
          c.getContext('2d').drawImage(bmp, 0, 0, c.width, c.height);
          c.toBlob(function (bl) {
            if (!bl || bl.size > file.size) return ok(file);
            ok(new File([bl], file.name.replace(/\.\w+$/, '') + '.jpg', { type: 'image/jpeg' }));
          }, 'image/jpeg', 0.8);
        }).catch(function () { ok(file); });
      });
    }
    function render() {
      box.innerHTML = '';
      files.forEach(function (fl, i) {
        var fig = d.createElement('figure'), im = d.createElement('img'), x = d.createElement('button');
        im.src = URL.createObjectURL(fl); im.alt = 'Photo ' + (i + 1);
        x.type = 'button'; x.textContent = '×'; x.setAttribute('aria-label', 'Retirer la photo ' + (i + 1));
        x.onclick = function () { files.splice(i, 1); render(); };
        fig.appendChild(im); fig.appendChild(x); box.appendChild(fig);
      });
      // Une pièce jointe par champ, pour que chaque photo arrive bien dans l'e-mail
      f.querySelectorAll('input.att').forEach(function (n) { n.remove(); });
      if (window.DataTransfer) files.forEach(function (fl, i) {
        var dt = new DataTransfer(); dt.items.add(fl);
        var h = d.createElement('input'); h.type = 'file'; h.name = 'Photo ' + (i + 1); h.className = 'att'; h.hidden = true;
        h.files = dt.files; f.appendChild(h);
      });
    }
    if (input && window.DataTransfer) input.addEventListener('change', function () {
      var picked = [].slice.call(input.files), max = +input.dataset.max || 4;
      input.removeAttribute('name'); input.value = '';
      if (files.length + picked.length > max) alertMsg('4 photos maximum : les premières ont été gardées.');
      picked = picked.slice(0, max - files.length);
      box.classList.add('busy');
      Promise.all(picked.map(shrink)).then(function (out) { files = files.concat(out); box.classList.remove('busy'); render(); });
    });
    function alertMsg(t) { var p = f.querySelector('.msg') || f.insertBefore(d.createElement('p'), box.nextSibling); p.className = 'msg'; p.textContent = t; }
    f.addEventListener('submit', function (e) {
      var total = files.reduce(function (a, b) { return a + b.size; }, 0);
      if (total > 9 * 1024 * 1024) { e.preventDefault(); alertMsg('Les photos sont trop lourdes (9 Mo maximum au total). Retirez-en une.'); return; }
      var b = f.querySelector('button[type=submit]'); b.disabled = true; b.textContent = 'Envoi en cours…';
    });
  });
})();
addEventListener('pageshow', function () { document.querySelectorAll('#quote button[type=submit]').forEach(function (b) { b.disabled = false; b.textContent = 'Envoyer ma demande ↗'; }); });
// Avant / après : curseur à glisser
document.querySelectorAll('.ba-range').forEach(function (r) {
  var box = r.parentElement;
  var set = function () { box.style.setProperty('--pos', r.value + '%'); };
  r.addEventListener('input', set); set();
});
// Relief discret de la photo d'accueil
(function () {
  var h = document.querySelector('.hero');
  if (!h || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var tick = false;
  addEventListener('scroll', function () {
    if (tick) return; tick = true;
    requestAnimationFrame(function () { if (scrollY < innerHeight) h.style.setProperty("--py", Math.round(scrollY * 0.18) + "px"); tick = false; });
  }, { passive: true });
})();
