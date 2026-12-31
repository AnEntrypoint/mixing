const q = document.getElementById('q');
if (q) {
  const items = [...document.querySelectorAll('.list li')];
  const sections = [...document.querySelectorAll('main > section')];
  const none = document.getElementById('none');
  const run = () => {
    const words = q.value.toLowerCase().split(/\s+/).filter(Boolean);
    let n = 0;
    for (const li of items) {
      const ok = words.every((w) => li.dataset.w.includes(w));
      li.hidden = !ok;
      n += ok;
    }
    for (const s of sections) s.hidden = !s.querySelector('li:not([hidden])');
    none.hidden = n > 0;
  };
  q.addEventListener('input', run);
  if (q.value) run();
}
