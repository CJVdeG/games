(() => {
  'use strict';
  const get = id => document.getElementById(id);
  const game = get('game');
  const stages = LedangConditions;
  let state = LedangCheckpoint.restore();
  let start = 0;
  let lastOffset = 0;
  let frame = 0;

  function paint() {
    if (state.phase === 'won') return;
    const offset = state.phase === 'moving'
      ? Ledang.offsetAt(performance.now() - start, state.stage, state.count) : lastOffset;
    LedangScene.draw(state, offset);
    if (state.phase === 'moving') frame = requestAnimationFrame(paint);
  }

  function activeCopy(stage) {
    switch (state.phase) {
      case 'ready':
        return [stage.title, stage.prompt + ' ' + stage.cue, state.count ? 'Resume' : stage.begin];
      case 'moving':
        return [stage.title, stage.cue, stage.action];
      case 'missed':
        return [stage.missed, stage.cue, 'Try again'];
      case 'landed':
        return [stage.complete, stage.after, stages[state.stage + 1].begin];
    }
  }

  function makeSeal(stage) {
    const item = document.createElement('li');
    const symbol = document.createElement('span');
    symbol.className = 'seal-icon';
    symbol.setAttribute('aria-hidden', 'true');
    item.append(symbol, document.createTextNode(stage.short));
    return item;
  }

  function renderJourney() {
    const complete = state.stage + Number(['landed', 'won'].includes(state.phase));
    get('tally').textContent = complete + ' / ' + stages.length;
    [...get('journey').children].forEach((item, index) => {
      const done = index < complete;
      const active = index === state.stage && !done;
      item.className = done ? 'done' : active ? 'current' : '';
      if (active) item.setAttribute('aria-current', 'step');
      else item.removeAttribute('aria-current');
      item.firstChild.textContent = done ? '✓' : String(index + 1);
      item.setAttribute('aria-label', stages[index].short + (done ? ', completed' : active ? ', current' : ', upcoming'));
    });
  }

  function refresh() {
    game.dataset.phase = state.phase;
    game.dataset.stage = state.stage;
    game.dataset.count = state.count;
    const finished = state.phase === 'won';
    get('ending').hidden = !finished;
    get('play-screen').hidden = finished;
    renderJourney();
    if (finished) return;
    const stage = stages[state.stage];
    const [title, hint, action] = activeCopy(stage);
    get('headline').textContent = title;
    get('hint').textContent = hint;
    get('action-label').textContent = action;
    get('place').textContent = stage.place;
    get('round').textContent = 'Condition ' + (state.stage + 1) + ' of ' + stages.length;
    get('amount').hidden = !stage.unit;
    get('amount').textContent = stage.unit ? stage.unit + ' filled · ' + state.count + ' / ' + Ledang.required(state.stage) : '';
    get('scene').setAttribute('aria-label', title + '. ' + hint);
  }

  function play() {
    const now = performance.now();
    lastOffset = state.phase === 'moving' ? Ledang.offsetAt(now - start, state.stage, state.count) : 0;
    const previous = state;
    state = Ledang.advance(state, lastOffset);
    cancelAnimationFrame(frame);
    if (state.phase === 'moving') start = now;
    get('storage-status').hidden = LedangCheckpoint.store(state);
    refresh();
    if (state.phase === 'won') {
      get('ending-title').focus({preventScroll: true});
      get('game').scrollIntoView({block: 'start'});
    } else if (previous.phase === 'won') {
      get('action').focus();
    }
    if (state.phase === 'moving' && previous.count < state.count &&
        !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      get('amount').animate([{backgroundColor:'#ffdf82'}, {backgroundColor:'#d9e1c6'}], {duration:500});
    }
    paint();
  }

  get('journey').replaceChildren(...stages.map(makeSeal));
  get('action').addEventListener('click', play);
  get('replay').addEventListener('click', play);
  document.addEventListener('keydown', event => {
    if (event.code !== 'Space' || event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.target.closest('button,a,summary,details')) return;
    event.preventDefault();
    if (!event.repeat) play();
  });
  refresh();
  paint();
})();
