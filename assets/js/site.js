// Galerie (zoom + filtres) et formulaire de devis (ouvre la messagerie, rien n'est envoyé par le site).
function zoom(el){const d=document.getElementById('photo');if(!d)return;d.querySelector('img').src=el.querySelector('img').src;d.querySelector('img').alt=el.querySelector('img').alt;d.showModal()}
function filterPhotos(btn,cat){document.querySelectorAll('.filters button').forEach(b=>b.classList.toggle('active',b===btn));document.querySelectorAll('figure[data-cat]').forEach(f=>f.hidden=cat!=='all'&&f.dataset.cat!==cat)}
document.addEventListener('DOMContentLoaded',()=>{
  const wanted=new URLSearchParams(location.search).get('service');
  document.querySelectorAll('#quote').forEach(f=>{
    const sel=f.querySelector('select[name=service]');
    if(wanted&&[...sel.options].some(o=>o.value===wanted))sel.value=wanted;
    f.addEventListener('submit',e=>{
      e.preventDefault();
      const d=new FormData(f);
      const lines=['Bonjour, je souhaite un devis.','',
        'Nom : '+d.get('nom'),'Téléphone : '+d.get('tel'),'E-mail : '+(d.get('email')||'-'),
        'Commune : '+d.get('commune'),'Prestation : '+sel.selectedOptions[0].text,'','Projet :',d.get('message')];
      location.href='mailto:yohannmichaut91@gmail.com?subject='+encodeURIComponent('Demande de devis - '+sel.selectedOptions[0].text+' - '+d.get('commune'))+'&body='+encodeURIComponent(lines.join('\n'));
    });
  });
});
