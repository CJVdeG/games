const { test } = require('node:test');
const assert = require('node:assert/strict');
const { newGame, advance, offsetAt } = require('../dist/bridge.js');

test('the first action sets the unbuilt gold span moving', () => {
  const state = Object.freeze(newGame());

  const moving = advance(state);

  assert.deepEqual(moving, { stage: 0, phase: 'moving', misses: 0, count: 0 });
  assert.deepEqual(state, { stage: 0, phase: 'ready', misses: 0, count: 0 });
});

test('either edge of the landing zone supports the bridge', () => {
  const moving = Object.freeze(advance(newGame()));

  const left = advance(moving, -0.035);
  const right = advance(moving, 0.035);

  assert.equal(left.phase, 'landed');
  assert.equal(right.phase, 'landed');
  assert.equal(moving.phase, 'moving');
});

test('a span outside the zone can be retried on its current crossing', () => {
  const gold = advance(advance(newGame()), 0);
  const silver = advance(gold);

  const firstMiss = advance(silver, -0.0351);
  const secondMiss = advance(advance(firstMiss), 0.0351);

  assert.deepEqual(firstMiss, { stage: 1, phase: 'missed', misses: 1, count: 0 });
  assert.deepEqual(secondMiss, { stage: 1, phase: 'missed', misses: 2, count: 0 });
});

test('the gold span sweeps the width and returns through the target on each pass', () => {
  const moments = [0, 1000, 2000, 3000, 4000];

  const offsets = moments.map(time => offsetAt(time, 0));

  assert.deepEqual(offsets, [-0.22, 0, 0.22, 0, -0.22]);
});

test('silver crosses the same width sooner than gold', () => {
  const silver = [0, 800, 1600, 2400, 3200].map(time => offsetAt(time, 1));
  const gold = offsetAt(800, 0);

  assert.deepEqual(silver, [-0.22, 0, 0.22, 0, -0.22]);
  assert.ok(gold < -0.035);
});

test('each condition must be fulfilled before the next starts, with victory only at the seventh', () => {
  const targets = [1, 1, 7, 7, 7, 7, 1];
  let state = newGame();

  for (const [stage, target] of targets.entries()) {
    state = advance(state);
    assert.deepEqual(state, { stage, phase: 'moving', count: 0, misses: 0 });
    for (let count = 1; count <= target; count++) {
      state = advance(Object.freeze(state), 0);
      assert.equal(state.count, count);
      if (count < target) assert.equal(state.phase, 'moving');
    }
    assert.equal(state.phase, stage === 6 ? 'won' : 'landed');
  }

  assert.deepEqual(advance({ ...state, misses: 3 }), { stage: 0, phase: 'moving', misses: 0, count: 0 });
});

test('missing a collection target keeps the trays already gathered', () => {
  const partial = Object.freeze({ stage: 2, phase: 'moving', count: 4, misses: 1 });

  const missed = advance(partial, -0.061);
  const retry = advance(missed);
  const collected = advance(retry, 0.06);

  assert.deepEqual(missed, { stage: 2, phase: 'missed', count: 4, misses: 2 });
  assert.deepEqual(collected, { stage: 2, phase: 'moving', count: 5, misses: 2 });
});

test('collection sweeps start on alternating sides and cross the target on time', () => {
  const collectionStages = [[2, 600], [3, 550], [4, 650], [5, 600], [6, 800]];

  for (const [stage, firstCrossing] of collectionStages) {
    const initial = offsetAt(0, stage);
    const reversed = offsetAt(0, stage, 1);

    assert.equal(initial, -0.22);
    assert.equal(reversed, 0.22);
    assert.ok(Math.abs(offsetAt(firstCrossing, stage)) < 1e-10);
    assert.equal(offsetAt(firstCrossing * 2, stage), 0.22);
  }
});

test('the displayed target width and count match the boundaries used during play', () => {
  const { required, margin } = require('../dist/bridge.js');
  for (let stage = 0; stage < 7; stage++) {
    const count = required(stage) - 1;
    const state = { stage, count, phase: 'moving', misses: 0 };

    const edgeHit = advance(state, margin(stage));
    const outside = advance(state, -margin(stage) - 0.0001);

    assert.equal(edgeHit.phase, stage === 6 ? 'won' : 'landed');
    assert.equal(outside.phase, 'missed');
  }
});
