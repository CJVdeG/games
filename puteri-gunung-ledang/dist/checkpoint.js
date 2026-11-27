(() => {
  'use strict';
  const KEY = 'ledang.seven-conditions.v1';
  function restore() {
    try {
      const saved = JSON.parse(localStorage.getItem(KEY));
      if (!saved || !Number.isInteger(saved.stage) || saved.stage < 0 ||
          saved.stage >= LedangConditions.length || !Number.isInteger(saved.count) ||
          !Number.isSafeInteger(saved.misses) || saved.misses < 0) return Ledang.newGame();
      const quota = Ledang.required(saved.stage);
      if (saved.count < 0 || saved.count > quota) return Ledang.newGame();
      const isLast = saved.stage === LedangConditions.length - 1;
      const phase = saved.count === quota ? (isLast ? 'won' : 'landed') : 'ready';
      return {stage: saved.stage, count: saved.count, misses: saved.misses, phase};
    } catch {
      return Ledang.newGame();
    }
  }

  function store({stage, count, misses}) {
    try {
      localStorage.setItem(KEY, JSON.stringify({stage, count, misses}));
      return true;
    } catch {
      return false;
    }
  }
  Object.assign(globalThis, {LedangCheckpoint: Object.freeze({restore, store})});
})();
