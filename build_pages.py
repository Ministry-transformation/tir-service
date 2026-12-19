"""Generate local preview pages using the existing site's visual system."""
from html import escape
from pathlib import Path

from catalog_media import hero_backdrop
from service_pages import render_services

ROOT = Path(__file__).parent

def link(path, text):
    return f'<a class="text-link" href="{path}">{text} <span aria-hidden="true">↗</span></a>'

def page(path, title, description, body, *, stylesheets=()):
    folder = ROOT / path
    folder.mkdir(parents=True, exist_ok=True)
    prefix = '../' * len(Path(path).parts)
    nav = [('dvyhuny/', 'Двигуни'), ('posluhy/', 'Послуги'), ('mahazyn/', 'Магазин'), ('blog/', 'Блог'), ('kontakty/', 'Контакти')]
    nav_html = ''.join(
        f'<a href="{prefix}{p}"{current}>{t}</a>'
        for p, t in nav
        for current in [' aria-current="page"' if path == p.rstrip('/') else (' data-current-section' if path.startswith(p) else '')]
    )
    extra_styles = ''.join(f'<link rel="stylesheet" href="{prefix}{name}">'
                           for name in dict.fromkeys(('catalog.css', *stylesheets)))
    brand = f'<a class="brand" href="{prefix}" aria-label="СТО Stavitel, на головну"><span class="brand-mark"><img src="{prefix}assets/stavitel-mark-small.png" alt=""></span><span class="brand-copy"><strong>СТО<br>STAVITEL</strong></span></a>'
    doc = f'''<!doctype html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex, nofollow"><meta name="description" content="{escape(description, quote=True)}"><title>{escape(title)} | STO Stavitel</title><link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{prefix}styles.css"><link rel="stylesheet" href="{prefix}preview.css">{extra_styles}<script src="{prefix}app.js" defer></script></head>
<body><a class="skip" href="#main">Перейти до вмісту</a><header class="header">{brand}<nav aria-label="Основна навігація">{nav_html}</nav><a class="header-link" href="{prefix}kontakty/#request-form">Описати несправність <span aria-hidden="true">↗</span></a></header><main id="main">{body}</main><footer>{brand}<p>Ремонт двигунів вантажної та спеціальної техніки</p><a href="{prefix}pro-kompaniiu/">Про компанію</a><a href="{prefix}yak-my-pratsiuiemo/">Як ми працюємо</a><a href="{prefix}pytannia/">Питання</a><a href="{prefix}dostavka/">Доставка та оплата</a><span>УКРАЇНА</span></footer></body></html>'''
    (folder / 'index.html').write_text(doc, encoding='utf-8')

def hero(crumb, heading, intro, prefix='../', *, request=None, backdrop=None):
    cta = request or (prefix + 'kontakty/#request-form', 'Підготувати звернення')
    if crumb == 'Двигуни':
        cta = ('#engine-search', 'Знайти модель')
    elif 'ushchilnennia' in str(crumb) or 'кільця та прокладки' in heading.lower():
        cta = (prefix + 'kontakty/?type=parts#request-form', 'Підібрати запчастину')
    elif 'type=parts' in cta[0] or crumb in ('Доставка та оплата', 'Ущільнення'):
        cta = (cta[0] if 'type=parts' in cta[0] else prefix + 'kontakty/?type=parts#request-form', 'Підібрати запчастину')
    elif cta[1] == 'Підготувати звернення':
        cta = (cta[0], 'Обговорити ремонт')
    arrow = '↓' if cta[0].startswith('#') else '↗'
    action = f'<a class="button" href="{cta[0]}">{cta[1]} <span aria-hidden="true">{arrow}</span></a>'
    if crumb == 'Контакти':
        action += '<a class="text-link" href="#request-form">Описати завдання ↓</a>'
    classes = 'inner-hero catalog-hero' if backdrop else 'inner-hero'
    picture = hero_backdrop(prefix, backdrop) if backdrop else ''
    return f'<section class="{classes}"><div class="inner-wrap"><p class="breadcrumbs"><a href="{prefix}">Головна</a> / {crumb}</p><h1>{heading}</h1><p class="inner-intro">{intro}</p><div class="page-actions">{action}</div></div>{picture}</section>'

render_services(page)

models = ['1Д20','3Д20','1Д6','У1Д6','У1Д12','5Д20','5Д20Б-300','5Д20К-300','УТД-20','В-6','В-46','В-55','В-59','В-84','В-92','ЯМЗ-238','КамАЗ','Урал','КрАЗ','Cummins ISLE-350','Cummins VTA-903T','Detroit Diesel']
model_paths = {'1Д20': '1d20/', '3Д20': '3d20/', '1Д6': '1d6/', 'У1Д6': 'u1d6/', 'У1Д12': 'u1d12/', '5Д20': '5d20/', '5Д20Б-300': '5d20b-300/', '5Д20К-300': '5d20k-300/', 'УТД-20': 'utd-20/', 'В-6': 'v-6/', 'В-46': 'v-46/', 'В-55': 'v-55/', 'В-59': 'v-59/', 'В-84': 'v-84/', 'В-92': 'v-92/', 'ЯМЗ-238': 'yamz-238/', 'КамАЗ': 'kamaz/', 'Урал': 'ural/', 'КрАЗ': 'kraz/', 'Cummins ISLE-350': 'cummins-isle-350/', 'Cummins VTA-903T': 'cummins-vta-903t/', 'Detroit Diesel': 'detroit-diesel/'}
items = ''.join(f'<span><a href="{model_paths[m]}">{escape(m)} ↗</a></span>' if m in model_paths else f'<span>{escape(m)}</span>' for m in models)
page('dvyhuny', 'Двигуни', 'Перелік двигунів і позначень для запиту щодо ремонту.',
 hero('Двигуни', 'Знайдіть свій двигун.', 'Введіть маркування у пошук. Для уточнення можливості ремонту важливе повне позначення та модифікація.',
      backdrop='engines') + f'''<section class="section"><div class="search-wrap"><label for="engine-search">Пошук за моделлю двигуна</label><input id="engine-search" type="search" placeholder="Наприклад, 3Д20 або Cummins" autocomplete="off"><span aria-hidden="true">⌕</span></div><div class="engine-grid" id="engine-list">{items}</div><p id="engine-search-status" class="section-note search-status" role="status"></p><p id="no-results" hidden>Модель не знайдена. Уточніть можливість ремонту окремо.</p><p class="section-note">КамАЗ, Урал і КрАЗ вказані як назви техніки, Detroit Diesel — як виробник. Для них потрібна конкретна модель двигуна або серія.</p></section>''')

page('dvyhuny/1d20', 'Двигун 1Д20', 'Інформація для звернення щодо двигуна 1Д20 та його ущільнень.',
 hero('Двигуни / 1Д20', 'Двигун 1Д20: уточнити ремонт.', 'Для обговорення ремонту або підбору деталі важливі повне маркування та комплектація конкретного агрегату.', '../../') + '''<section class="section inner-content"><div><h2>Що підготувати</h2><p>Повідомте повний індекс двигуна, назву техніки або установки, опишіть несправність чи потрібну деталь. За можливості підготуйте фото таблички та вузла, дані про напрацювання й попередні ремонти.</p></div><div><h2>Уточнення щодо ремонту</h2><p>Конструкція та режими роботи двигунів 1Д20, 3Д20 і 5Д20 відрізняються. Можливість робіт, випробувань і підбору ущільнень для конкретного виконання потрібно узгодити окремо.</p><p>Опис загального процесу ремонту наведений на сторінці послуги. Він не означає, що кожна операція доступна для будь-якої модифікації.</p>''' + link('../../posluhy/remont-dyzelnykh-dvyhuniv/', 'Як обговорюється ремонт') + '</div></section>')

page('ushchilnennia', 'Кільця, прокладки та ремкомплекти', 'Підбір ущільнень і ремкомплектів для двигунів за запитом.',
 hero('Ущільнення', 'Коли важлива кожна деталь.', 'Прокладки, гумові кільця та ремкомплекти підбирають за точним двигуном і вузлом застосування.', backdrop='parts') + '''<section class="section inner-content"><div><h2>Підбір за запитом</h2><p>Для пошуку потрібного ущільнення підготуйте маркування двигуна, його модифікацію, назву вузла та кількість. Якщо є артикул, креслення чи фото деталі, вони допоможуть уточнити запит.</p><p>Частину прокладок підприємство виготовляє самостійно. Можливість виготовлення конкретної деталі, сумісність, наявність і ціну узгоджують окремо.</p></div><div><h2>Що можна уточнити</h2><ul class="clean-list"><li>Гумові ущільнювальні кільця</li><li>Прокладки до вузлів двигуна</li><li>Ремкомплекти за конкретним запитом</li></ul><p>Каталог конкретних товарів і сумісності перебуває в підготовці.</p></div></section><section class="section soft-section"><h2>Підготуйте запит на деталь.</h2><p class="measure">Вкажіть модель, модифікацію, вузол та кількість. Під час дзвінка домовтеся з майстром, як передати фото деталі.</p>''' + link('../kontakty/?type=parts#request-form', 'Підготувати запит') + '</section>')

page('pro-kompaniiu', 'Про компанію', 'Ремонт двигунів та підбір ущільнень для клієнтів з усієї України.',
 hero('Про компанію', 'Робота з двигуном починається з деталей.', 'Ремонт двигунів вантажної та спеціальної техніки, а також підбір ущільнень за конкретним запитом.', backdrop='about') + '''<section class="section inner-content"><div><h2>Як ми працюємо</h2><p>Роботи переважно виконують на території підприємства. Для деяких двигунів стендові випробування можуть проводити залучені профільні підрядники.</p><p>Запасні частини для ремонту отримують через постачальників. Потребу в деталях визначають за результатами оцінювання двигуна.</p></div><div><h2>Звернення з усієї України</h2><p>Працюємо із запитами приватних клієнтів, підприємств та ремонтних організацій з різних регіонів України. Можливість виїзду спеціалістів в окремих випадках обговорюється індивідуально.</p>''' + link('../kontakty/', 'Як підготувати звернення') + '</div></section>')

page('kontakty', 'Звернення та контакти', 'Підготуйте звернення щодо діагностики, ремонту вантажної техніки або підбору деталей.',
 hero('Контакти', 'Контакти СТО', 'Перед поїздкою зателефонуйте, щоб узгодити час і місце приймання техніки. Для консультації підготуйте модель двигуна або назву потрібної деталі.', request=('#quick-feedback', 'Передзвоніть мені'), backdrop='contacts') + '''<section class="section request-layout"><div><h2>Звернення до СТО</h2><p>Виберіть послугу й коротко опишіть, що сталося. Якщо потрібна запчастина, вкажіть вузол або артикул, якщо він відомий.</p></div><div><form id="request-form" aria-label="Підготувати текст звернення"><label for="request-type">Тип звернення</label><select id="request-type"><option data-service="engine">Ремонт двигуна</option><option data-service="diagnostics">Діагностика</option><option data-service="suspension">Ремонт ходової частини</option><option data-service="fuel">Ремонт паливної системи</option><option data-service="cooling">Ремонт системи охолодження</option><option data-service="transmission">Ремонт КПП</option><option data-service="brakes">Ремонт гальмівної системи</option><option data-service="electrical">Ремонт електрики</option><option data-service="parts">Підбір деталі</option></select><label for="request-engine">Модель або маркування двигуна (якщо відомо)</label><input id="request-engine" maxlength="100" placeholder="Наприклад, точне маркування двигуна"><label for="request-description">Опис завдання або потрібного вузла</label><textarea id="request-description" required maxlength="1000" rows="5" placeholder="Що сталося, коли проявляється проблема або яка деталь потрібна"></textarea><button class="button" type="submit">Підготувати текст <span aria-hidden="true">↗</span></button><p class="form-note">У версії для перегляду форму можна заповнити й скопіювати текст. Дані залишаться в браузері.</p></form><p id="request-status" class="form-status" role="status"></p><div id="request-result" hidden><label for="request-text">Текст звернення</label><textarea id="request-text" rows="6" readonly></textarea><button class="outline-button" type="button" id="copy-request">Скопіювати текст</button><p id="copy-status" role="status"></p></div></div></section><section class="section business-contacts"><div><h2>Телефони</h2><p><a href="tel:+380751120575">+38 (075) 112-05-75</a></p><p><a href="tel:+380957925739">+38 (095) 792-57-39</a></p></div><div><h2>Адреса компанії</h2><address>61001, Україна, м. Харків,<br>вул. Георгія Тарасенка, буд. 12</address><p class="section-note">Це адреса з реквізитів компанії. Перед візитом уточніть, чи відбувається за нею приймання техніки.</p><a class="text-link" href="https://maps.google.com/?q=61001+Kharkiv+Heorhiya+Tarasenka+12" target="_blank" rel="noreferrer">Переглянути на мапі <span aria-hidden="true">↗</span></a></div></section>''')

engine_drafts = [
 ('1d6', '1Д6', 'Повне позначення має значення', 'У дослідженні зустрічаються різні виконання 1Д6, зокрема 1Д6-150 та 1Д6-150С2-01. Суфікс допомагає визначити комплектацію; позначення У1Д6 потрібно розглядати окремо.', 'Дані для підбору', 'Передайте повний індекс із таблички, назву установки, опис несправності та історію попередніх робіт. Для ущільнення знадобляться вузол і, за можливості, номер або фото деталі.'),
 ('5d20', '5Д20', 'Модифікацію потрібно уточнити', '5Д20Б-300 та 5Д20К-300 наведені як різні виконання. Не варто припускати однакову комплектацію або взаємозамінність деталей без перевірки конкретного двигуна.', 'Підготовка до звернення', 'Знайдіть повне маркування й назву техніки. Для ремонту опишіть проблему, а для підбору прокладки чи кільця вкажіть вузол та наявні дані деталі.'),
 ('v-6', 'В-6', 'Уточнюйте виконання двигуна', 'Позначення В-6 використовують для конкретного двигуна; воно не тотожне загальному позначенню V6. У наданому дослідженні згадуються різні виконання, зокрема В-6В, В-6М та В-6П.', 'Як визначити потрібну деталь', 'Для звернення підготуйте фото маркування та наявної деталі, назву вузла й опис завдання. Сумісність ущільнень визначається за конкретним виконанням.'),
 ('v-46', 'В-46', 'Важливий повний індекс', 'У дослідженні зазначені різні виконання В-46, серед них В-46-1 та В-46-6. Їхні параметри та комплектація потребують перевірки за документацією конкретного агрегату.', 'Що передати для оцінювання', 'Назвіть модифікацію, техніку та опишіть ознаки несправності. Фото таблички й історія ремонту допоможуть обговорити можливість і обсяг робіт.'),
 ('yamz-238', 'ЯМЗ-238', 'Визначте модифікацію', 'ЯМЗ-238 має різні виконання. Для розмови про ремонт або підбір ущільнень потрібне повне маркування саме вашого двигуна.', 'Двигун і техніка', 'Назва КрАЗ сама по собі не визначає модель двигуна. Звірте індекс із табличкою або документами та повідомте його разом із назвою техніки.'),
]
for slug, model, heading1, text1, heading2, text2 in engine_drafts:
    page('dvyhuny/' + slug, f'Двигун {model}: звернення щодо ремонту', f'Інформація для звернення щодо ремонту двигуна {model}, його модифікації та деталей.',
      hero(f'Двигуни / {model}', f'Двигун {model}: уточнити ремонт.', f'Для запиту щодо {model} важливо вказати повне маркування та опис завдання.', '../../') +
      f'''<section class="section inner-content"><div><h2>{heading1}</h2><p>{text1}</p><p>Можливість ремонту, випробувань та наявність деталей уточнюються для конкретної модифікації.</p></div><div><h2>{heading2}</h2><p>{text2}</p>{link('../../ushchilnennia/', 'Про підбір ущільнень')}</div></section><section class="section soft-section"><h2>Обговоріть ваше завдання.</h2><p class="measure">Обсяг робіт та умови визначаються після оцінки стану двигуна. У локальній версії можна підготувати текст запиту.</p>{link('../../kontakty/', 'Підготувати звернення')}</section>''')

print('Generated 12 preview pages')
