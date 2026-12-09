
(function(){
  'use strict';
  var RM = window.matchMedia && window.matchMedia('(prefers-reduced-motion:reduce)').matches;

  /* ── mobile nav ─────────────────────────────────────────────── */
  var burger = document.querySelector('.burger'), nav = document.getElementById('nav');
  if (burger && nav) {
    burger.addEventListener('click', function(){
      var open = nav.classList.toggle('is-open');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    nav.addEventListener('click', function(e){
      if (e.target.tagName === 'A') { nav.classList.remove('is-open');
        burger.setAttribute('aria-expanded','false'); }
    });
  }

  /* ── scroll reveal ──────────────────────────────────────────── */
  var rev = document.querySelectorAll('.reveal');
  if (rev.length && 'IntersectionObserver' in window && !RM) {
    var io = new IntersectionObserver(function(en){
      en.forEach(function(x){ if (x.isIntersecting){ x.target.classList.add('in'); io.unobserve(x.target); } });
    }, {rootMargin:'0px 0px -8% 0px'});
    rev.forEach(function(el){ io.observe(el); });
  } else { rev.forEach(function(el){ el.classList.add('in'); }); }

  /* ══ THE REFLECTION BOARD ══════════════════════════════════════
     A PDR tech finds a dent by reflecting a striped board onto the
     panel: where the metal is low, the lines bend. This draws that.  */
  var board = document.getElementById('board');
  if (board) {
    var svg   = board.querySelector('svg'),
        gLines= board.querySelector('#boardLines'),
        stage = board.querySelector('.board__stage'),
        outD  = document.getElementById('bDepth'),
        outP  = document.getElementById('bPos'),
        outV  = document.getElementById('bVerdict'),
        btn   = document.getElementById('bPush'),
        hint  = board.querySelector('.board__hint');
    var W = 640, H = 420, N = 13, GAP = H/(N+1);
    var dent = {x: W*0.56, y: H*0.47, a: 0, s: 74};
    var TARGET_A = 30, raf = null, repaired = false;

    for (var i=0;i<N;i++){
      var p = document.createElementNS('http://www.w3.org/2000/svg','path');
      p.setAttribute('stroke','#F0F1F3');
      p.setAttribute('stroke-width', (GAP*0.40).toFixed(1));
      p.setAttribute('fill','none');
      p.setAttribute('stroke-linecap','butt');
      p.setAttribute('opacity', 0.90 - Math.abs(i-(N-1)/2)/N*0.42);
      gLines.appendChild(p);
    }
    var paths = gLines.querySelectorAll('path');

    function draw(){
      var STEP = 16;
      for (var i=0;i<N;i++){
        var y0 = GAP*(i+1), d = 'M 0 ' + y0.toFixed(1);
        for (var x=STEP; x<=W; x+=STEP){
          var dx = x - dent.x, dy = y0 - dent.y;
          var g = Math.exp(-(dx*dx + dy*dy)/(2*dent.s*dent.s));
          var off = dent.a * g * (dy/dent.s) * 1.5;
          d += ' L ' + x + ' ' + (y0 + off).toFixed(2);
        }
        paths[i].setAttribute('d', d);
      }
      var mm = (dent.a/TARGET_A*0.9);
      outD.textContent = mm.toFixed(1) + ' mm';
      outP.textContent = Math.round(dent.x/W*100) + ' / ' + Math.round(dent.y/H*100);
      if (mm < 0.05){ outV.textContent = 'Straight'; outV.classList.add('is-ok'); }
      else { outV.textContent = mm > 0.55 ? 'Dent found' : 'Slight low'; outV.classList.remove('is-ok'); }
    }

    function animate(from, to, ms, done){
      if (RM){ dent.a = to; draw(); if(done) done(); return; }
      var t0 = performance.now();
      cancelAnimationFrame(raf);
      (function tick(now){
        var t = Math.min(1,(now-t0)/ms), e = 1-Math.pow(1-t,3);
        dent.a = from + (to-from)*e; draw();
        if (t<1) raf = requestAnimationFrame(tick); else if (done) done();
      })(t0);
    }

    function setBtn(){
      btn.textContent = repaired ? 'Put it back' : 'Push it out';
    }

    btn.addEventListener('click', function(){
      btn.disabled = true;
      if (!repaired){ animate(dent.a, 0, 1100, function(){ repaired = true; setBtn(); btn.disabled = false; }); }
      else { animate(0, TARGET_A, 700, function(){ repaired = false; setBtn(); btn.disabled = false; }); }
    });

    function move(e){
      if (repaired) return;
      var r = stage.getBoundingClientRect();
      var cx = (e.touches ? e.touches[0].clientX : e.clientX) - r.left;
      var cy = (e.touches ? e.touches[0].clientY : e.clientY) - r.top;
      dent.x = Math.max(60, Math.min(W-60, cx / r.width * W));
      dent.y = Math.max(50, Math.min(H-50, cy / r.height * H));
      if (hint) hint.style.opacity = '0';
      draw();
    }
    var down = false;
    stage.addEventListener('pointerdown', function(e){ down = true; stage.setPointerCapture(e.pointerId); move(e); });
    stage.addEventListener('pointermove', function(e){ if (down) move(e); });
    stage.addEventListener('pointerup',   function(){ down = false; });
    stage.addEventListener('pointercancel',function(){ down = false; });
    stage.addEventListener('keydown', function(e){
      var k = e.key, step = 22;
      if (k==='ArrowLeft')  dent.x = Math.max(60, dent.x-step);
      else if (k==='ArrowRight') dent.x = Math.min(W-60, dent.x+step);
      else if (k==='ArrowUp')    dent.y = Math.max(50, dent.y-step);
      else if (k==='ArrowDown')  dent.y = Math.min(H-50, dent.y+step);
      else return;
      e.preventDefault(); if (hint) hint.style.opacity='0'; draw();
    });

    setBtn(); draw();
    if (RM){ dent.a = TARGET_A; draw(); }
    else { setTimeout(function(){ animate(0, TARGET_A, 900); }, 420); }
  }

  /* ── PDR triage ─────────────────────────────────────────────── */
  var tri = document.getElementById('triage');
  if (tri) {
    var VERDICTS = JSON.parse(tri.getAttribute('data-verdicts'));
    var picks = {};
    tri.addEventListener('click', function(e){
      var b = e.target.closest('.triage__opt'); if (!b) return;
      var q = b.getAttribute('data-q');
      tri.querySelectorAll('.triage__opt[data-q="'+q+'"]').forEach(function(o){
        o.setAttribute('aria-pressed', o === b ? 'true' : 'false');
      });
      picks[q] = parseInt(b.getAttribute('data-w'), 10);
      var qs = tri.querySelectorAll('.triage__q').length;
      if (Object.keys(picks).length < qs) return;
      var sum = 0; for (var k in picks) sum += picks[k];
      for (var i=0;i<VERDICTS.length;i++){
        if (sum >= VERDICTS[i][0] && sum <= VERDICTS[i][1]){
          document.getElementById('tVerdict').textContent = VERDICTS[i][2];
          document.getElementById('tNote').textContent = VERDICTS[i][3];
          var out = document.getElementById('tOut');
          out.hidden = false;
          if (!out.dataset.seen){ out.dataset.seen = '1';
            out.scrollIntoView({behavior: RM ? 'auto' : 'smooth', block:'nearest'}); }
          break;
        }
      }
    });
  }

  /* ── before / after comparator ──────────────────────────────── */
  document.querySelectorAll('.compare').forEach(function(c){
    var after = c.querySelector('.compare__after'),
        grip  = c.querySelector('.compare__grip'),
        knob  = c.querySelector('.compare__knob'), on = false;
    function set(pct){
      pct = Math.max(3, Math.min(97, pct));
      after.style.clipPath = 'inset(0 ' + (100-pct) + '% 0 0)';
      grip.style.left = pct + '%'; knob.style.left = pct + '%';
      c.setAttribute('aria-valuenow', Math.round(pct));
    }
    function at(e){
      var r = c.getBoundingClientRect();
      var x = (e.touches ? e.touches[0].clientX : e.clientX) - r.left;
      set(x / r.width * 100);
    }
    c.addEventListener('pointerdown', function(e){ on = true; c.setPointerCapture(e.pointerId); at(e); });
    c.addEventListener('pointermove', function(e){ if (on) at(e); });
    c.addEventListener('pointerup', function(){ on = false; });
    c.addEventListener('pointercancel', function(){ on = false; });
    c.addEventListener('keydown', function(e){
      var v = parseFloat(c.getAttribute('aria-valuenow') || 50);
      if (e.key === 'ArrowLeft')  { set(v-5); e.preventDefault(); }
      if (e.key === 'ArrowRight') { set(v+5); e.preventDefault(); }
    });
    set(50);
  });

  /* ── gallery filters ────────────────────────────────────────── */
  var fw = document.querySelector('.filters');
  if (fw) {
    fw.addEventListener('click', function(e){
      var b = e.target.closest('.filter'); if (!b) return;
      var tag = b.getAttribute('data-tag');
      fw.querySelectorAll('.filter').forEach(function(x){
        x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      document.querySelectorAll('.shot').forEach(function(s){
        s.hidden = !(tag === 'all' || s.getAttribute('data-tag') === tag); });
    });
  }

  /* ── booking form ───────────────────────────────────────────── */
  var form = document.getElementById('bookForm');
  if (form && form.getAttribute('data-mode') === 'ajax') {
    var sBtn = document.getElementById('bookSend'),
        sMsg = document.getElementById('bookStatus'),
        sLbl = sBtn ? sBtn.innerHTML : '';
    form.addEventListener('submit', function(e){
      e.preventDefault();
      if (!form.reportValidity()) return;
      var payload = {};
      new FormData(form).forEach(function(v, k){ payload[k] = v; });
      sBtn.disabled = true; sBtn.textContent = 'Sending...';
      sMsg.hidden = true; sMsg.className = 'form__status';
      fetch(form.action, {
        method: 'POST',
        headers: {'Content-Type': 'application/json', 'Accept': 'application/json'},
        body: JSON.stringify(payload)
      })
      .then(function(r){ return r.json().then(function(j){ return {ok: r.ok, j: j}; }); })
      .then(function(res){
        if (!res.ok || res.j.success === false) throw new Error(res.j.message || 'failed');
        form.reset();
        sMsg.className = 'form__status is-ok';
        sMsg.innerHTML = '<strong>Sent</strong>That is with the workshop. '
          + 'We usually get back the same day \u2014 if it is urgent, give us a ring.';
        sMsg.hidden = false;
        sBtn.disabled = false; sBtn.innerHTML = sLbl;
        sMsg.scrollIntoView({behavior: RM ? 'auto' : 'smooth', block: 'nearest'});
      })
      .catch(function(){
        sMsg.className = 'form__status is-bad';
        sMsg.textContent = 'That did not send. Give the workshop a call on '
          + (form.dataset.phone || '') + ', or email us directly.';
        sMsg.hidden = false;
        sBtn.disabled = false; sBtn.innerHTML = sLbl;
      });
    });
  }

  if (form && form.getAttribute('data-mode') === 'mailto') {
    form.addEventListener('submit', function(e){
      e.preventDefault();
      var f = new FormData(form), lines = [];
      f.forEach(function(v,k){ if (k.charAt(0) !== '_' && v) lines.push(k + ': ' + v); });
      window.location.href = 'mailto:' + form.getAttribute('data-to')
        + '?subject=' + encodeURIComponent('Website enquiry — ' + (f.get('Job type') || 'General'))
        + '&body=' + encodeURIComponent(lines.join('\n'));
    });
  }

  /* ── enquire links: contact?package=<slug> preselects the matching option ──
     Any <option data-slug="..."> in the form can be targeted, so pricing-page
     Enquire buttons and the gift card page share one mechanism. An option's
     data-hint, if it has one, replaces the message box placeholder.          */
  if (form) {
    var want = (location.search.match(/[?&]package=([a-z0-9-]+)/) || [])[1],
        msgBox = document.getElementById('f-msg'),
        defHint = msgBox ? msgBox.getAttribute('placeholder') : '',
        sels = form.querySelectorAll('select');
    var hint = function(){
      if (!msgBox) return;
      var h = '';
      sels.forEach(function(sl){ var o = sl.options[sl.selectedIndex];
        if (o && o.getAttribute('data-hint')) h = o.getAttribute('data-hint'); });
      msgBox.setAttribute('placeholder', h || defHint);
    };
    sels.forEach(function(sl){
      if (want) for (var i = 0; i < sl.options.length; i++) {
        if (sl.options[i].getAttribute('data-slug') === want) { sl.selectedIndex = i; break; }
      }
      sl.addEventListener('change', hint);
    });
    form.addEventListener('reset', function(){ setTimeout(hint, 0); });
    hint();
  }

  /* ── current year ───────────────────────────────────────────── */
  var y = document.getElementById('yr'); if (y) y.textContent = new Date().getFullYear();
})();
