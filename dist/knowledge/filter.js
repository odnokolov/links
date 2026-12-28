const clean = text => text.toLowerCase().replaceAll('ё', 'е');
const field = document.querySelector('#search');
const groups = [...document.querySelectorAll('.questions')];
const chips = document.querySelector('.chips');
function filterQuestions() {
  const words = clean(field.value.trim()).split(/\s+/);
  let count = 0;
  for (const group of groups) {
    for (const link of group.querySelectorAll('.listing')) {
      const text = clean(link.dataset.topic + ' ' + link.textContent);
      link.hidden = !words.every(word => text.includes(word));
      if (!link.hidden) count++;
    }
    group.hidden = !group.querySelector('.listing:not([hidden])');
  }
  chips.hidden = !!field.value.trim();
  document.querySelector('#count').textContent = count ? 'Найдено вопросов · ' + count : 'Совпадений нет. Попробуйте другое слово.';
}
field.addEventListener('input', filterQuestions);
document.querySelector('#lookup').hidden = false;
filterQuestions();
