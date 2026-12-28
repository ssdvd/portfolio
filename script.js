(function () {
  var root = document.documentElement;

  // alternância de tema (claro/escuro), lembrando a escolha
  document.getElementById('theme').addEventListener('click', function (e) {
    var current = root.dataset.theme ||
      (window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark');
    var next = current === 'dark' ? 'light' : 'dark';
    var trocar = function () { root.dataset.theme = next; };
    try { localStorage.setItem('theme', next); } catch (erro) {}
    if (!document.startViewTransition || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return trocar();
    // o tema novo abre em círculo a partir do botão
    var b = e.currentTarget.getBoundingClientRect();
    var x = b.left + b.width / 2, y = b.top + b.height / 2;
    var raio = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    document.startViewTransition(trocar).ready.then(function () {
      root.animate({ clipPath: ['circle(0 at ' + x + 'px ' + y + 'px)', 'circle(' + raio + 'px at ' + x + 'px ' + y + 'px)'] },
        { duration: 550, easing: 'cubic-bezier(.6,0,.2,1)', pseudoElement: '::view-transition-new(root)' });
    }).catch(function () {});
  });

  // filtro dos projetos
  var chips = document.querySelectorAll('.chip');
  var projects = document.querySelectorAll('.project');
  chips.forEach(function (chip) {
    chip.addEventListener('click', function () {
      var filter = chip.dataset.filter;
      chips.forEach(function (c) {
        var on = c === chip;
        c.classList.toggle('on', on);
        c.setAttribute('aria-pressed', on);
      });
      projects.forEach(function (p) {
        p.hidden = filter !== 'all' && p.dataset.cat !== filter;
      });
    });
  });

  document.getElementById('year').textContent = new Date().getFullYear();
})();
