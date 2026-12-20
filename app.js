const $ = (id) => document.getElementById(id);

// Contour lines behind the page.
document.querySelector('.topo').innerHTML = Array.from({ length: 16 }, (_, ring) => {
  const points = Array.from({ length: 48 }, (_, i) => {
    const a = (i / 48) * Math.PI * 2;
    const r = 40 + ring * 52 + Math.sin(a * 3 + ring * 0.6) * (8 + ring * 3) + Math.cos(a * 5 - ring) * 9;
    return `${(430 + Math.cos(a) * r * 1.25).toFixed(1)},${(560 + Math.sin(a) * r).toFixed(1)}`;
  });
  return `<path style="animation-delay:${-ring * 0.5}s" d="M${points.join('L')}Z"/>`;
}).join('');

function add(className, text) {
  const el = document.createElement('div');
  el.className = `msg ${className}`;
  el.textContent = text;
  $('log').append(el);
  $('log').scrollTop = $('log').scrollHeight;
  return el;
}

(async () => {
  const docs = await (await fetch('faq.json')).json();
  const search = FaqSearch.createIndex(docs);
  $('routes').innerHTML = docs.map((d) => `<li data-id="${d.id}">${d.title}</li>`).join('');

  function ask(question) {
    add('me', question);
    const typing = add('bot typing', '');
    typing.innerHTML = '<i></i><i></i><i></i>';
    setTimeout(() => {
      typing.remove();
      const result = FaqSearch.answer(search, question);
      document.querySelectorAll('#routes li').forEach((li) => li.classList.toggle('lit', li.dataset.id === result.doc?.id));
      if (result.type === 'handoff') {
        add('bot', 'I do not have that in our FAQ, so I will not guess. Write to the front desk and a person will answer you.');
      } else {
        const bubble = add('bot', result.doc.answer);
        const source = document.createElement('div');
        source.className = 'source';
        source.innerHTML = `From “${result.doc.title}” <span class="meter" title="Share of your words found"><i style="width:${result.confidence}%"></i></span>`;
        bubble.append(source);
        $('log').scrollTop = $('log').scrollHeight;
      }
    }, 650);
  }

  for (const q of ['How much is a month?', 'I never climbed before', 'Can my kid come?', 'Where can I park?']) {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = q;
    b.onclick = () => ask(q);
    $('chips').append(b);
  }
  $('ask').addEventListener('submit', (event) => {
    event.preventDefault();
    const q = $('q').value.trim();
    if (q) ask(q);
    $('q').value = '';
  });
  add('bot', 'Hi! I can answer questions about Cumbre. Try one of the suggestions below.');
})();
