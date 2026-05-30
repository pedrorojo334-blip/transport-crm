// Confirm before destructive actions
function confirmar(msg) {
  return window.confirm(msg || '¿Estás seguro?');
}

// Show current date in topbar
(function () {
  const el = document.getElementById('current-date');
  if (el) {
    const d = new Date();
    el.textContent = d.toLocaleDateString('es-MX', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' });
  }
})();

// Auto-dismiss flash messages after 5s
(function () {
  const alerts = document.querySelectorAll('.alert');
  alerts.forEach(a => {
    setTimeout(() => {
      a.style.transition = 'opacity .4s';
      a.style.opacity = '0';
      setTimeout(() => a.remove(), 400);
    }, 5000);
  });
})();
