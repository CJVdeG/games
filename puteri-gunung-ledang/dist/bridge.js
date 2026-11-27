(() => {
  'use strict';

  const MAX_OFFSET = 0.22;
  const CONDITIONS = [
    { required: 1, margin: 0.035, periodMs: 4000 },
    { required: 1, margin: 0.035, periodMs: 3200 },
    { required: 7, margin: 0.060, periodMs: 2400 },
    { required: 7, margin: 0.055, periodMs: 2200 },
    { required: 7, margin: 0.060, periodMs: 2600 },
    { required: 7, margin: 0.055, periodMs: 2400 },
    { required: 1, margin: 0.045, periodMs: 3200 }
  ];

  function newGame() {
    return { stage: 0, phase: 'ready', misses: 0, count: 0 };
  }

  function required(stage) {
    return CONDITIONS[stage].required;
  }

  function margin(stage) {
    return CONDITIONS[stage].margin;
  }

  function offsetAt(elapsedMs, stage, count = 0) {
    const { periodMs } = CONDITIONS[stage];
    const progress = (elapsedMs % periodMs) / periodMs;
    const triangle = 1 - 4 * Math.abs(progress - 0.5);
    const direction = count % 2 === 0 ? 1 : -1;
    return MAX_OFFSET * triangle * direction;
  }

  function attempt(state, offset) {
    if (!Number.isFinite(offset) || Math.abs(offset) > margin(state.stage)) {
      return { ...state, phase: 'missed', misses: state.misses + 1 };
    }
    const count = state.count + 1;
    if (count < required(state.stage)) return { ...state, count };
    const isFinal = state.stage === CONDITIONS.length - 1;
    return { ...state, count, phase: isFinal ? 'won' : 'landed' };
  }

  function advance(state, offset) {
    switch (state.phase) {
      case 'won':
        return { ...newGame(), phase: 'moving' };
      case 'ready':
      case 'missed':
        return { ...state, phase: 'moving' };
      case 'landed':
        return { ...state, stage: state.stage + 1, count: 0, phase: 'moving' };
      case 'moving':
        return attempt(state, offset);
      default:
        throw new RangeError('Unknown game phase.');
    }
  }

  const api = Object.freeze({ newGame, advance, required, margin, offsetAt });
  if (typeof module === 'object' && module.exports) {
    module.exports = api;
  } else {
    Object.assign(globalThis, { Ledang: api });
  }
})();
