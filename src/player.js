// Lecteur : l'horloge audio commande l'image.
{
  const $ = id => document.getElementById(id);
  const view = $('view'), c = view.getContext('2d');
  const ICON = {
    play: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M6 3l15 9-15 9z"/></svg>',
    pause: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>',
    on: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 9v6h4l5 4V5L8 9zM16 9a4 4 0 010 6M18.500 6a8 8 0 010 12"/></svg>',
    off: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 9v6h4l5 4V5L8 9zM16 9l6 6M22 9l-6 6"/></svg>',
  };
  const POSTER = 19;
  let scale = 1, time = 0, playing = false, started = false, muted = false;
  let ac, gain, source, score, base = 0, clock = () => performance.now() / 1000;

  const stamp = s => `0:${String(Math.floor(s)).padStart(2, '0')}`;
  const paint = () => {
    drawFilm(c, started ? time : POSTER, scale);
    $('seek').value = time;
    $('clock').textContent = `${stamp(time)} / ${stamp(FILM_LENGTH + 0.2)}`;
    $('toggle').innerHTML = playing ? ICON.pause : ICON.play;
    $('toggle').setAttribute('aria-label', playing ? 'Pause' : 'Lecture');
    $('big').hidden = playing || (started && time < FILM_LENGTH - 0.05);
  };
  const silence = () => { if (source) { source.onended = null; try { source.stop(); } catch (e) { /* déjà arrêtée */ } source = null; } };
  function begin() {
    silence();
    base = clock() - time;
    if (ac && score) {
      source = ac.createBufferSource();
      source.buffer = score;
      source.connect(gain);
      source.start(0, time);
    }
  }
  let last = -1;
  function loop() {
    if (!playing) return;
    time = clock() - base;
    if (time >= FILM_LENGTH) { time = FILM_LENGTH; playing = false; silence(); paint(); return; }
    const f = Math.floor(time * 24);
    if (f !== last) { last = f; paint(); }
    requestAnimationFrame(loop);
  }
  async function play() {
    if (playing) return;
    if (!ac) {
      try {
        ac = new (window.AudioContext || window.webkitAudioContext)();
        gain = ac.createGain(); gain.gain.value = muted ? 0 : 1; gain.connect(ac.destination);
        await ac.resume();
        if (ac.state === 'running') clock = () => ac.currentTime;
      } catch (e) { ac = null; }
    }
    if (time >= FILM_LENGTH - 0.05) time = 0;
    started = playing = true;
    begin();
    loop();
  }
  function pause() { playing = false; silence(); paint(); }
  const toggle = () => (playing ? pause() : play());

  async function boot() {
    await Promise.all([document.fonts.load("40px 'Alfa Slab One'", 'PAF !'), document.fonts.load("40px 'Anton'", 'QUI ?')]).catch(() => {});
    await new Promise(r => setTimeout(r, 30));
    scale = clamp(Math.max(screen.width, screen.height) * (window.devicePixelRatio || 1) / W, 1, 1.5);
    view.width = W * scale; view.height = H * scale;
    buildForest(scale);
    $('wait').remove();
    $('sound').innerHTML = ICON.on;
    $('full').hidden = !document.fullscreenEnabled;
    paint();
    try { score = await renderScore(); if (playing) begin(); } catch (e) { console.warn('Son indisponible', e); }
  }
  $('stage').onclick = toggle;
  $('toggle').onclick = toggle;
  $('seek').oninput = e => { started = true; time = +e.target.value; if (playing) begin(); else paint(); };
  $('sound').onclick = () => {
    muted = !muted;
    if (gain) gain.gain.value = muted ? 0 : 1;
    $('sound').innerHTML = muted ? ICON.off : ICON.on;
    $('sound').setAttribute('aria-label', muted ? 'Remettre le son' : 'Couper le son');
  };
  $('full').onclick = () => (document.fullscreenElement ? document.exitFullscreen() : document.querySelector('main').requestFullscreen()).catch(() => {});
  addEventListener('keydown', e => { if (e.code === 'Space' && !e.target.closest('button')) { e.preventDefault(); toggle(); } });
  document.addEventListener('visibilitychange', () => { if (document.hidden && playing) pause(); });
  window.filmReady = boot();
}
