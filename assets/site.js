// Lọc dự án (trang hồ sơ năng lực)
const buttons = [...document.querySelectorAll('.filt button')];
const projects = [...document.querySelectorAll('#duan article')];
function show(key) {
  buttons.forEach(b => b.setAttribute('aria-pressed', b.dataset.f === key));
  projects.forEach(a => { a.hidden = key !== 'all' && !a.dataset.g.split(' ').includes(key); });
  document.querySelector('.more').hidden = !document.querySelector('.more article:not([hidden])');
}
if (buttons.length) {
  buttons.forEach(b => b.addEventListener('click', () => show(b.dataset.f)));
  document.querySelectorAll('.tl a').forEach(a => a.addEventListener('click', () => show('all')));
}
// Sao chép email
document.querySelectorAll('[data-copy]').forEach(b => {
  const label = b.textContent;
  b.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(b.dataset.copy); b.textContent = 'Đã sao chép'; }
    catch { b.textContent = 'Hãy chọn và sao chép email'; }
    setTimeout(() => { b.textContent = label; }, 2000);
  });
});
