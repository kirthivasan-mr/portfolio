/* One clock drives the layers, paper pendulums, painted birds and water.
   Only visible scenes receive frames. All editorial content is visible before JS. */
(() => {
  'use strict';

  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const finePointer = matchMedia('(pointer: fine)');
  const scenes = new Map();
  const clamp = (n, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, n));
  const smooth = n => n * n * (3 - 2 * n);
  let paused = reducedMotion.matches;
  let frame = 0;
  let previous = 0;

  function wake() {
    if (!frame && !paused && !document.hidden) frame = requestAnimationFrame(tick);
  }

  function tick(now) {
    frame = 0;
    const dt = Math.min((now - (previous || now)) / 1000, .05);
    previous = now;
    let active = false;
    for (const scene of scenes.values()) {
      if (!scene.visible) continue;
      scene.time += dt;
      if (scene.draw(scene.time, dt) !== false) active = true;
    }
    if (active) wake();
    else previous = 0;
  }

  if (!('IntersectionObserver' in window)) return;
  const visibility = new IntersectionObserver(entries => {
    for (const entry of entries) {
      const scene = scenes.get(entry.target);
      scene.visible = entry.isIntersecting;
      if (scene.visible) scene.resize?.();
    }
    wake();
  });
  function register(element, effects) {
    const scene = {time: 0, visible: false, ...effects};
    scenes.set(element, scene);
    visibility.observe(element);
    return scene;
  }

  function surface(canvas) {
    const ctx = canvas.getContext('2d');
    const space = {ctx, w: 0, h: 0};
    space.resize = () => {
      const w = canvas.clientWidth, h = canvas.clientHeight;
      const dpr = Math.min(devicePixelRatio || 1, 1.5);
      if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
        canvas.width = Math.round(w * dpr);
        canvas.height = Math.round(h * dpr);
      }
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      space.w = w; space.h = h;
    };
    space.clear = () => ctx.clearRect(0, 0, space.w, space.h);
    space.resize();
    return space;
  }

  function petal(ctx, x, y, size, angle, fold, opacity) {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(angle);
    ctx.scale(size * (.22 + .78 * Math.abs(Math.cos(fold))), size);
    ctx.globalAlpha = opacity;
    ctx.fillStyle = Math.cos(fold) < 0 ? '#cf94a0' : '#efc1cb';
    ctx.beginPath();
    ctx.moveTo(0, 1);
    ctx.bezierCurveTo(-.34, .74, -.96, .12, -.66, -.48);
    ctx.quadraticCurveTo(-.5, -.86, -.17, -.56);
    ctx.quadraticCurveTo(.15, -1.08, .54, -.69);
    ctx.bezierCurveTo(.96, -.28, .47, .64, 0, 1);
    ctx.fill();
    ctx.restore();
  }

  // Slow descent, lateral drift and a changing projected width give the petals depth.
  function petals(space, time, count, sourceX = .67) {
    const {ctx, w, h} = space;
    for (let i = 0; i < count; i++) {
      const cycle = 7.3 + (i * 1.7) % 6.1;
      const t = (time / cycle + i * .382) % 1;
      const phase = i * 2.41 + t * 5.5;
      const x = w * (sourceX + .43 * Math.sin(i * 2.08) - .17 * t) + Math.sin(phase) * 27;
      petal(ctx, x, h * (t * 1.15 - .06), 2.1 + (i % 4) * .85, phase * .72, time + i,
        Math.min(1, t * 8, (1 - t) * 8) * .83);
    }
  }

  // Draw a tapered body, split tail and changing wing contours in local coordinates.
  function flyingBird(ctx, x, y, scale, phase, direction = 1, alpha = 1) {
    ctx.save();
    ctx.translate(x, y); ctx.scale(scale * direction, scale);
    const lift = Math.sin(phase), tip = -4 - 11 * lift;
    ctx.globalAlpha = alpha; ctx.fillStyle = '#30322f';
    ctx.beginPath();
    ctx.moveTo(2, 0); ctx.quadraticCurveTo(-3, tip * .87, -14, tip);
    ctx.quadraticCurveTo(-7, tip * .32 + 3, -2, 3);
    ctx.lineTo(-12, 6); ctx.lineTo(-6, 1.7); ctx.lineTo(-14, 1.5);
    ctx.lineTo(-3, -.4); ctx.quadraticCurveTo(1, -3, 4, -2.1);
    ctx.lineTo(8, -1.8); ctx.lineTo(4.5, -.5);
    ctx.quadraticCurveTo(3, 2, -.2, 2.5); ctx.fill();
    ctx.globalAlpha = alpha * .76;
    ctx.beginPath(); ctx.moveTo(-1, .5); ctx.quadraticCurveTo(4, tip * .76, 12, tip - 2);
    ctx.quadraticCurveTo(7, tip * .18, 1, 2); ctx.fill(); ctx.restore();
  }

  function perchedBird(ctx, x, y, scale, time, direction) {
    ctx.save(); ctx.translate(x, y); ctx.scale(direction * scale, scale);
    ctx.fillStyle = '#333631'; ctx.strokeStyle = '#45463f'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(-2,-4); ctx.lineTo(-3,0); ctx.lineTo(-6,.5);
    ctx.moveTo(2,-4); ctx.lineTo(3,0); ctx.lineTo(6,.5); ctx.stroke();
    ctx.save(); ctx.rotate(Math.sin(time * .9) * .023);
    ctx.beginPath(); ctx.moveTo(-8,-8); ctx.lineTo(-19,-5); ctx.lineTo(-16,-8);
    ctx.lineTo(-21,-9); ctx.lineTo(-8,-12); ctx.quadraticCurveTo(-5,-18,2,-16);
    ctx.quadraticCurveTo(6,-23,10,-18); ctx.lineTo(15,-17); ctx.lineTo(10,-15.3);
    ctx.bezierCurveTo(9,-5,3,-2,-2,-4); ctx.quadraticCurveTo(-7,-4,-8,-8); ctx.fill();
    ctx.fillStyle = '#a7aaa1'; ctx.beginPath(); ctx.ellipse(2,-8.5,4,3,-.3,0,Math.PI*2); ctx.fill();
    ctx.fillStyle = '#e3e3db'; ctx.beginPath(); ctx.arc(8,-17.2,.8,0,Math.PI*2); ctx.fill();
    ctx.restore(); ctx.restore();
  }

  function butterfly(ctx, x, y, time) {
    ctx.save();
    ctx.translate(x + 36 * Math.sin(time * .7), y + 12 * Math.sin(time * 1.45));
    ctx.rotate(.24 * Math.cos(time * .7));
    const opening = .22 + .78 * Math.abs(Math.sin(time * 8));
    for (const side of [-1, 1]) {
      ctx.save();
      ctx.scale(side * opening, 1);
      ctx.fillStyle = '#f4e9d9';
      ctx.strokeStyle = '#776961';
      ctx.lineWidth = .7;
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.bezierCurveTo(2, -5, 7, -12, 10, -10);
      ctx.bezierCurveTo(14, -6, 8, 0, 5, 1);
      ctx.bezierCurveTo(12, 2, 6, 9, 3, 7);
      ctx.quadraticCurveTo(1, 5, 0, 0);
      ctx.fill(); ctx.stroke(); ctx.restore();
    }
    ctx.fillStyle = '#524a42';
    ctx.fillRect(-.55, -4, 1.1, 9);
    ctx.restore();
  }

  const hero = document.querySelector('.sumi-hero');
  if (hero) {
    const air = surface(hero.querySelector('canvas'));
    const hangers = [...hero.querySelectorAll('.hanger')].map((el, i) => ({el, angle: 0, speed: 0, phase: i * 1.41}));
    let pointerX = 0, pointerY = 0, x = 0, y = 0, scroll = 0;
    hero.addEventListener('pointermove', event => {
      if (!finePointer.matches || event.pointerType !== 'mouse' || paused) return;
      const rect = hero.getBoundingClientRect();
      pointerX = ((event.clientX - rect.left) / rect.width - .5) * 2;
      pointerY = ((event.clientY - rect.top) / rect.height - .5) * 2;
    }, {passive: true});
    hero.addEventListener('pointerleave', () => { pointerX = pointerY = 0; });
    for (const tag of hangers) {
      const nudge = () => { if (!paused) tag.speed += tag.speed > 0 ? -25 : 25; };
      tag.el.addEventListener('pointerenter', nudge);
      tag.el.addEventListener('focusin', nudge);
    }
    const readScroll = () => { scroll = clamp(-hero.getBoundingClientRect().top / air.h); };
    addEventListener('scroll', readScroll, {passive: true});
    const reset = () => {
      for (const name of ['near-x','near-y','mid-x','mid-y','type-x','type-y','mist-x','mist-y']) hero.style.removeProperty('--' + name);
      for (const tag of hangers) { tag.angle = tag.speed = 0; tag.el.style.removeProperty('--angle'); }
      air.clear();
    };
    register(hero, {
      resize() { air.resize(); readScroll(); },
      draw(time, dt) {
        const response = 1 - Math.exp(-5.2 * dt);
        x += (pointerX - x) * response; y += (pointerY - y) * response;
        const drift = finePointer.matches ? 0 : Math.sin(time * .55) * .23;
        const layers = {'near-x': (x + drift) * 12, 'near-y': y * 8 - scroll * 15,
          'mid-x': x * 5, 'mid-y': y * 3 + scroll * 17, 'type-x': x * 1.7, 'type-y': scroll * 9 + y,
          'mist-x': 18 * Math.sin(time * .18), 'mist-y': 5 * Math.cos(time * .23) - scroll * 14};
        for (const [name,value] of Object.entries(layers)) hero.style.setProperty('--' + name, value.toFixed(2) + 'px');
        for (const tag of hangers) {
          const target = 1.2 * Math.sin(time * 1.13 + tag.phase) + .3 * Math.sin(time * 2.1 + tag.phase);
          tag.speed += ((target - tag.angle) * 26 - tag.speed * 3.7) * dt;
          tag.angle += tag.speed * dt;
          tag.el.style.setProperty('--angle', tag.angle.toFixed(2) + 'deg');
        }
        air.clear();
        for (let i = 0; i < 3; i++) {
          const t = (time / 72 + .12 + i * .015) % 1;
          flyingBird(air.ctx, t * air.w, air.h * (.22 + .015 * i) + Math.sin(time * .48 + i) * 3,
            .32 + i * .04, time * 3.6 + i, 1, .65);
        }
        petals(air,time,5,.71);
      }, rest: reset
    });
  }

  function sweep(element, progress) {
    element.classList.add('sweep-layer');
    element.style.setProperty('--sweep', ((1 - smooth(clamp(progress))) * 100).toFixed(1) + '%');
  }
  function unsweep(element) {
    element.classList.remove('sweep-layer');
    element.style.removeProperty('--sweep');
  }

  for (const [index,stage] of [...document.querySelectorAll('.project-scene')].entries()) {
    const air = surface(stage.querySelector('canvas'));
    const card = stage.querySelector('.paper-card');
    const rules = [...card.querySelectorAll('.rule')];
    const bough = stage.querySelector('.flowering-bough');
    const words = [...card.querySelectorAll('.card-meta>span:last-child,h3,.card-description,.taglist li')];
    const action = card.querySelector('.card-action');
    const actionLabel = document.createElement('span');
    actionLabel.textContent = action.firstChild.textContent;
    action.firstChild.replaceWith(actionLabel);
    words.push(actionLabel);
    let lastStep = -1, lastReveal = -1, perceivedTime = 0, entered = false;
    let perchedX = 0, perchedY = 0;
    const cardEntry = new IntersectionObserver(entries => {
      if (entries.some(entry => entry.isIntersecting)) { entered = true; cardEntry.disconnect(); wake(); }
    }, {rootMargin: '0px 0px -5% 0px',threshold: .12});
    cardEntry.observe(card);
    function measure() {
      air.resize();
      const bw = bough.offsetWidth, bh = bough.offsetHeight;
      // This fork sits at 38% of the painted branch, just above the wood.
      const lx = (.38 - .5) * bw, ly = (.375 - .5) * bh;
      const transform = new DOMMatrix(getComputedStyle(bough).transform);
      const local = new DOMPoint(lx,ly).matrixTransform(transform);
      perchedX = bough.offsetLeft + bw / 2 + local.x;
      perchedY = bough.offsetTop + bh / 2 + local.y;
    }
    function reveal(time) {
      const step = Math.round(smooth(clamp((time - .18) / 1.28)) * 35);
      if (step !== lastStep) {
        card.style.setProperty('--ink-frame', (step * 100 / 35).toFixed(3) + '%');
        lastStep = step;
      }
      if (lastReveal >= 3) return;
      rules.forEach((rule, i) => rule.style.setProperty('--draw',smooth(clamp((time - (i % 2) * .09) / .72))));
      card.style.setProperty('--divider',smooth(clamp((time - .55) / .65)));
      bough.style.setProperty('--bloom',(100 * (1 - smooth(clamp(time / 2.1)))).toFixed(1) + '%');
      words.forEach((el, i) => sweep(el,(time - .38 - i * .11) / .88));
      if (time >= 3) { words.forEach(unsweep); card.style.setProperty('--divider',1); }
      lastReveal = time;
    }
    function finish() {
      stage.classList.remove('js-scene');
      rules.forEach(rule => rule.style.removeProperty('--draw'));
      card.style.removeProperty('--divider'); words.forEach(unsweep);
      air.clear(); measure();
      if (air.w > 767) perchedBird(air.ctx,perchedX,perchedY,1,0,index % 2 ? -1 : 1);
    }
    register(stage,{
      resize: measure,
      draw(time, dt) {
        if (entered) perceivedTime += dt;
        stage.classList.add('js-scene');
        reveal(perceivedTime);
        bough.style.setProperty('--breeze',(Math.sin(time * .7) * .18).toFixed(3) + 'deg');
        air.clear();
        petals(air,time + index * .75,air.w < 768 ? 4 : 11,.52);
        if (air.w < 768 || !entered) return;
        const direction = index % 2 ? -1 : 1;
        if (index === 1) butterfly(air.ctx, perchedX + air.w * .09, perchedY - 25, time);
        const t = clamp((perceivedTime - .22) / 2.45);
        if (t < 1) {
          const approach = 1 - (1 - t) ** 1.38;
          const startX = direction > 0 ? -.05 * air.w : air.w * 1.05;
          const x = startX + (perchedX - startX) * approach;
          const y = perchedY - (1 - t) * air.h * .24 - Math.sin(t * Math.PI * 2) * (1 - t) * air.h * .09 - 12;
          flyingBird(air.ctx,x,y,1.25,time * 12.8,direction);
        } else perchedBird(air.ctx,perchedX,perchedY,1.2,time,direction);
      }, rest: finish
    });
    // Keyboard navigation can land directly inside a card before its entry animation.
    card.addEventListener('focusin', () => { entered = true; perceivedTime = Math.max(perceivedTime,3); if (!paused) reveal(perceivedTime); });
  }

  const ripple = document.querySelector('.water-ripple');
  if (ripple) {
    const water = surface(ripple);
    function paintWater(t, still = false) {
      const {ctx,w,h} = water; water.clear();
      const cx = w * .44, cy = h * .76;
      const phase = t % 4.7, fall = clamp(phase / 1.72);
      if (phase < 1.72) {
        petal(ctx,cx + Math.sin(fall * Math.PI * 1.7) * (1 - fall) * 31,
          -5 + (cy + 5) * fall ** 1.3,6,fall * 2.5,fall * 4,.95);
      }
      for (let i = 0; i < 4; i++) {
        const age = (phase - 1.72 - i * .19) / 2.35;
        if (age <= 0 || age >= 1) continue;
        const r = 4 + Math.sqrt(age) * Math.min(92,w * .35);
        ctx.strokeStyle = 'rgba(65,69,61,' + ((1 - age) * .47).toFixed(2) + ')';
        ctx.lineWidth = .7 + (1 - age) * .9; ctx.beginPath();
        ctx.ellipse(cx,cy,r,r * .16, -.018, .1 * i, Math.PI * 2 - .08);
        ctx.stroke();
      }
      if (phase >= 1.72) petal(ctx,cx + Math.sin(phase) * 4,cy,4.2,1.5,0,still ? .8 : clamp(4.65 - phase));
    }
    register(ripple, {resize: water.resize,draw(t) { paintWater(t); },rest() { paintWater(2.9,true); }});
  }

  const profile = document.querySelector('.profile-petals');
  if (profile) {
    const air = surface(profile);
    const section = profile.closest('.sakura-profile');
    register(profile,{
      resize: air.resize,
      draw(t) {
        section.style.setProperty('--mist-x', (29 * Math.sin(t * .18)).toFixed(2) + 'px');
        section.style.setProperty('--mist-y', (10 * Math.cos(t * .25)).toFixed(2) + 'px');
        air.clear(); petals(air,t,15,.77);
      },
      rest() {
        section.style.removeProperty('--mist-x'); section.style.removeProperty('--mist-y');
        air.clear();
      }
    });
  }

  const night = document.querySelector('.conversation');
  if (night) {
    const water = surface(night.querySelector('canvas'));
    const landscape = night.querySelector('.lake-landscape');
    const reflection = new Image();
    reflection.src = night.querySelector('canvas').dataset.image;
    let paintAfter = 0, fit = 1, left = 0, top = 0;
    // Twig tips in the source painting, before background-size: cover crops it.
    const twigTips = [[.694,.214],[.720,.197],[.740,.098],[.796,.152],
      [.871,.103],[.895,.365],[.922,.514],[.960,.269]];
    let visibleTips = [];
    function measureLake() {
      water.resize();
      if (!reflection.naturalWidth) return;
      fit = Math.max(water.w / reflection.naturalWidth, water.h / reflection.naturalHeight);
      const position = parseFloat(getComputedStyle(landscape).backgroundPositionX) / 100;
      left = (water.w - reflection.naturalWidth * fit) * position;
      top = (water.h - reflection.naturalHeight * fit) / 2;
      visibleTips = twigTips.map(([u,v]) => ({
        x: left + u * reflection.naturalWidth * fit,
        y: top + v * reflection.naturalHeight * fit
      })).filter(tip => tip.x >= water.w * .54 && tip.x < water.w + 8 &&
                         tip.y >= -12 && tip.y < water.h * .67);
    }
    reflection.addEventListener('load',measureLake);
    function fallingLeaves(time, shore) {
      if (!visibleTips.length) return;
      const {ctx,w} = water;
      const count = w < 768 ? 4 : 8;
      for (let i = 0; i < count; i++) {
        const cycle = time / (6.7 + (i * 1.63) % 3.4) + i * .382;
        const tip = visibleTips[(i + Math.floor(cycle)) % visibleTips.length];
        const fall = cycle % 1;
        const phase = i * 2.4, turn = phase + fall * (8 + i % 4);
        const swing = Math.sin(turn) - Math.sin(phase);
        const breeze = Math.min(165, w * .10);
        const x = tip.x - breeze * fall + swing * breeze * .25 * Math.sin(Math.PI * fall);
        const y = tip.y + (shore - tip.y) * fall ** 1.13;
        const size = (w < 768 ? 5.8 : 7.1) + i % 3 * 1.15;
        const twist = Math.cos(turn * .93);
        ctx.save();
        ctx.translate(x,y);
        ctx.rotate(-.7 + .95 * Math.sin(turn) + .25 * Math.sin(turn * 1.8));
        ctx.scale(size * (.17 + .83 * Math.abs(twist)), size);
        ctx.globalAlpha = .90 * Math.min(1,fall * 15,(1 - fall) * 9);
        ctx.fillStyle = twist < 0 ? '#ba9290' : '#e2beb6';
        ctx.beginPath();
        ctx.moveTo(0,-1);
        ctx.bezierCurveTo(.22,-.56,.75,.18,.05,.92);
        ctx.bezierCurveTo(-.55,.51,-.58,-.08,0,-1);
        ctx.fill();
        ctx.strokeStyle = twist < 0 ? '#d2afa5' : '#94736f';
        ctx.lineWidth = .095;
        ctx.beginPath(); ctx.moveTo(.07,1.18);
        ctx.quadraticCurveTo(-.16,.38,.01,-.68); ctx.stroke();
        ctx.restore();
      }
    }
    const title = night.querySelector('h2');
    const intro = night.querySelector('.conversation-copy>p:not(.eyebrow)');
    title.style.setProperty('--sweep-color','#f7f5ef');
    intro.style.setProperty('--sweep-color','#e5e4de');
    register(night,{
      resize: measureLake,
      draw(t) {
        if (t < 1.7) { sweep(title,t / .95); sweep(intro,(t - .2) / 1.05); }
        else if (title.classList.contains('sweep-layer')) { unsweep(title); unsweep(intro); }
        if (t < paintAfter) return;
        paintAfter = t + 1 / 28;
        const {ctx,w,h} = water;
        water.clear();
        if (!reflection.complete || !reflection.naturalWidth) return;
        // Refract horizontal strips of the actual moonlit reflection. The undistorted
        // painting remains underneath so the shore and reflected water meet precisely.
        const sw = reflection.naturalWidth, sh = reflection.naturalHeight;
        const shoreline = top + sh * fit * .744;
        const bottom = Math.min(h, top + sh * fit * .985);
        const strip = 2;
        for (let y = Math.max(0,shoreline); y < bottom; y += strip) {
          const depth = (y - shoreline) / Math.max(1,bottom - shoreline);
          const frequency = 10 + depth * 7;
          const swell = Math.sin(y / frequency - t * 1.2) + .48 * Math.sin(y * .26 + t * 1.6);
          const dx = swell * Math.sin(depth * Math.PI) * (1.9 + w / 1250);
          const sy = (y - top) / fit;
          ctx.drawImage(reflection,0,sy,sw,Math.min(sh - sy,strip / fit),left + dx,y,sw * fit,strip + .25);
        }
        fallingLeaves(t, shoreline);
      }, rest() { water.clear(); unsweep(title); unsweep(intro); }
    });
  }

  for (const block of document.querySelectorAll('.skill-stack article')) {
    const words = [...block.querySelectorAll('h3,p,.text-link')];
    register(block,{ draw(t) {
      if (t > 1.45) { words.forEach(unsweep); return false; }
      words.forEach((el,i) => sweep(el,(t - i * .14) / .84));
    },rest() { words.forEach(unsweep); }});
  }

  const timeline = document.querySelector('#career');
  if (timeline) {
    const drawTimeline = () => {
      if (paused) return;
      const rect = timeline.getBoundingClientRect();
      const p = clamp((innerHeight * .7 - rect.top) / (rect.height * .8));
      timeline.style.setProperty('--young',1 - p); timeline.style.setProperty('--old',p);
    };
    register(timeline,{draw() { drawTimeline(); return false; },rest() { timeline.removeAttribute('style'); }});
    addEventListener('scroll',() => { if (scenes.get(timeline).visible) wake(); },{passive:true});
  }

  function updateMotion(value) {
    paused = value;
    document.documentElement.dataset.motion = paused ? 'paused' : 'on';
    cancelAnimationFrame(frame); frame = previous = 0;
    if (paused) { for (const scene of scenes.values()) scene.rest?.(); }
    else wake();
  }
  reducedMotion.addEventListener('change',event => updateMotion(event.matches));
  addEventListener('resize',() => {
    for (const scene of scenes.values()) { if (scene.visible) { scene.resize?.(); if (paused) scene.rest?.(); } }
    wake();
  },{passive:true});
  document.addEventListener('visibilitychange',() => {
    if (document.hidden) { cancelAnimationFrame(frame); frame = previous = 0; }
    else wake();
  });
  updateMotion(paused);
})();
