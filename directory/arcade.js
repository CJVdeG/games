(() => {
  'use strict';
  const catalog = JSON.parse(document.getElementById('catalog').textContent);
  const button = document.getElementById('launch');
  const left = document.getElementById('left-shelf');
  const right = document.getElementById('right-shelf');
  const make = (tag, className, text) => {
    const element = document.createElement(tag);
    element.className = className;
    if (text) element.textContent = text;
    return element;
  };

  function cartridge(game) {
    const link = make('a', 'cartridge');
    link.href = '/' + encodeURIComponent(game.slug) + '/';
    const top = make('div', 'cart-top');
    top.append(make('span', 'cart-ribs'), make('span', 'cart-status'));
    const sleeve = make('div', 'sleeve');
    const screen = make('div', 'cart-image');
    if (game.image) {
      const picture = make('img', 'cover');
      picture.src = game.image;
      picture.alt = '';
      screen.append(picture);
    }
    const info = make('div', 'cart-info');
    info.append(make('span', 'genre', game.tag || 'Browser game'), make('h2', '', game.title),
      make('p', '', game.description));
    sleeve.append(screen, info);
    const end = make('div', 'cart-bottom');
    end.append(make('span', 'contacts'), make('span', 'play-link', 'Play game'));
    link.append(top, sleeve, end);
    return link;
  }

  catalog.forEach((game, index) => {
    const link = cartridge(game);
    if (index % 2 === 0) left.append(link);
    else right.insertBefore(link, right.lastElementChild);
  });
  document.getElementById('total').textContent =
    catalog.length + (catalog.length === 1 ? ' cartridge' : ' cartridges') + ' in the library';
  if (!catalog.length) {
    left.append(make('p', 'empty', 'The cartridge library is empty.'));
    return;
  }
  button.disabled = false;
  button.addEventListener('click', () => {
    const game = catalog[Math.floor(Math.random() * catalog.length)];
    window.location.assign('/' + encodeURIComponent(game.slug) + '/');
  });
})();
