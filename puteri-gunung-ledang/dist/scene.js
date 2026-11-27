(() => {
  'use strict';
  const ctx = document.getElementById('overlay').getContext('2d');
  const WIDTH = 480;
  const LEFT_FOOT = 168;
  const SPAN = 144;
  const palettes = [
    {shadow: '#694936', stone: '#bd813f', light: '#ffdd81', cap: '#fff0b3'},
    {shadow: '#505778', stone: '#91abbc', light: '#e7ecdc', cap: '#fff6e7'}
  ];

  function block(x, y, width, height, color) {
    ctx.fillStyle = color;
    ctx.fillRect(Math.round(x), Math.round(y), width, height);
  }

  function footings(y, active) {
    for (const x of [LEFT_FOOT, LEFT_FOOT + SPAN]) {
      block(x - 9, y + 1, 18, 7, '#434643');
      block(x - 8, y, 16, 4, '#ad9e7c');
      block(x - 9, y - 1, 18, 2, '#ebe0a8');
      if (active) {
        block(x - 1, y - 18, 2, 16, '#473f37');
        block(x - 3, y - 22, 6, 5, '#ffe4a0');
        block(x - 1, y - 24, 2, 9, '#fff8d9');
      }
    }
  }

  function drawSpan(left, y, material) {
    const {shadow, stone, light, cap} = palettes[material];
    // Each section is corbelled below, leaving light visible through the arches.
    for (let dx = 0; dx < SPAN; dx += 2) {
      const arch = 1 - Math.sin(Math.PI * (dx % 36) / 36);
      const depth = 3 + Math.round(arch * 7);
      block(left + dx, y, 2, depth, shadow);
      block(left + dx, y + 1, 2, Math.max(1, depth - 3), stone);
    }
    block(left - 2, y - 2, SPAN + 4, 3, light);
    block(left, y - 6, SPAN, 1, stone);
    for (let dx = 0; dx <= SPAN; dx += 12) {
      block(left + dx - 1, y - 8, 2, 6, shadow);
      block(left + dx - 2, y - 9, 4, 2, cap);
    }
    block(left - 2, y - 3, SPAN + 4, 1, cap);
  }

  function drawPrincess() {
    // A small figure in a long kain and trailing selendang, facing the crossing.
    const pixels = ['    g   ','   ggg  ','   kkk  ','  sssk  ','   ss   ','   gvv  ',
      '  vvvv  ',' svvvvp ','  vvvv p','  vppv  ','  pppp  ','  ppppp ',' pppppp ',' k    k '];
    const colors = {g:'#f8cf70', k:'#393335', s:'#c78b63', v:'#d79ab3', p:'#804e70'};
    pixels.forEach((row,i) => [...row].forEach((pixel,j) => {
      if (colors[pixel]) block(330+j, 151+i, 1, 1, colors[pixel]);
    }));
  }

  function draw(state, offset) {
    ctx.clearRect(0, 0, WIDTH, 240);
    if (state.stage >= 2) {
      OfferingScene.draw(ctx, state, offset);
      return;
    }
    const isFixed = state.phase === 'landed' || state.phase === 'won';
    const level = state.stage === 0 ? 159 : 167;
    footings(159, state.stage === 0 && !isFixed);
    if (state.stage === 1) {
      drawSpan(LEFT_FOOT, 158, 0);
      footings(167, !isFixed);
    }
    if (isFixed) drawSpan(LEFT_FOOT, level - 1, state.stage);
    else {
      const y = state.phase === 'missed' ? level + 16 : level - 27;
      drawSpan(LEFT_FOOT + offset * WIDTH, y, state.stage);
    }
    drawPrincess();
  }

  Object.assign(globalThis, {LedangScene: Object.freeze({draw})});
})();
