(() => {
  'use strict';

  const CENTER = 240;
  const WIDTH = 480;
  const ink = '#273637';
  const brass = {dark: '#7e5944', mid: '#c28b50', light: '#f3c071', shine: '#ffdfa0'};
  const silver = {dark: '#546a79', mid: '#819dab', light: '#bcd9d9', shine: '#f0f3d9'};

  function block(ctx, x, y, w, h, tone) {
    ctx.fillStyle = tone;
    ctx.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h));
  }

  // Draw an ellipse one pixel row at a time to keep its edge on the sprite grid.
  function oval(ctx, x, y, rx, ry, tone) {
    for (let row = -ry; row <= ry; row += 1) {
      const radius = Math.round(rx * Math.sqrt(Math.max(0, 1 - (row / ry) ** 2)));
      block(ctx, x - radius, y + row, radius * 2 + 1, 1, tone);
    }
  }

  function gem(ctx, x, y, size, tone) {
    for (let row = -size; row <= size; row += 1) {
      const reach = size - Math.abs(row);
      block(ctx, x - reach, y + row, reach * 2 + 1, 1, tone);
    }
  }

  function glint(ctx, x, y, size, color) {
    block(ctx, x, y - size, 1, size * 2 + 1, color);
    block(ctx, x - size, y, size * 2 + 1, 1, color);
  }

  function foreground(ctx, stage) {
    const tint = ['#341e3c55', '#22304f78', '#16354c65', '#173d2f53', '#44243875'][stage - 2];
    block(ctx, 0, 0, WIDTH, 240, tint);
    // Side-lit timber, an inlaid edge and a woven runner support each offering.
    block(ctx, 0, 192, WIDTH, 48, '#77503f');
    block(ctx, 0, 192, WIDTH, 2, '#ddab72');
    block(ctx, 0, 210, WIDTH, 1, '#9b6c50');
    block(ctx, 0, 222, WIDTH, 2, '#513e35');
    block(ctx, 0, 224, WIDTH, 16, '#423a35');
    const cloth = stage === 5 ? '#376656' : '#635363';
    block(ctx, 141, 192, 198, 32, cloth);
    for (const x of [146, 154, 325, 333]) block(ctx, x, 192, 2, 32, '#d5b072');
    for (let x = 166; x < 323; x += 13) {
      gem(ctx, x, 216, 3, '#c99c72');
      block(ctx, x, 216, 1, 1, cloth);
    }
    oval(ctx, CENTER, 197, 67, 4, '#302c3399');
  }

  function tray(ctx, metal) {
    oval(ctx, CENTER, 192, 31, 6, metal.dark);
    oval(ctx, CENTER, 190, 31, 4, metal.light);
    block(ctx, 225, 179, 30, 11, metal.mid);
    oval(ctx, CENTER, 176, 54, 8, metal.dark);
    oval(ctx, CENTER, 171, 72, 10, metal.mid);
    oval(ctx, CENTER, 165, 76, 9, metal.light);
    oval(ctx, CENTER, 164, 69, 6, metal.dark);
    oval(ctx, CENTER, 165, 61, 3, metal.mid);
    for (let x = 191; x <= 289; x += 14) gem(ctx, x, 176, 2, metal.shine);
    block(ctx, 190, 172, 33, 1, metal.shine);
  }

  function horizontalTarget(ctx, y, reach, active) {
    const tone = active ? '#fff2a4' : '#e0c58b';
    for (const direction of [-1, 1]) {
      const x = CENTER + direction * reach;
      const tip = direction < 0 ? x : x - 6;
      block(ctx, x - 1, y - 11, 3, 23, '#34483e');
      block(ctx, x, y - 11, 1, 23, tone);
      block(ctx, tip, y - 11, 7, 2, tone);
      block(ctx, tip, y + 10, 7, 2, tone);
    }
    if (active) glint(ctx, CENTER, y - 23, 3, tone);
  }

  function heart(ctx, x, y) {
    block(ctx, x - 6, y - 3, 5, 3, '#782f46');
    block(ctx, x + 1, y - 3, 5, 3, '#782f46');
    block(ctx, x - 7, y - 1, 14, 4, '#9c404d');
    block(ctx, x - 5, y, 10, 5, '#d96763');
    block(ctx, x - 3, y + 5, 6, 2, '#aa4951');
    block(ctx, x - 1, y + 7, 2, 2, '#7c3b4b');
    block(ctx, x - 4, y - 1, 2, 2, '#ffe4a9');
  }

  function mosquito(ctx, x, y) {
    oval(ctx, x - 10, y - 6, 9, 4, '#9fbdc6');
    oval(ctx, x + 10, y - 6, 9, 4, '#9fbdc6');
    block(ctx, x - 16, y - 8, 8, 2, '#eff6db');
    block(ctx, x + 6, y - 8, 8, 2, '#eff6db');
    for (const side of [-1, 1]) {
      block(ctx, x + 8 * side, y + 3, 2, 5, ink);
      block(ctx, x + 11 * side, y + 6, 3, 1, '#f2cc8d');
    }
    heart(ctx, x, y);
  }

  function lens(ctx) {
    for (let i = 0; i < 29; i += 1) {
      block(ctx, 267 + i, 133 + i, 6, 7, '#634c43');
      block(ctx, 268 + i, 133 + i, 3, 3, brass.mid);
    }
    oval(ctx, CENTER, 110, 35, 35, ink);
    oval(ctx, CENTER, 109, 33, 33, brass.light);
    oval(ctx, CENTER, 109, 29, 29, '#3b6163');
    oval(ctx, CENTER, 109, 26, 26, '#527778');
    block(ctx, 220, 91, 2, 6, '#b9ddcd');
    block(ctx, 222, 89, 5, 2, '#b9ddcd');
  }

  function collect(ctx, stage, shift, reach, settled, aligned) {
    const isTiny = stage === 3;
    tray(ctx, isTiny ? silver : brass);
    const y = isTiny ? 110 : 125;
    if (isTiny) lens(ctx);
    const x = CENTER + shift;
    if (!settled) horizontalTarget(ctx, y, reach, aligned);
    const spriteY = settled ? 156 : y;
    if (isTiny) {
      const near = Math.abs(shift) < 28 || settled;
      gem(ctx, x, spriteY, near ? 10 : 5, '#b6eacb');
      if (near) heart(ctx, x, spriteY - 1);
    } else mosquito(ctx, x, spriteY);
    if (settled) glint(ctx, CENTER + 26, 149, 4, brass.shine);
  }

  const glass = {dark:'#435e73', rim:'#b3d2d2', liquid:'#4889ad', bright:'#a7e4eb', shade:'#326d94'};
  const clay = {dark:'#506544', rim:'#c2cd91', liquid:'#a2b952', bright:'#e5df8a', shade:'#819844'};
  const JAR_MARK = 138;
  const LEVEL_RANGE = 150;

  function jarWidth(y) {
    if (y < 103) return 23;
    if (y < 116) return 23 + Math.floor((y - 102) / 2);
    if (y < 173) return 31;
    return 31 - Math.floor((y - 172) / 3);
  }

  function vessel(ctx, surface, palette) {
    for (let y = 91; y <= 192; y += 1) {
      const w = jarWidth(y);
      block(ctx, CENTER - w, y, 3, 1, palette.dark);
      block(ctx, CENTER + w - 3, y, 3, 1, palette.dark);
      const tone = y < surface ? '#d1e3c640' : palette.liquid;
      block(ctx, CENTER - w + 3, y, w * 2 - 6, 1, tone);
      if (y >= surface) block(ctx, CENTER + w - 7, y, 4, 1, palette.shade);
    }
    const surfaceWidth = jarWidth(surface) - 3;
    block(ctx, CENTER - surfaceWidth, surface - 1, surfaceWidth * 2, 3, palette.bright);
    block(ctx, 214, 117, 2, 41, '#eef2cf');
    block(ctx, 218, 120, 2, 10, '#dbe9c6');
    oval(ctx, CENTER, 90, 27, 5, palette.rim);
    oval(ctx, CENTER, 89, 22, 3, palette.dark);
    block(ctx, 222, 188, 36, 3, palette.rim);
  }

  function betel(ctx) {
    oval(ctx, 296, 191, 12, 7, '#74853d');
    oval(ctx, 299, 189, 11, 7, '#c99d56');
    oval(ctx, 301, 189, 7, 5, '#e2c487');
    block(ctx, 300, 185, 1, 8, '#a58057');
    block(ctx, 298, 187, 6, 1, '#a58057');
    oval(ctx, 312, 185, 10, 6, '#527751');
    oval(ctx, 319, 181, 8, 4, '#779057');
    block(ctx, 307, 185, 10, 1, '#9ca660');
  }

  function fill(ctx, stage, offset, margin, aligned, settled) {
    const surface = Math.round(JAR_MARK - offset * LEVEL_RANGE);
    const tolerance = Math.round(margin * LEVEL_RANGE);
    const palette = stage === 4 ? glass : clay;
    vessel(ctx, surface, palette);
    if (stage === 5) betel(ctx);
    for (const x of [196, 283]) {
      const tick = x < CENTER ? x : x - 6;
      block(ctx, x - 1, JAR_MARK - tolerance, 3, 2 * tolerance + 1, ink);
      block(ctx, x, JAR_MARK - tolerance, 1, 2 * tolerance + 1, brass.shine);
      block(ctx, tick, JAR_MARK - tolerance, 7, 2, brass.shine);
      block(ctx, tick, JAR_MARK + tolerance, 7, 2, brass.shine);
    }
    block(ctx, 202, JAR_MARK, 10, 2, brass.shine);
    block(ctx, 268, JAR_MARK, 10, 2, brass.shine);
    if (settled) {
      block(ctx, 220, 82, 40, 8, '#865840');
      oval(ctx, CENTER, 82, 20, 4, '#dcab74');
      block(ctx, 225, 84, 10, 1, '#edc88a');
      block(ctx, 247, 86, 7, 1, '#a27351');
    }
    if (aligned) glint(ctx, 263, 88, 4, '#fff6c6');
  }

  function bowl(ctx, shift, reach, settled, aligned) {
    oval(ctx, CENTER, 193, 30, 5, brass.dark);
    oval(ctx, CENTER, 190, 29, 5, brass.light);
    for (let y = 143; y <= 187; y += 1) {
      const radius = 26 + Math.round(40 * Math.sqrt((187 - y) / 44));
      block(ctx, CENTER - radius, y, radius * 2, 1, brass.dark);
      block(ctx, CENTER - radius + 4, y, radius * 2 - 15, 1, brass.mid);
    }
    oval(ctx, CENTER, 143, 68, 8, brass.light);
    oval(ctx, CENTER, 138, 63, 7, brass.dark);
    oval(ctx, CENTER, 136, 59, 6, brass.mid);
    for (let x = 203; x <= 277; x += 12) gem(ctx, x, 160, 3, brass.shine);
    oval(ctx, CENTER, 134, 15, 3, '#63443a');
    const y = settled ? 131 : 106;
    if (!settled) horizontalTarget(ctx, y, reach, aligned);
    const x = CENTER + shift;
    oval(ctx, x, y, 13, 11, '#693a4b');
    oval(ctx, x, y - 2, 12, 10, '#ad5059');
    oval(ctx, x, y - 2, 9, 8, '#c65f60');
    gem(ctx, x, y - 2, 4, '#efbc84');
    gem(ctx, x, y - 2, 2, '#9c4652');
    if (settled) glint(ctx, CENTER + 18, 121, 4, brass.shine);
  }

  function draw(ctx, state, offset) {
    const settled = state.phase === 'landed' || state.phase === 'won';
    const displacement = settled ? 0 : offset;
    const margin = globalThis.Ledang.margin(state.stage);
    const aligned = Math.abs(displacement) <= margin;
    const shift = Math.round(WIDTH * displacement);
    const reach = Math.round(WIDTH * margin);
    foreground(ctx, state.stage);
    if (state.stage < 4) collect(ctx, state.stage, shift, reach, settled, aligned);
    else if (state.stage < 6) fill(ctx, state.stage, displacement, margin, aligned, settled);
    else bowl(ctx, shift, reach, settled, aligned);
  }

  Object.assign(globalThis, {OfferingScene: Object.freeze({draw})});
})();
