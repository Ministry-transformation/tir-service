const input = document.querySelector('#engine-search');
const designButtons = document.querySelectorAll('[data-design-choice]');
function setDesign(choice) {
  document.documentElement.dataset.design = choice;
  designButtons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.designChoice === choice)));
  try { localStorage.setItem('tirDesign', choice); } catch { /* Switching still works on this page. */ }
  const url = new URL(location.href);
  if (url.searchParams.has('design')) {
    url.searchParams.set('design', choice);
    history.replaceState(null, '', url);
  }
}
designButtons.forEach(button => button.addEventListener('click', () => setDesign(button.dataset.designChoice)));
setDesign(document.documentElement.dataset.design || '1');
const engines = [...document.querySelectorAll('#engine-list span')];
const empty = document.querySelector('#no-results');
const searchStatus = document.querySelector('#engine-search-status');
const transliteration = { а:'a', б:'b', в:'v', д:'d', з:'z', к:'k', м:'m', р:'r', т:'t', у:'u', я:'ya' };
const normalize = value => value.toLocaleLowerCase('uk')
  .replace(/[абвдзкмртуя]/g, letter => transliteration[letter])
  .replace(/[^\p{L}\p{N}]/gu, '');
const brandFilters = document.querySelectorAll('[data-brand]');
function filterEngines() {
  brandFilters.forEach(button => button.setAttribute('aria-pressed', String(normalize(button.dataset.brand) === normalize(input.value))));
  const query = normalize(input.value);
  let visible = 0;
  engines.forEach(engine => {
    const match = normalize(engine.textContent).includes(query);
    engine.hidden = !match;
    if (match) visible++;
  });
  empty.hidden = visible > 0;
  if (searchStatus) searchStatus.textContent = query ? `Знайдено: ${visible} із ${engines.length}` : '';
}
if (input && empty) {
  input.addEventListener('input', filterEngines);
  function showModels(value) {
    input.value = value;
    filterEngines();
    input.scrollIntoView({block:'center'});
  }
  brandFilters.forEach(button => button.addEventListener('click', () =>
    showModels(button.getAttribute('aria-pressed') === 'true' ? '' : button.dataset.brand)));
  document.querySelector('[data-reset-models]')?.addEventListener('click', () => showModels(''));
  filterEngines();
}

const form = document.querySelector('#request-form');
if (form) {
  const params = new URLSearchParams(location.search);
  const typeField = document.querySelector('#request-type');
  const modelField = document.querySelector('#request-engine');
  const detailsField = document.querySelector('#request-description');
  const requestText = document.querySelector('#request-text');
  const result = document.querySelector('#request-result');
  const requestStatus = document.querySelector('#request-status');
  const copyStatus = document.querySelector('#copy-status');
  const modelLabel = form.querySelector('label[for="request-engine"]');
  const service = params.get('service');
  const isParts = location.hash === '#parts' || params.get('type') === 'parts';
  const selected = [...typeField.options].find(option => option.dataset.service === (isParts ? 'parts' : service));
  if (selected) typeField.value = selected.value;

  function updateModelField() {
    const type = typeField.selectedOptions[0].dataset.service;
    if (type === 'transmission') {
      modelLabel.textContent = 'Модель або маркування КПП (якщо відомо)';
      modelField.placeholder = 'Вкажіть маркування коробки передач';
      return;
    }
    const vehicleRequest = ['diagnostics', 'suspension', 'fuel', 'cooling', 'brakes', 'electrical'].includes(type);
    modelLabel.textContent = vehicleRequest ? 'Марка й модель техніки (якщо відомо)' : 'Модель або маркування двигуна (якщо відомо)';
    modelField.placeholder = vehicleRequest ? 'Вкажіть марку та модель' : 'Наприклад, точне маркування двигуна';
  }

  updateModelField();
  typeField.addEventListener('change', updateModelField);
  if (params.has('engine')) modelField.value = params.get('engine').slice(0, 100);
  if (params.has('item')) detailsField.value = 'Потрібна деталь: ' + params.get('item').slice(0, 200);
  form.addEventListener('input', () => {
    detailsField.setCustomValidity('');
    result.hidden = true;
    requestStatus.textContent = '';
    copyStatus.textContent = '';
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    const type = typeField.value;
    const model = modelField.value.trim();
    const details = detailsField.value.trim();
    if (!details) {
      detailsField.setCustomValidity('Опишіть несправність або вкажіть потрібну деталь.');
      detailsField.reportValidity();
      return;
    }
    const requestKind = typeField.selectedOptions[0].dataset.service;
    const subject = requestKind === 'transmission' ? 'КПП' : ['engine', 'parts'].includes(requestKind) ? 'Двигун' : 'Техніка';
    const modelLine = model ? `\n${subject}: ${model}` : '';
    requestText.value = `Вітаю! ${type}.${modelLine}\nЗапит: ${details}`;
    result.hidden = false;
    requestStatus.textContent = 'Текст готовий до копіювання.';
    copyStatus.textContent = '';
    requestText.focus();
  });
  document.querySelector('#copy-request').addEventListener('click', async () => {
    const field = document.querySelector('#request-text');
    try {
      await navigator.clipboard.writeText(field.value);
      copyStatus.textContent = 'Текст скопійовано. Заявку не надіслано.';
    } catch {
      field.focus();
      field.select();
      copyStatus.textContent = 'Не вдалося скопіювати автоматично. Скопіюйте виділений текст вручну.';
    }
  });
}

// Local callback mockup: no personal data is sent or persisted.
function setupCallbackForm(form) {
  const nameField = form.querySelector('[data-callback-name]');
  const phoneField = form.querySelector('[data-callback-phone]');
  const submit = form.querySelector('button[type="submit"]');
  const result = form.querySelector('.callback-result');
  const field = result.querySelector('textarea');
  const status = result.querySelector('[role="status"]');
  form.addEventListener('submit', event => {
    event.preventDefault();
    const name = nameField.value.trim();
    const phone = phoneField.value.trim();
    const digits = phone.replace(/\D/g, '');
    if (!name) {
      nameField.setCustomValidity('Вкажіть ваше ім’я.');
      nameField.reportValidity();
      return;
    }
    nameField.setCustomValidity('');
    if (!/^\+?[\d\s().-]+$/.test(phone) || digits.length < 9 || digits.length > 15) {
      phoneField.setCustomValidity('Введіть 9–15 цифр номера телефону.');
      phoneField.reportValidity();
      return;
    }
    phoneField.setCustomValidity('');
    field.value = `Вітаю! Мене звати ${name}. Прошу консультацію щодо діагностики або ремонту техніки. Телефон: ${phone}`;
    result.hidden = false;
    status.textContent = 'Текст готовий до копіювання.';
    field.focus();
  });
  form.addEventListener('input', () => {
    nameField.setCustomValidity('');
    phoneField.setCustomValidity('');
    result.hidden = true;
    status.textContent = '';
  });
  submit.disabled = false;
  result.querySelector('[data-copy-callback]').addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(field.value); status.textContent = 'Текст скопійовано. Заявку не надіслано.'; }
    catch { field.focus(); field.select(); status.textContent = 'Скопіюйте виділений текст вручну.'; }
  });
}
document.querySelectorAll('[data-callback-form]').forEach(setupCallbackForm);

const popup = document.createElement('dialog');
popup.className = 'callback-dialog';
popup.setAttribute('aria-labelledby', 'callback-title');
popup.innerHTML = `<div class="callback-dialog-inner"><button type="button" class="callback-close" aria-label="Закрити">×</button><h2 id="callback-title">Потрібна консультація?</h2><p class="callback-dialog-intro">Вітаємо! Допоможемо обговорити стан вашої техніки та можливість ремонту. Підготуйте текст для дзвінка або повідомлення.</p><form data-callback-form><label>Ваше ім’я<input data-callback-name autocomplete="name" maxlength="100" required placeholder="Як до вас звертатися"></label><label>Номер телефону<input data-callback-phone type="tel" autocomplete="tel" inputmode="tel" maxlength="25" required placeholder="+380"></label><button class="button" type="submit" disabled>Підготувати текст <span aria-hidden="true">↗</span></button><p class="callback-note">Скопіюйте текст звернення. Запит не надсилається автоматично.</p><div class="callback-result" hidden><label>Текст звернення<textarea rows="3" readonly></textarea></label><button class="outline-button" type="button" data-copy-callback>Скопіювати текст</button><p role="status"></p></div></form></div>`;
document.body.append(popup);
setupCallbackForm(popup.querySelector('form'));
popup.querySelector('.callback-close').addEventListener('click', () => popup.close());
popup.addEventListener('click', event => { if (event.target === popup) popup.close(); });
try {
  const firstVisit = Number(sessionStorage.getItem('tirVisitStart')) || Date.now();
  sessionStorage.setItem('tirVisitStart', String(firstVisit));
  if (!sessionStorage.getItem('tirPopupShown')) {
    let ready = false;
    const showWhenAppropriate = () => {
      if (['#quick-feedback', '#request-form'].includes(location.hash)) return;
      if (!ready || document.hidden || document.activeElement?.closest('form,input,select,textarea')) return;
      if (typeof popup.showModal === 'function' && !popup.open && !sessionStorage.getItem('tirPopupShown')) {
        popup.showModal();
        sessionStorage.setItem('tirPopupShown', '1');
      }
    };
    setTimeout(() => { ready = true; showWhenAppropriate(); }, Math.max(0, 50000 - (Date.now() - firstVisit)));
    document.addEventListener('visibilitychange', showWhenAppropriate);
    document.addEventListener('focusout', () => setTimeout(showWhenAppropriate, 0));
    document.querySelectorAll('form').forEach(existingForm => existingForm.addEventListener('submit', () => {
      if (existingForm !== popup.querySelector('form')) sessionStorage.setItem('tirPopupShown', '1');
    }));
  }
} catch { /* Storage unavailable: keep browsing and the inline form functional. */ }

document.querySelectorAll('[data-copy-example]').forEach(button => {
  button.hidden = false;
  button.addEventListener('click', async () => {
    const sample = button.previousElementSibling;
    const status = button.nextElementSibling;
    try {
      await navigator.clipboard.writeText(sample.textContent.slice(1, -1));
      status.textContent = 'Скопійовано. Замініть дані прикладу на свої.';
    } catch {
      const selection = window.getSelection();
      const range = document.createRange();
      range.selectNodeContents(sample.firstChild);
      range.setStart(sample.firstChild, 1);
      range.setEnd(sample.firstChild, sample.textContent.length - 1);
      selection.removeAllRanges();
      selection.addRange(range);
      status.textContent = 'Скопіюйте виділений текст вручну.';
    }
  });
});
