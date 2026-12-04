// Aplica o tema salvo antes da primeira pintura. Fica num arquivo (e não inline no
// HTML) para a CSP do site não precisar liberar script por hash.
try {
  var t = localStorage.getItem('theme');
  if (t) document.documentElement.dataset.theme = t;
} catch (e) {}
