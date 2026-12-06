// Prépare le message de demande de devis (aucune donnée n'est envoyée).
document.addEventListener('DOMContentLoaded', () => {
  const f = document.querySelector('#form');
  if (!f) return;
  const s = document.querySelector('#service');
  const v = new URLSearchParams(location.search).get('service');
  if ([...s.options].some(o => o.value === v)) s.value = v;
  f.addEventListener('submit', e => {
    e.preventDefault();
    const d = new FormData(f);
    document.querySelector('#message').value =
      `Bonjour, je souhaite un devis.\nNom : ${d.get('nom')}\nCommune : ${d.get('ville')}\nPrestation : ${s.selectedOptions[0].text}\nProjet : ${d.get('projet')}`;
    document.querySelector('#result').hidden = false;
  });
  document.querySelector('#copy').addEventListener('click', async () => {
    const m = document.querySelector('#message');
    const st = document.querySelector('#status');
    try { await navigator.clipboard.writeText(m.value); st.textContent = 'Message copié.'; }
    catch { m.select(); st.textContent = 'Sélectionnez et copiez le message manuellement.'; }
  });
  document.querySelector('#photos').addEventListener('change', e => {
    document.querySelector('#preview').textContent =
      e.target.files.length + ' photo(s) sélectionnée(s) : pensez à les joindre dans Facebook.';
  });
});
