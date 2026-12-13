'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const number = n => n.toLocaleString('ru-RU');
  const collator = new Intl.Collator('ru', { numeric: true, sensitivity: 'base' });
  const clean = value => String(value ?? '').trim();
  const normalized = value => clean(value).toLocaleLowerCase('ru').replaceAll('ё', 'е');
  const escape = value => String(value ?? '').replace(/[&<>"']/g, ch => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  })[ch]);
  const paths = {
    grid: 'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
    star: 'm12 2 3.1 6.4 7 1-5.1 5 1.2 7-6.2-3.3L5.8 21.4l1.2-7-5.1-5 7-1z',
    layers: 'm2 7 10-5 10 5-10 5z M2 12l10 5 10-5 M2 17l10 5 10-5',
    download: 'M12 3v12m-5-5 5 5 5-5 M4 15v5h16v-5',
    upload: 'M12 15V3m-5 5 5-5 5 5 M4 15v5h16v-5',
    filter: 'M3 6h4m4 0h10M3 17h10m4 0h4 M9 3a3 3 0 1 1 0 6 3 3 0 1 1 0-6 M15 14a3 3 0 1 1 0 6 3 3 0 1 1 0-6',
    search: 'M10.5 3a7.5 7.5 0 1 1 0 15 7.5 7.5 0 1 1 0-15 M16 16l5 5',
    table: 'M3 4h18v16H3z M3 9h18M3 14h18M10 9v11',
    sort: 'M6 4v16l-3-3m3 3 3-3 M12 6h9M12 11h6M12 16h3',
    left: 'm14 5-7 7 7 7', right: 'm10 5 7 7-7 7', x: 'm6 6 12 12M18 6 6 18',
    plus: 'M4 12h16M12 4v16', minus: 'M4 12h16',
    external: 'M14 3h7v7M21 3 10 14 M10 5H4v15h15v-6',
    zoom: 'M10 3a7 7 0 1 1 0 14 7 7 0 1 1 0-14M15 15l6 6M7 10h6M10 7v6',
    check: 'm4 12 5 5L20 6',
    comment: 'M3 4h18v13H9l-6 4z M8 9h8 M8 13h5',
    maybe: 'M12 2a10 10 0 1 1 0 20 10 10 0 1 1 0-20 M9 9a3 3 0 1 1 4.5 2.6Q12 12.5 12 14 M12 17v.2',
    study: 'M3 4h6q3 0 3 3 0-3 3-3h6v15h-6q-3 0-3 2 0-2-3-2H3z M12 7v14',
    chart: 'M4 20v-6M11 20V9M18 20V4'
  };
  const icon = key => `<svg viewBox="0 0 24 24" class="icon-${key}" aria-hidden="true"><path d="${paths[key]}"/></svg>`;
  document.querySelectorAll('[data-icon]').forEach(node => node.outerHTML = icon(node.dataset.icon));

  const statuses = {
    use: ['Использовать на нашем сайте', 'check'],
    maybe: ['Возможно использовать', 'maybe'],
    reject: ['Не подходит', 'x'],
    study: ['Изучить подробнее', 'study']
  };
  const places = [
    ['Первый экран', /перв.*экран|заголов|hero/], ['Работа с болями', /бол[ьиея]|проблем|симптом/],
    ['Финансовые потери', /потер|эконом|финанс|калькул|окупаем/], ['Демонстрация решений', /демо|показ|до и после|пример работ/],
    ['Каталог', /каталог|карточк|отрасл|поиск|подбор/], ['Преимущества', /преимуществ|выгод|отличи/],
    ['Доверие', /довер|кейс|отзыв|основател|команд|компани/], ['Стоимость', /цен[аыуе]|стоимост|тариф|оплат/],
    ['Гарантии', /гарант|риск|безопас|договор/], ['Возражения', /возраж|вопрос|faq|сомнен/],
    ['Формы заявок', /форм[аыуе]|заяв|контакт|призыв|cta|обращен/], ['Другие блоки', /.*/]
  ];
  const rows = Array.isArray(window.FINDINGS) ? window.FINDINGS : [];
  const byId = new Map();
  const index = new Map();
  const sections = new Map();
  const frequencies = new Map();
  for (const row of rows) {
    row.id = String(row.id);
    byId.set(row.id, row);
    index.set(row.id, normalized(Object.values(row).filter(v => typeof v === 'string').join(' ')));
    sections.set(row.id, places.findIndex(([, re]) => re.test(normalized(row.place || row.category))));
    frequencies.set(row.mechanic, (frequencies.get(row.mechanic) || 0) + 1);
  }
  const storeKey = 'structura.marketing.selection.v1';
  const marks = new Map();
  const isMarked = m => Boolean(m && (m.status || m.favorite || m.comment));
  const selected = m => isMarked(m) && m.status !== 'reject' && Boolean(m.status || m.favorite);
  const known = id => marks.get(id) || { status: '', favorite: false, comment: '', updated: 0 };
  function validateMark(raw) {
    const status = clean(raw.status);
    if (status && !Object.hasOwn(statuses, status)) throw Error('Неизвестный статус в файле.');
    return { status, favorite: raw.favorite === true, comment: String(raw.comment ?? ''), updated: Number(raw.updated) || 0 };
  }
  try {
    const saved = JSON.parse(localStorage.getItem(storeKey) || '{}');
    for (const [id, mark] of Object.entries(saved)) marks.set(id, validateMark(mark));
    localStorage.setItem(storeKey, JSON.stringify(saved));
  } catch { $('storageAlert').hidden = false; }

  function persist() {
    try {
      localStorage.setItem(storeKey, JSON.stringify(Object.fromEntries(marks)));
      $('storageAlert').hidden = true;
    } catch { $('storageAlert').hidden = false; }
    updateCounts();
  }
  function change(id, data) {
    const mark = { ...known(id), ...data, updated: Date.now() };
    if (isMarked(mark)) marks.set(id, mark);
    else marks.delete(id);
    persist();
  }
  function updateCounts() {
    let favs = 0, chosen = 0;
    for (const [id, mark] of marks) {
      if (!byId.has(id)) continue;
      if (mark.favorite) favs++;
      if (selected(mark)) chosen++;
    }
    $('favCount').textContent = favs || '';
    $('siteCount').textContent = chosen || '';
  }
  const pageTitles = { library: 'Визуальная библиотека', favorites: 'Избранное', site: 'Мой будущий сайт' };
  const route = () => Object.hasOwn(pageTitles, location.hash.slice(1)) ? location.hash.slice(1) : 'library';
  let page = route(), view = 'grid', data = [], current, limit = 36;
  const selectors = [
    ['agency', 'Агентство', 'Все агентства'], ['category', 'Категория', 'Все категории'],
    ['painType', 'Тип боли', 'Все типы боли'], ['industry', 'Отрасль', 'Все отрасли'],
    ['mechanic', 'Механика', 'Все механики'], ['score', 'Применимость', 'Все оценки'],
    ['difficulty', 'Сложность', 'Любая сложность'], ['status', 'Мой статус', 'Все статусы']
  ];
  const toggles = ['now', 'noCases', 'rare', 'shots', 'commented'];
  const levels = ['Низкая', 'Средняя', 'Высокая'];
  function options(key) {
    if (key === 'score') return [9,8,7,6,5,4,3,2,1].map(n => [String(n), 'От ' + n + ' из 10']);
    if (key === 'status') return [...Object.entries(statuses).map(([v,[s]]) => [v,s]), ['empty', 'Без статуса']];
    if (key === 'difficulty') return levels.map(v => [v, v]);
    return [...new Set(rows.map(r => clean(r[key])).filter(Boolean))].sort(collator.compare).map(v => [v,v]);
  }
  $('selects').innerHTML = selectors.map(([key,label,all]) =>
    `<label>${label}<select id="${key}"><option value="">${all}</option>${options(key).map(([v,s]) =>
      `<option value="${escape(v)}">${escape(s)}</option>`).join('')}</select></label>`
  ).join('');
  function reset() {
    for (const [key] of selectors) $(key).value = '';
    for (const key of toggles) $(key).checked = false;
    $('search').value = '';
  }
  function resetAll() { reset(); render(); }
  function matches(row, filters, words) {
    const m = known(row.id);
    if (page === 'favorites' && !m.favorite) return false;
    if (page === 'site' && !selected(m)) return false;
    for (const [key, value] of filters) {
      if (key === 'score') { if (!(Number(row.score) >= Number(value))) return false; }
      else if (key === 'status') { if ((m.status || 'empty') !== value) return false; }
      else if (key === 'commented') { if (!m.comment) return false; }
      else if (key === 'shots') { if (!row.shot) return false; }
      else if (value === true) { if (!row[key]) return false; }
      else if (clean(row[key]) !== value) return false;
    }
    return words.every(w => index.get(row.id).includes(w) || normalized(m.comment).includes(w));
  }
  const ranked = (a,b) => (Number(b.score) || 0) - (Number(a.score) || 0);
  const sorting = {
    featured: (a,b) => Number(Boolean(b.shot)) - Number(Boolean(a.shot)) || ranked(a,b),
    score: ranked,
    difficulty: (a,b) => levels.indexOf(a.difficulty) - levels.indexOf(b.difficulty) || ranked(a,b),
    agency: (a,b) => collator.compare(a.agency,b.agency) || ranked(a,b),
    rare: (a,b) => Number(Boolean(b.rare)) - Number(Boolean(a.rare)) || frequencies.get(a.mechanic) - frequencies.get(b.mechanic) || ranked(a,b),
    changed: (a,b) => known(b.id).updated - known(a.id).updated,
    id: (a,b) => collator.compare(a.id,b.id)
  };
  function render(keepLimit = false) {
    if (!keepLimit) limit = 36;
    const filters = [], chips = [];
    for (const [key] of selectors) {
      const field = $(key);
      field.classList.toggle('on', Boolean(field.value));
      if (!field.value) continue;
      filters.push([key, field.value]);
      chips.push([key, field.selectedOptions[0].textContent]);
    }
    for (const key of toggles) {
      if (!$(key).checked) continue;
      filters.push([key,true]);
      chips.push([key, $(key).parentElement.textContent]);
    }
    const words = normalized($('search').value).split(/\s+/).filter(Boolean);
    const order = sorting[$('sort').value];
    data = rows.filter(r => matches(r, filters, words)).sort(order);
    if ($('sort').value === 'featured') {
      // Prioritise different screenshots while keeping every finding in the collection.
      const repeats = new Map(), orderByShot = new Map();
      for (const row of data) {
        const n = repeats.get(row.shot) || 0;
        orderByShot.set(row.id, row.shot ? n : Infinity);
        repeats.set(row.shot, n + 1);
      }
      data.sort((a,b) => orderByShot.get(a.id) - orderByShot.get(b.id));
    }
    if (page === 'site') data.sort((a,b) => sections.get(a.id) - sections.get(b.id));
    $('summary').textContent = 'Находок ' + number(data.length) + '  ·  Агентств ' + number(new Set(data.map(r => r.aid || r.agency)).size);
    $('pageTitle').textContent = pageTitles[page];
    document.title = pageTitles[page] + ' · STRUCTURA';
    $('filterCount').textContent = filters.length || '';
    $('reset').disabled = !(filters.length || words.length);
    $('apply').textContent = 'Показать находки (' + number(data.length) + ')';
    $('activeFilters').innerHTML = chips.map(([key, text]) => `<button class="chip" data-clear="${key}">${escape(text)} ${icon('x')}</button>`).join('');
    document.querySelectorAll('[data-view]').forEach(b => b.setAttribute('aria-pressed', b.dataset.view === view));
    document.querySelectorAll('[data-page]').forEach(link => {
      if (link.dataset.page === page) link.setAttribute('aria-current', 'page');
      else link.removeAttribute('aria-current');
    });
    let empty = ['Ничего не найдено', 'Измените запрос или уберите часть фильтров.', 'Сбросить фильтры', resetAll];
    if (!rows.length) empty = ['Нет данных для просмотра', 'Проверьте, что рядом с index.html находится папка data с файлом findings.js.', 'Обновить', () => location.reload()];
    else if (!filters.length && !words.length && page !== 'library') {
      empty = [page === 'site' ? 'Пока нет выбранных находок' : 'В избранном пока пусто',
        page === 'site' ? 'Выберите статус в карточке или добавьте находку в избранное. Здесь она попадёт в раздел будущего сайта. Статус «Не подходит» исключает находку из подборки.' : 'Нажмите звезду на карточке, чтобы сохранить её здесь.',
        'Открыть библиотеку', () => { location.hash = 'library'; }];
    }
    $('empty').hidden = data.length > 0;
    $('empty').querySelector('h2').textContent = empty[0];
    $('empty').querySelector('p').textContent = empty[1];
    $('emptyAction').textContent = empty[2];
    $('emptyAction').onclick = empty[3];
    $('groupLinks').hidden = page !== 'site' || !data.length;
    if (page === 'site') {
      const counts = places.map(() => 0);
      data.forEach(row => counts[sections.get(row.id)]++);
      $('groupLinks').innerHTML = counts.map((n,i) => n ? `<button class="chip" data-group="${i}">${places[i][0]} · ${n}</button>` : '').join('');
    }
    renderCards();
  }

  function missing(row) {
    return `<div class="noPhoto">${row.quote ? '<q>' + escape(row.quote) + '</q>' : ''}Текстовое наблюдение</div>`;
  }
  function imagePath(row) {
    const src = clean(row.shot).replaceAll('\\', '/');
    return src && !/^(?:[a-z][a-z0-9+.-]*:|\/)/i.test(src) ? escape(src) : '';
  }
  function thumb(row) {
    const src = imagePath(row);
    return `<div class="thumb">${src ? `<img loading="lazy" decoding="async" data-row="${escape(row.id)}" src="${src}" alt="${escape(row.agency)}">` : missing(row)}</div>`;
  }
  function score(row) {
    return `<span class="score" title="Применимость для STRUCTURA">${icon('chart')}${escape(row.score)} / 10</span>`;
  }
  function favorite(row, grid) {
    return `<button class="icon${grid ? ' fav' : ''}" aria-label="Избранное" aria-pressed="${known(row.id).favorite}" data-fav="${escape(row.id)}" title="Избранное">${icon('star')}</button>`;
  }
  function markLabel(row) {
    const mark = known(row.id);
    const status = statuses[mark.status];
    if (!status && !mark.comment) return '';
    return `<span class="flag">${status ? icon(status[1]) + status[0] : ''}${mark.comment ? icon('comment') + (status ? '' : 'С комментарием') : ''}</span>`;
  }
  function card(row, i) {
    const button = `<button class="open" data-open="${i}">${escape(row.title || row.mechanic)}</button>`;
    if (view === 'table') return `<tr>
      <td>${favorite(row,false)}</td><td><button data-open="${i}" aria-label="Открыть скриншот">${thumb(row)}</button></td>
      <td>${button}<small>${escape(row.agency)} · ${escape(row.id)}</small></td>
      <td>${escape(row.category)}</td><td>${score(row)}</td><td>${escape(row.difficulty)}</td>
      <td>${markLabel(row)}<small>${escape(known(row.id).comment)}</small></td></tr>`;
    return `<article class="card">${thumb(row)}${favorite(row,true)}
      <div class="body">
        <div class="meta"><span>${escape(row.category)}</span>${score(row)}</div>${button}
        <div class="agency"><span title="${escape(row.agency)}">${escape(row.agency)}</span><small>Сложность · ${escape(normalized(row.difficulty))}</small></div>
        ${markLabel(row)}
      </div></article>`;
  }
  function renderCards() {
    const shown = data.slice(0,limit);
    const groups = new Map();
    shown.forEach((row,i) => {
      const group = page === 'site' ? sections.get(row.id) : -1;
      if (!groups.has(group)) groups.set(group, []);
      groups.get(group).push(card(row,i));
    });
    $('cards').innerHTML = [...groups].map(([group, cards]) => {
      const head = group < 0 ? '' : `<h2 class="sectionHead" id="group-${group}">${places[group][0]}</h2>`;
      return head + (view === 'grid' ? `<div class="grid">${cards.join('')}</div>` :
        `<div class="tableWrap"><table><thead><tr><th>★</th><th>Блок</th><th>Находка и агентство</th><th>Категория</th><th>Применимость</th><th>Сложность</th><th>Мой отбор</th></tr></thead><tbody>${cards.join('')}</tbody></table></div>`);
    }).join('');
    $('morePanel').hidden = limit >= data.length;
    $('more').textContent = 'Показать ещё · ' + number(Math.min(36, data.length - limit));
  }
  $('cards').addEventListener('error', event => {
    const img = event.target;
    if (img.tagName === 'IMG') img.parentElement.innerHTML = missing(byId.get(img.dataset.row));
  }, true);
  $('cards').addEventListener('click', event => {
    const btn = event.target.closest('button');
    if (!btn) return;
    if (btn.dataset.fav) {
      const id = btn.dataset.fav;
      change(id, { favorite: !known(id).favorite });
      if (page === 'library' && $('sort').value !== 'changed') btn.setAttribute('aria-pressed', known(id).favorite);
      else render(true);
    } else if (btn.dataset.open !== undefined) openCard(Number(btn.dataset.open));
  });
  $('more').onclick = () => { limit += 36; renderCards(); };
  $('groupLinks').onclick = event => {
    const btn = event.target.closest('[data-group]');
    if (!btn) return;
    const group = Number(btn.dataset.group);
    const start = data.findIndex(row => sections.get(row.id) === group);
    if (limit <= start) { limit = start + 36; renderCards(); }
    $('group-' + group)?.scrollIntoView();
  };
  $('activeFilters').onclick = event => {
    const key = event.target.closest('[data-clear]')?.dataset.clear;
    if (!key) return;
    if (toggles.includes(key)) $(key).checked = false;
    else $(key).value = '';
    render();
  };
  $('filters').onchange = $('sort').onchange = () => render();
  $('reset').onclick = resetAll;
  $('search').oninput = () => render();
  document.querySelectorAll('[data-view]').forEach(b => b.onclick = () => { view = b.dataset.view; render(true); });
  function filterPanel(show) {
    $('filters').classList.toggle('show',show);
    $('openFilters').setAttribute('aria-expanded',show);
    if (show) $('filters').scrollIntoView({ block: 'start' });
  }
  $('openFilters').onclick = () => filterPanel(!$('filters').classList.contains('show'));
  $('closeFilters').onclick = $('apply').onclick = () => { filterPanel(false); $('openFilters').scrollIntoView({block:'center'}); };
  function linkedFinding() {
    if (!location.hash.startsWith('#finding=')) return;
    const id = new URLSearchParams(location.hash.slice(1)).get('finding');
    const position = data.findIndex(row => row.id === id);
    if (position === -1) notify('Находка с таким ID отсутствует в этой версии библиотеки.');
    else openCard(position);
  }
  window.addEventListener('hashchange', () => {
    page = route();
    for (const dialog of document.querySelectorAll('dialog[open]')) dialog.close();
    resetAll();
    window.scrollTo(0,0);
    linkedFinding();
  });

  function field(label, value) {
    return clean(value) ? `<p><strong>${label}</strong> · ${escape(value)}</p>` : '';
  }
  function block(title, text) {
    return text ? `<div class="analysis"><h3>${title}</h3>${text}</div>` : '';
  }
  function renderActions() {
    const m = known(data[current].id);
    const list = [...Object.entries(statuses)];
    list.splice(2, 0, ['favorite', ['Избранное','star']]);
    list.push(['comment', [m.comment ? 'Мой комментарий' : 'Добавить комментарий', 'comment']]);
    $('actions').innerHTML = list.map(([key,[label,symbol]]) => {
      const active = key === 'favorite' ? m.favorite : key === 'comment' ? !$('editor').hidden : m.status === key;
      return `<button class="chip" data-action="${key}" aria-pressed="${active}">${icon(symbol)}${label}</button>`;
    }).join('');
  }
  function openCard(i) {
    if (!data[i]) return;
    current = i;
    const row = data[i];
    $('counter').textContent = number(i + 1) + ' из ' + number(data.length);
    $('identifier').textContent = row.id;
    $('prev').disabled = i === 0;
    $('next').disabled = i === data.length - 1;
    const src = imagePath(row);
    $('preview').innerHTML = src ?
      `<button id="enlarge" aria-label="Увеличить скриншот"><img alt="${escape(row.agency)}" src="${src}"><span>${icon('zoom')}</span></button>` :
      `<div class="noPhoto">${escape(row.mediaReason || 'Скриншот отсутствует. Доступно текстовое описание.')}</div>`;
    if (src) {
      $('enlarge').onclick = () => openZoom(row);
      $('enlarge').querySelector('img').onerror = () => {
        $('preview').innerHTML = '<div class="noPhoto">Файл изображения недоступен. Проверьте расположение папки со скриншотами.</div>';
      };
    }
    const source = /^https?:\/\//i.test(row.url) ?
      `<a href="${escape(row.url)}" target="_blank" rel="noopener noreferrer" title="${escape(row.url)}">Открыть источник ${icon('external')}</a>` : '';
    $('credit').innerHTML = `<button class="text-btn" id="sameAgency">${escape(row.agency)} · все находки</button>${source}`;
    $('sameAgency').onclick = () => {
      $('detail').close();
      reset();
      page = 'library';
      history.replaceState(null, '', '#library');
      $('agency').value = clean(row.agency);
      filterPanel(false);
      render();
      window.scrollTo(0,0);
    };
    const tags = [row.difficulty && 'Сложность · ' + row.difficulty, row.rare && 'Редкая механика',
      row.noCases && 'Без кейсов', row.now && 'Для запуска', row.industry].filter(Boolean);
    $('details').innerHTML = `
      <div class="meta"><span>${escape(row.category)}</span>${score(row)}</div>
      <h2 id="detailTitle">${escape(row.title || row.mechanic)}</h2>
      <div class="tags">${tags.map(tag => '<span>' + escape(tag) + '</span>').join('')}</div>
      <p>${escape(row.description)}</p>
      ${row.quote ? '<q>' + escape(row.quote) + '</q>' : ''}
      ${block('Как устроен приём',
        field('Механика',row.mechanic) + field('Принцип',row.principle) +
        field('Действие',row.action) + field('Этап',row.stage))}
      ${block('Потребность клиента',
        field('Аудитория',row.audience) + field('Боль',row.pain) +
        field('Потребность',row.need) + field('Мотив',row.motive) + field('Возражение',row.objection))}
      ${block('Экспертная оценка',
        field('Сильная сторона',row.strong) + field('Слабая сторона',row.weak) + field('Ограничения',row.limit))}
      <div class="adaptation"><h3>Как применить в STRUCTURA</h3>
        ${field('Место',row.place)}${field('Адаптация',row.adapt)}${field('Пример',row.example)}${field('Гипотеза',row.hypothesis)}
      </div>
      ${block('Об источнике',
        field('Агентство',row.agency) + field('Расположение',row.location) + field('Дата',row.date) + field('Уверенность',row.confidence))}
    `;
    $('comment').value = known(row.id).comment;
    $('editor').hidden = !$('comment').value;
    $('savedNote').textContent = $('storageAlert').hidden ? 'Изменения сохраняются в этом браузере.' : 'Сохранение отключено. Выгрузите отметки в JSON.';
    renderActions();
    if (!$('detail').open) $('detail').showModal();
    document.querySelectorAll('.detailBody, .panel').forEach(el => el.scrollTop = 0);
  }
  $('detail').onclose = () => {
    if ($('detail').open) return;
    if (location.hash.startsWith('#finding=')) history.replaceState(null, '', '#library');
    render(true);
  };
  $('prev').onclick = () => openCard(current - 1);
  $('next').onclick = () => openCard(current + 1);
  $('actions').onclick = event => {
    const key = event.target.closest('[data-action]')?.dataset.action;
    if (!key) return;
    const id = data[current].id;
    const m = known(id);
    if (key === 'comment') $('editor').hidden = !$('editor').hidden;
    else if (key === 'favorite') change(id, { favorite: !m.favorite });
    else change(id, { status: key === m.status ? '' : key });
    renderActions();
    if (key === 'comment' && !$('editor').hidden) $('comment').focus();
    else $('actions').querySelector('[data-action="' + key + '"]').focus({ preventScroll: true });
  };
  $('comment').oninput = () => {
    change(data[current].id, { comment: $('comment').value });
    $('savedNote').textContent = $('storageAlert').hidden ? 'Сохранено в этом браузере' : 'Сохранение отключено. Выгрузите отметки в JSON.';
  };
  document.querySelectorAll('[data-close]').forEach(btn => btn.onclick = () => btn.closest('dialog').close());
  document.querySelectorAll('dialog').forEach(dialog => dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const box = dialog.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) dialog.close();
  }));
  document.addEventListener('keydown', event => {
    if (event.ctrlKey || event.altKey || event.metaKey || event.target.matches('input,textarea,select')) return;
    if ($('zoom').open || $('transferDialog').open) return;
    if ($('detail').open) {
      if (event.key === 'ArrowLeft') openCard(current - 1);
      if (event.key === 'ArrowRight') openCard(current + 1);
    } else if (event.key === '/') {
      event.preventDefault();
      $('search').focus();
    }
  });

  const viewport = $('viewport'), large = $('large');
  let scale = 1, drag;
  function scaleImage(value) {
    scale = Math.min(8, Math.max(.02, value));
    large.style.width = (large.naturalWidth * scale) + 'px';
    $('fit').textContent = Math.round(scale * 100) + '%';
  }
  function fit() {
    if (large.naturalWidth) scaleImage(Math.min(viewport.clientWidth / large.naturalWidth, viewport.clientHeight / large.naturalHeight, 1));
  }
  function openZoom(row) {
    $('zoom').showModal();
    large.onload = fit;
    large.src = row.shot.replaceAll('\\', '/');
    if (large.complete) fit();
  }
  $('fit').onclick = fit;
  $('in').onclick = () => scaleImage(scale * 1.3);
  $('out').onclick = () => scaleImage(scale / 1.3);
  $('original').onclick = () => scaleImage(1);
  viewport.onpointerdown = event => {
    if (event.pointerType !== 'mouse' || event.button) return;
    drag = [event.clientX + viewport.scrollLeft,event.clientY + viewport.scrollTop];
    viewport.setPointerCapture(event.pointerId);
  };
  viewport.onpointermove = event => {
    if (!drag) return;
    viewport.scrollTo(drag[0] - event.clientX, drag[1] - event.clientY);
  };
  viewport.onpointerup = viewport.onlostpointercapture = () => { drag = null; };

  let toastTimer;
  function notify(message) {
    $('toast').textContent = message;
    $('toast').hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { $('toast').hidden = true; }, 4800);
  }
  function transfer(title, html) {
    $('transferTitle').textContent = title;
    $('transferBody').innerHTML = html;
    $('transferDialog').showModal();
  }
  const csvColumns = [
    ['id','ID'],['agency','Агентство'],['title','Находка'],['url','Источник'],['shot','Скриншот'],
    ['category','Категория'],['pain','Боль'],['description','Наблюдение'],['principle','Принцип'],
    ['adapt','Адаптация'],['example','Пример'],['place','Раздел'],['score','Применимость'],
    ['difficulty','Сложность'],['status','Статус'],['favorite','Избранное'],['comment','Комментарий'],['updated','Изменено']
  ];
  function csvField(value) {
    let v = String(value ?? '');
    if (/^[\s]*[=+@\-']/.test(v)) v = "'" + v;
    return '"' + v.replaceAll('"','""') + '"';
  }
  function toCSV(records) {
    const csv = [csvColumns.map(([,title]) => csvField(title)).join(';')];
    for (const { finding, mark } of records) {
      const values = { ...finding, ...mark, status: statuses[mark.status]?.[0] || '', favorite: mark.favorite ? 'Да' : 'Нет' };
      csv.push(csvColumns.map(([key]) => csvField(values[key])).join(';'));
    }
    return '\ufeff' + csv.join('\r\n');
  }
  function fromCSV(text) {
    const table = [];
    let line = [], token = '', quoted = false;
    const delimiter = text.split(/[\r\n]/,1)[0].includes(';') ? ';' : ',';
    for (let i=0; i<text.length; i++) {
      const char = text[i];
      if (char === '"') {
        if (quoted && text[i+1] === '"') { token += '"'; i++; }
        else quoted = !quoted;
      } else if (!quoted && (char === delimiter || char === '\n' || char === '\r')) {
        line.push(token);
        token = '';
        if (char !== delimiter) {
          if (char === '\r' && text[i+1] === '\n') i++;
          if (line.length > 1 || line[0]) table.push(line);
          line = [];
        }
      } else token += char;
    }
    if (quoted) throw Error('Не удалось прочитать кавычки CSV.');
    if (token || line.length) table.push([...line,token]);
    const columns = table.shift() || [];
    if (!['ID','Статус','Избранное','Комментарий'].every(title => columns.includes(title))) throw Error('Нужен CSV с отметками из этой библиотеки.');
    return table.map(row => {
      if (row.length !== columns.length) throw Error('Проверьте число столбцов в CSV.');
      const get = title => (row[columns.indexOf(title)] || '').replace(/^'(?=\s*[=+@\-'])/,'');
      const status = clean(get('Статус'));
      const key = Object.keys(statuses).find(k => statuses[k][0] === status) || status;
      return { id: get('ID'), mark: { status: key, favorite: normalized(get('Избранное')) === 'да', comment: get('Комментарий'), updated: get('Изменено') } };
    });
  }
  function download(ext, items) {
    const records = items.map(finding => ({ id: finding.id, finding, mark: known(finding.id) }));
    const csv = ext === 'csv';
    const content = csv ? toCSV(records) : JSON.stringify({ format: 'structura.selection.v1', date: new Date().toISOString(), records },null,2);
    const url = URL.createObjectURL(new Blob([content], {type: csv ? 'text/csv;charset=utf-8' : 'application/json;charset=utf-8'}));
    const a = document.createElement('a');
    a.href = url;
    a.download = 'STRUCTURA_' + $('scope').value + '_' + new Date().toISOString().slice(0,10) + '.' + ext;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
    $('transferDialog').close();
    notify('Выгружено записей · ' + number(items.length));
  }
  $('save').onclick = () => {
    const scopes = {
      marks: ['Все отметки и комментарии',rows.filter(r => isMarked(known(r.id)))],
      site: ['Мой будущий сайт',rows.filter(r => selected(known(r.id)))],
      favorites: ['Избранное',rows.filter(r => known(r.id).favorite)],
      results: ['Текущая выборка',data],
      all: ['Вся библиотека',rows]
    };
    transfer('Экспорт находок', `
      <label>Что сохранить<select id="scope">${Object.entries(scopes).map(([id,[label,items]]) =>
        `<option value="${id}" ${items.length ? '' : 'disabled'}>${label} · ${number(items.length)}</option>`).join('')}</select></label>
      <p>В файле будут ваши статусы, избранное, комментарии и ссылки на изображения. Для переноса отбора выберите JSON. CSV открывается в Excel.</p>
      <div class="row"><button id="json" class="btn primary">${icon('download')}Скачать JSON</button>
      <button id="csv" class="btn">${icon('download')}Скачать CSV</button></div>`);
    for (const ext of ['json','csv']) {
      $(ext).disabled = !rows.length;
      $(ext).onclick = () => download(ext,scopes[$('scope').value][1]);
    }
  };
  $('load').onclick = () => $('file').click();
  $('file').onchange = async () => {
    const file = $('file').files[0];
    if (!file) return;
    $('file').value = '';
    try {
      const text = (await file.text()).replace(/^\ufeff/,'');
      let records;
      if (/\.csv$/i.test(file.name)) records = fromCSV(text);
      else {
        const payload = JSON.parse(text);
        if (payload.format !== 'structura.selection.v1' || !Array.isArray(payload.records)) throw Error('Нужен файл отбора из этой библиотеки.');
        records = payload.records;
      }
      const accepted = new Map();
      let missing = 0, conflicts = 0;
      for (const {id, mark} of records) {
        const key = clean(id);
        if (!byId.has(key)) { missing++; continue; }
        const checked = validateMark(mark);
        if (!isMarked(checked)) continue;
        if (marks.has(key)) conflicts++;
        accepted.set(key,checked);
      }
      if (!accepted.size) throw Error('В файле нет отметок для находок этой библиотеки.');
      transfer('Импорт отметок', `<p>Записей для переноса · ${number(accepted.size)}<br>С существующими отметками · ${number(conflicts)}<br>Неизвестных ID · ${number(missing)}</p>
        <label>Если у находки уже есть отметки<select id="conflict">
          <option value="overwrite">Использовать данные из файла</option>
          <option value="skip">Сохранить текущие отметки</option></select></label>
        <p>Остальные записи сохранятся. Пустые отметки из файла пропускаются.</p>
        <button id="restore" class="btn primary">Восстановить отметки</button>`);
      $('restore').onclick = () => {
        let count = 0;
        for (const [id, mark] of accepted) {
          if ($('conflict').value === 'skip' && marks.has(id)) continue;
          marks.set(id,mark);
          count++;
        }
        persist();
        $('transferDialog').close();
        render(true);
        notify('Восстановлено записей · ' + number(count));
      };
    } catch (error) {
      notify(error instanceof SyntaxError ? 'Проверьте формат JSON.' : error.message);
    }
  };
  window.addEventListener('storage', event => {
    if (event.key !== storeKey || !event.newValue) return;
    try {
      const next = Object.entries(JSON.parse(event.newValue)).map(([id,m]) => [id,validateMark(m)]);
      marks.clear();
      for (const [id,m] of next) marks.set(id,m);
      updateCounts();
      if (!$('detail').open) render(true);
    } catch { notify('Не удалось обновить отметки из другой вкладки.'); }
  });
  updateCounts();
  render();
  linkedFinding();
})();
