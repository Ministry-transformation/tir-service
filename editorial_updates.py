"""Editorial content for the client preview."""
from html import escape
from urllib.parse import quote
import re

MODEL_GUIDANCE = {
 '1Д20': ('Звірте 1Д20 з паспортом установки, де вказані комплектація та повний індекс. Якщо двигун працює з генератором, повідомте також дані установки й характер навантаження.', '3Д20 та 5Д20 мають окремі позначення. Для підбору деталей не замінюйте індекс лише назвою сімейства.'),
 '3Д20': ('Перепишіть з паспорта всі літери й цифри після 3Д20 та назву машини або установки. Зазначте, чи двигун уже демонтовано.', 'Якщо запит стосується деталі, додайте її артикул і місце встановлення — позначення 1Д20 та 5Д20 не замінюють повний індекс 3Д20.'),
 '1Д6': ('Запишіть повний індекс 1Д6 із суфіксами. Для стаціонарної установки корисні також її паспорт, режим роботи й напрацювання.', 'На сайті наведено характеристики окремого виконання 1Д6-150С2-01. Вони не замінюють паспорт іншої модифікації.'),
 'У1Д6': ('Для У1Д6 збережіть початкову літеру та всі суфікси маркування. Повідомте модель установки й історію попереднього ремонту.', 'У1Д6 і 1Д6 у каталозі подані окремо. Сумісність ущільнень та обсяг ремонту перевіряють за конкретним агрегатом.'),
 'У1Д12': ('Для У1Д12 підготуйте повне маркування, паспорт установки та фотографії таблички і під’єднань. Зазначте, в якому стані двигун передають на ремонт.', 'Фото 1Д12 на сторінці є прикладом спорідненого позначення. Точне виконання У1Д12 потрібно звірити за паспортом.'),
 '5Д20': ('Якщо в документах написано 5Д20, передайте також усі літери та цифри після основного індексу. Це допоможе визначити конкретне виконання.', 'Для 5Д20Б-300 і 5Д20К-300 у каталозі є окремі сторінки. Деталі та склад робіт уточнюють за модифікацією.'),
 '5Д20Б-300': ('У запиті вкажіть повне позначення 5Д20Б-300, фото таблички, назву установки й обставини несправності.', 'Літеру Б у маркуванні важливо зберегти. Не переносіть сумісність деталей з виконання 5Д20К-300 без перевірки.'),
 '5Д20К-300': ('Перепишіть індекс 5Д20К-300 повністю та уточніть вузол, який потребує ремонту або ущільнення. Додайте фото таблички за можливості.', 'Літера К відрізняє це позначення від 5Д20Б-300. Склад запчастин визначають за документами конкретного двигуна.'),
 'УТД-20': ('Для УТД-20 потрібні повне маркування, назва установки й опис стану агрегату. Корисно повідомити, які вузли вже зняті або ремонтувалися.', 'Експонат у розрізі на сторінці допомагає впізнати сімейство, але комплектацію й деталі слід звіряти за паспортом.'),
 'В-6': ('Позначте повний індекс В-6 із літерами та цифрами після нього. Передайте назву установки, фото таблички й опис несправності.', 'Для близьких модифікацій однаковий короткий запис не визначає комплектацію. Підбір деталей потребує повного маркування.'),
 'В-46': ('Для В-46 сфотографуйте табличку й перепишіть суфікс модифікації. Повідомте, чи двигун перебуває у складі техніки або знятий.', 'Фото В-46-6 показує окреме виконання. Для іншого В-46 сумісність і склад робіт уточнюють за його документами.'),
 'В-55': ('До звернення щодо В-55 додайте повний індекс, назву установки й опис проблеми. Якщо деталь демонтована, зазначте її вузол та артикул.', 'На фото показано фрагмент музейного двигуна. Під час ідентифікації орієнтуйтеся на маркування вашого агрегату.'),
 'В-59': ('Вкажіть повне позначення В-59 разом із суфіксом і назвою установки. Фото таблички та історія обслуговування допоможуть підготувати оцінку.', 'Короткий індекс не розкриває комплектації. Ущільнення й запчастини підбирають за конкретним виконанням та вузлом.'),
 'В-84': ('Повідомте повне маркування В-84, відомості про напрацювання та симптоми. Якщо двигун знятий, опишіть стан комплектності.', 'Виконання двигуна визначають за документами та табличкою, а потрібні перевірки погоджують після уточнення завдання.'),
 'В-92': ('Для запиту на В-92 підготуйте повний індекс, фото таблички, дані про установку й попередні втручання в двигун.', 'Варіанти комплектації уточнюють окремо. Наявність назви В-92 не підтверджує взаємозамінності деталей між виконаннями.'),
 'ЯМЗ-238': ('Для ЯМЗ-238 запишіть повний індекс двигуна, а також модель автомобіля чи установки. Вкажіть симптоми й результати попередніх перевірок.', 'ЯМЗ-238 має різні виконання. Назва КрАЗ або Урал сама по собі не визначає встановлену модифікацію двигуна.'),
 'КамАЗ': ('КамАЗ у переліку означає марку техніки. Перевірте позначення двигуна на табличці та зазначте модель автомобіля.', 'Зображення КамАЗ-740 є прикладом двигуна. Для підбору запчастин потрібен індекс саме вашого агрегату.'),
 'Урал': ('Урал — назва техніки, тому для запиту знайдіть індекс двигуна та модель машини. Опишіть, який вузол потребує перевірки.', 'На машині можуть бути різні двигуни. Визначати потрібну деталь лише за назвою автомобіля недостатньо.'),
 'КрАЗ': ('Для КрАЗ вкажіть модель автомобіля і точне маркування двигуна з таблички або паспорта. Якщо потрібна деталь, зазначте її вузол.', 'Фото ЯМЗ-238 є довідковим прикладом. Фактичний двигун і його модифікацію потрібно звірити на конкретній машині.'),
 'Cummins ISLE-350': ('Перепишіть повне позначення ISLE-350 та серійний номер з таблички. За наявності додайте CPL, модель техніки й коди помилок.', 'На сторінці є довідка про сімейство ISLe. Комплектацію й деталі конкретного двигуна уточнюють за паспортними даними.'),
 'Cummins VTA-903T': ('Вкажіть VTA-903T разом із серійним номером та іншими даними таблички. Повідомте модель установки, симптоми й історію ремонту.', 'Фото показує виконання VTA 903 T 525. Параметри та сумісність вашого агрегату слід звірити за його документами.'),
 'Detroit Diesel': ('Detroit Diesel — виробник кількох серій. Для звернення потрібні серія, повна модель і серійний номер двигуна.', 'Назва файлу вказує на Detroit D60, але опис джерела не підтверджує модель. Визначайте серію вашого двигуна за табличкою.'),
}


def render_editorial_markdown(path):
    """Render the deliberately small Markdown subset used by local articles."""
    source = path.read_text(encoding='utf-8-sig')
    blocks = re.split(r'\n\s*\n', source.strip())
    output, headings = [], []
    for block in blocks:
        lines = block.splitlines()
        if lines[0].startswith('# '):
            continue  # The shared hero renders the one and only H1.
        text = escape(' '.join(lines))
        text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', text)
        if text.startswith('### '):
            output.append('<h3>' + text[4:] + '</h3>')
        elif text.startswith('## '):
            heading = text[3:]
            anchor = f'section-{len(headings) + 1}'
            headings.append((anchor, heading))
            output.append(f'<h2 id="{anchor}">{heading}</h2>')
        else:
            output.append('<p>' + text + '</p>')
    toc = ''.join(f'<li><a href="#{anchor}">{heading}</a></li>' for anchor, heading in headings)
    return '<nav class="article-toc" aria-label="Зміст статті"><details><summary>Зміст статті</summary><ol>' + toc + '</ol></details></nav><article class="article-prose">' + ''.join(output) + '</article>'


def apply_editorial_updates(root, page, hero, model_paths):
    articles = [
        ('yak-pidhotuvaty-zvernennia', 'Як підготувати інформацію про двигун перед зверненням',
         'Зберіть дані, які допоможуть обговорити стан двигуна та наступні кроки.',
         [('Знайдіть маркування', 'Перепишіть повне позначення з таблички або паспорта, включно з літерами та цифрами. За можливості сфотографуйте табличку й загальний вигляд агрегату.'), ('Опишіть несправність', 'Повідомте, коли з’явилася проблема, як вона проявляється під час запуску чи роботи та чи змінювалася з часом. Дані про попередній ремонт і напрацювання також допоможуть обговоренню.'), ('Підготуйте запит', 'Вкажіть назву техніки або установки, місце перебування агрегату та спосіб зв’язку. Можливість приймання, доставка і склад перевірок узгоджуються окремо.')]),
        ('yak-pidibraty-ushchilnennia', 'Як підібрати кільця та прокладки для двигуна',
         'Точний підбір починається з маркування двигуна та визначення вузла.',
         [('Вкажіть двигун і вузол', 'Повідомте повне маркування та модифікацію двигуна, назву вузла й потрібну кількість. Схожість назв двигунів сама по собі не підтверджує сумісності деталей.'), ('Зберіть дані про деталь', 'Якщо є артикул, креслення, розміри або фото старої деталі, додайте їх до опису. Для ремкомплекту важливо уточнити його склад.'), ('Уточніть сумісність', 'Наявність, ціну та відповідність деталі перевіряють за конкретним запитом. До підтвердження не варто замовляти деталь лише за зовнішньою схожістю.')]),
        ('etapy-remontu-dvyhuna', 'Як проходить ремонт дизельного двигуна',
         'Послідовність від первинного звернення до перевірки готового агрегату.',
         [('Звернення та оцінка', 'Спочатку повідомте маркування двигуна й симптоми. Порядок приймання та діагностики узгоджують відповідно до стану агрегату.'), ('Дефектація і погодження', 'Після розбирання, очищення та вимірювання деталей визначають необхідні роботи. Перелік деталей, строк і вартість погоджують за результатами оцінки.'), ('Ремонт і перевірка', 'Залежно від завдання придатні деталі відновлюють, непридатні замінюють і складають двигун. Спосіб випробувань та документи узгоджують для конкретного замовлення.')]),
        ('remont-dyzelnykh-dvyhuniv-posibnyk', 'Ремонт дизельних двигунів вантажної та спеціальної техніки: посібник', 'Як підготувати двигун до ремонту, пройти діагностику, погодити роботи та перевірити результат.', []),
    ]
    covers = {
        'yak-pidhotuvaty-zvernennia': ('assets/catalog/workshop-notes-960.webp', 'ЩО ПІДГОТУВАТИ ДО ЗВЕРНЕННЯ', '01 / ПРАКТИЧНИЙ ГІД'),
        'yak-pidibraty-ushchilnennia': ('assets/parts-illustration-720.webp', 'ЯК ПІДІБРАТИ УЩІЛЬНЕННЯ', '02 / ЗАПЧАСТИНИ'),
        'etapy-remontu-dvyhuna': ('assets/catalog/engine-repair-process-960.webp', 'ЕТАПИ РЕМОНТУ ДВИГУНА', '03 / ПРОЦЕС РОБОТИ'),
        'remont-dyzelnykh-dvyhuniv-posibnyk': ('assets/catalog/engines-hero-960.webp', 'РЕМОНТ ДИЗЕЛЬНОГО ДВИГУНА', '04 / ПОВНИЙ ПОСІБНИК'),
    }
    def cover(slug, prefix='', link=False):
        asset, headline, label = covers[slug]
        priority = 'eager" fetchpriority="high' if link and slug == 'yak-pidhotuvaty-zvernennia' else 'lazy'
        content = f'<img src="{prefix}{asset}" alt="" loading="{priority}" decoding="async"><span class="blog-cover-shade"></span><span class="blog-cover-copy"><small aria-hidden="true">{escape(label)}</small><strong>{escape(headline)}</strong><span aria-hidden="true">СТО STAVITEL ↗</span></span>'
        return f'<a class="blog-cover" href="{slug}/">{content}</a>' if link else f'<div class="blog-cover blog-cover-feature" aria-hidden="true">{content}</div>'
    links = ''.join(f'<li class="blog-card">{cover(slug, prefix="../", link=True)}<div><a class="text-link" href="{slug}/">{escape(title)} ↗</a><p>{escape(intro)}</p></div></li>' for slug, title, intro, _ in articles)
    page('blog', 'Статті про ремонт двигунів і підбір запчастин', 'Практичні матеріали про звернення щодо ремонту двигуна та підбір ущільнень.', hero('Блог', 'Корисно перед зверненням', 'Поради щодо ремонту двигунів і підбору запчастин.', request=('#articles', 'Переглянути статті')) + f'<section class="section" id="articles"><h2>Статті</h2><ul class="blog-card-grid">{links}</ul></section>')
    for slug, title, intro, sections in articles:
        body = hero(f'<a href="../">Блог</a> / Стаття', escape(title), escape(intro), '../../', request=('../../kontakty/#request-form', 'Підготувати звернення'))
        body += '<section class="section blog-feature-wrap">' + cover(slug, '../../') + '</section>'
        article_files = {'yak-pidhotuvaty-zvernennia': 'engine-request.md', 'yak-pidibraty-ushchilnennia': 'engine-seals.md', 'etapy-remontu-dvyhuna': 'engine-repair.md', 'remont-dyzelnykh-dvyhuniv-posibnyk': 'engine-repair-pillar.md'}
        article_summaries = {
            'yak-pidhotuvaty-zvernennia': ('Підготуйте повне маркування двигуна, назву техніки та фото таблички.', 'Опишіть симптоми й умови їх появи; зберіть історію попереднього ремонту.', 'Узгодьте порядок приймання та доставку до відправлення агрегату.'),
            'yak-pidibraty-ushchilnennia': ('Вкажіть точну модифікацію двигуна, вузол і потрібну кількість деталей.', 'Передайте артикул, креслення або доступні розміри та фотографії.', 'Сумісність, склад комплекту, наявність і ціну уточнюють за запитом.'),
            'etapy-remontu-dvyhuna': ('Спочатку узгоджують приймання та оцінку стану двигуна.', 'За результатами дефектації визначають роботи й деталі та погоджують кошторис.', 'Порядок випробувань, документи й гарантію уточнюють для конкретного замовлення.'),
            'remont-dyzelnykh-dvyhuniv-posibnyk': ('Опишіть несправність і підготуйте повне маркування двигуна.', 'Погодьте приймання, діагностику, роботи та порядок узгодження змін.', 'До початку ремонту уточніть умови перевірки, передачі результатів і гарантії.'),
        }
        summary = '<aside class="article-summary"><h2>Коротко про головне</h2><ul>' + ''.join(f'<li>{escape(item)}</li>' for item in article_summaries[slug]) + '</ul></aside>'
        body += '<section class="section article-layout">' + render_editorial_markdown(root / 'editorial' / article_files[slug]).replace('<article class="article-prose">', '<article class="article-prose">' + summary, 1) + '</section>'
        related = ''.join(f'<p><a class="text-link" href="../{other_slug}/">{escape(other_title)} ↗</a></p>' for other_slug, other_title, _, _ in articles if other_slug != slug)
        body += '<section class="section soft-section"><h2>Читайте також</h2>' + related + '</section>'
        seo_meta = {
            'yak-pidhotuvaty-zvernennia': ('Як підготувати двигун до звернення на СТО', 'Які дані, фото та документи підготувати для звернення щодо ремонту двигуна. Як описати симптоми й узгодити приймання агрегату.'),
            'yak-pidibraty-ushchilnennia': ('Як підібрати кільця та прокладки для двигуна', 'Як визначити модифікацію двигуна, вузол і артикул для підбору кілець, прокладок або ремкомплекту. Що перевірити до замовлення.'),
            'etapy-remontu-dvyhuna': ('Етапи ремонту дизельного двигуна', 'Як проходить ремонт дизельного двигуна: звернення, діагностика, дефектація, погодження робіт, складання та перевірка результату.'),
            'remont-dyzelnykh-dvyhuniv-posibnyk': ('Ремонт дизельних двигунів: посібник', 'Посібник з ремонту дизельних двигунів вантажівок і спецтехніки: симптоми, діагностика, дефектація, запчастини та перевірка.'),
        }
        seo_title, seo_description = seo_meta[slug]
        page('blog/' + slug, seo_title, seo_description, body)

    for model, relative in model_paths.items():
        path = root / 'dvyhuny' / relative / 'index.html'
        html = path.read_text(encoding='utf-8')
        name = escape(model)
        heading = f'Ремонт двигуна {name}' if model not in ('КрАЗ', 'КамАЗ', 'Урал', 'Detroit Diesel') else f'Ремонт двигунів {name}'
        request = quote(model)
        guidance, distinction = MODEL_GUIDANCE[model]
        html = re.sub(r'<title>.*?</title>', f'<title>{heading} | СТО Stavitel</title>', html, count=1)
        html = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{escape(guidance, quote=True)}">', html, count=1)
        html = html.replace(' / Двигуни / ', ' / <a href="../">Двигуни</a> / ', 1)
        html = re.sub(r'<h1>.*?</h1>', f'<h1>{heading}</h1>', html, count=1)
        figure = re.search(r'<figure class="(?:verified-photo|engine-art)">.*?</figure>', html, re.S)[0]
        html = html.replace(figure, '')
        figure = figure.replace('loading="lazy"', 'fetchpriority="high"')
        figure = re.sub(r'sizes="[^"]+"', 'sizes="(max-width: 760px) 90vw, 42vw"', figure)
        html = re.sub(r'<section class="section soft-section"><h2>(?:Підготуйте запит|Обговоріть ваше завдання)\..*?</section>', '', html, flags=re.S)
        html = html.replace('class="inner-hero"', 'class="inner-hero model-hero"', 1)
        parts = f'../../kontakty/?type=parts&amp;engine={request}#request-form'
        html = html.replace('</div></div></section>', f'<a class="text-link" href="{parts}">Підібрати деталь ↗</a></div></div>{figure}</section>', 1)
        html = re.sub(r'<p class="inner-intro">.*?</p>', f'<p class="inner-intro">{escape(guidance)}</p>', html, count=1)
        checks = (
            ('M4 5h16v14H4z M7 9h3m3 0h4M7 13h10M7 16h6', 'Маркування', 'Звірте індекс і серійний номер із табличкою.'),
            ('M2 12h5l3-8 4 16 3-8h5', 'Ознаки несправності', 'Коли виникає проблема — під час запуску, прогріву чи під навантаженням?'),
            ('M6 6l2-3h8l2 3h4v14H2V6z M16 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0', 'Фото вузла', 'Для підбору деталі додайте артикул або фото місця встановлення.'),
        )
        tiles = ''.join(f'<li><svg aria-hidden="true" viewBox="0 0 24 24"><path d="{icon}"/></svg><div><h3>{heading}</h3><p>{copy}</p></div></li>' for icon, heading, copy in checks)
        checklist = f'<section class="model-check"><h2>Що знадобиться майстру</h2><ul>{tiles}</ul></section>'
        html = html.replace('</figure></section>', '</figure></section>' + checklist, 1)
        extra = f"""<section class="section faq"><h2>Запитання про {name}</h2>
        <details><summary>Як уточнити виконання двигуна?</summary><p>{escape(distinction)}</p></details>
        <details><summary>Коли можна погодити вартість ремонту?</summary><p>Після огляду й потрібних вимірювань майстер визначить, які деталі можна відновити, а які слід замінити. Від цього залежатиме кошторис.</p><a class="text-link" href="../../yak-my-pratsiuiemo/">Як проходить ремонт ↗</a></details>
        <div class="page-actions"><a class="button" href="../../kontakty/?service=engine&amp;engine={request}#request-form">Описати несправність ↗</a><a class="text-link" href="{parts}">Запитати про запчастини ↗</a></div>
        <div class="page-actions"><a href="../../posluhy/remont-dyzelnykh-dvyhuniv/">Ремонт двигунів →</a><a href="../../mahazyn/">Каталог запчастин →</a><a href="../">Усі двигуни →</a></div></section>"""
        groups = [
            ('1Д20', '3Д20', '5Д20', '5Д20Б-300', '5Д20К-300'),
            ('1Д6', 'У1Д6', 'У1Д12'),
            ('В-6', 'В-46', 'В-55', 'В-59', 'В-84', 'В-92'),
            ('ЯМЗ-238', 'КамАЗ', 'Урал', 'КрАЗ'),
            ('Cummins ISLE-350', 'Cummins VTA-903T', 'Detroit Diesel'),
        ]
        related = next((group for group in groups if model in group), ())
        if related:
            items = ''.join(f'<li><a class="text-link" href="../{model_paths[other].strip(chr(47))}/">{escape(other)} ↗</a></li>' for other in related if other != model and other in model_paths)
            extra += '<section class="section soft-section"><h2>Інші позначення в каталозі</h2><p>Звіряйте повний індекс двигуна: схожі назви або марки техніки не підтверджують сумісність деталей.</p><ul class="clean-list">' + items + '</ul></section>'
        extra += '<section class="section"><h2>Корисно перед зверненням</h2><p><a class="text-link" href="../../blog/yak-pidhotuvaty-zvernennia/">Як підготувати інформацію про двигун ↗</a></p><p><a class="text-link" href="../../blog/yak-pidibraty-ushchilnennia/">Як підбирають кільця та прокладки ↗</a></p></section>'
        html = html.replace('</main>', extra + '</main>')
        path.write_text(html, encoding='utf-8')

    service_related = {
        'diahnostyka': ('remont-dyzelnykh-dvyhuniv', 'Ремонт дизельних двигунів'),
        'remont-dyzelnykh-dvyhuniv': ('diahnostyka', 'Діагностика техніки'),
        'remont-kpp': ('diahnostyka', 'Діагностика техніки'),
        'remont-khodovoi': ('remont-halmivnoi-systemy', 'Гальмівна система'),
        'remont-halmivnoi-systemy': ('remont-khodovoi', 'Ходова частина'),
        'remont-palyvnoi-systemy': ('remont-dyzelnykh-dvyhuniv', 'Ремонт дизельних двигунів'),
        'remont-systemy-okholodzhennia': ('remont-dyzelnykh-dvyhuniv', 'Ремонт дизельних двигунів'),
        'remont-elektryky': ('diahnostyka', 'Діагностика техніки'),
    }
    for slug, (other, label) in service_related.items():
        path = root / 'posluhy' / slug / 'index.html'
        html = path.read_text(encoding='utf-8')
        section = f'<section class="section soft-section"><h2>Дивіться також</h2><p><a class="text-link" href="../{other}/">{escape(label)} ↗</a></p><p><a class="text-link" href="../../blog/yak-pidhotuvaty-zvernennia/">Як підготувати інформацію перед зверненням ↗</a></p></section>'
        path.write_text(html.replace('</main>', section + '</main>'), encoding='utf-8')

    home_path = root / 'index.html'
    home = home_path.read_text(encoding='utf-8')
    brand_items = [('ЯМЗ','yamz-238','yamz.png'), ('КамАЗ','kamaz','kamaz.svg'), ('Урал','ural','ural.jpg'), ('КрАЗ','kraz',None), ('Cummins','','cummins.svg'), ('Detroit Diesel','detroit-diesel','detroit-diesel.svg')]
    catalog = root / 'dvyhuny/index.html'
    listing = catalog.read_text(encoding='utf-8')
    filters = ''.join(
        f'<button type="button" class="brand-item" data-brand="{label}" aria-pressed="false">'
        + (f'<img src="../assets/brands/{asset}" alt=""><span>{label}</span>' if asset else f'<strong>{label}</strong>')
        + '</button>' for label, _, asset in brand_items)
    toolbar = f"""<section class="section model-directory" id="catalog">
    <h2>Оберіть марку або введіть індекс</h2>
    <div class="brand-grid" role="group" aria-label="Фільтр за маркою">{filters}</div>
    <button class="clear-models" type="button" data-reset-models>Усі двигуни ({len(model_paths)})</button>"""
    listing = listing.replace('<section class="section"><div class="search-wrap">', toolbar + '<div class="search-wrap">')
    listing = listing.replace('href="#engine-search"', 'href="#catalog"').replace('Введіть маркування у пошук. Для уточнення можливості ремонту важливе повне позначення та модифікація.', 'Знайдіть двигун за маркою чи позначенням на табличці. На сторінці моделі можна обговорити ремонт або підібрати запчастину.')
    credits = {}
    rows = []
    for model, route in model_paths.items():
        detail = (root / 'dvyhuny' / route / 'index.html').read_text(encoding='utf-8')
        source = re.search(r'<figure class="(?:verified-photo|engine-art)"><img src="../../assets/([^"]+).webp"', detail)[1]
        if source.startswith('verified/'):
            caption = re.search(r'<figcaption>(.*?)</figcaption>', detail)[1]
            credits[source] = caption
        rows.append(f'<span><a href="{route}"><img src="../assets/{source}-560.webp" alt="" width="90" height="70" loading="lazy" decoding="async"><b>{escape(model)}</b><i aria-hidden="true">↗</i></a></span>')
    listing = re.sub(r'(<div class="engine-grid" id="engine-list">).*?</div>', lambda m: m[1]+''.join(rows)+'</div>', listing, flags=re.S)
    notes = '<details class="model-credits"><summary>Про зображення та джерела</summary><p>Зображення можуть показувати інше виконання. Для підбору звірте повне маркування на табличці.</p>' + ''.join(f'<p>{c}</p>' for c in credits.values()) + '<p>UralAZ — <a href="https://commons.wikimedia.org/wiki/File:UralAZ_logo.jpg">Wikimedia Commons</a>, <a href="https://creativecommons.org/licenses/by-sa/3.0/">CC BY-SA 3.0</a>.</p></details>'
    catalog.write_text(listing.replace('</section></main>', notes + '</section></main>'), encoding='utf-8')
    brand_links = ''.join(f'<a class="brand-item{" brand-item-wordmark" if not asset else ""}" href="dvyhuny/{slug + "/" if slug else ""}">' + (f'<img src="assets/brands/{asset}" alt="" loading="lazy"><span>{escape(label)}</span>' if asset else f'<strong>{escape(label)}</strong>') + '</a>' for label, slug, asset in brand_items)
    brands = '<section class="section soft-section" id="brands"><h2>Марки двигунів і техніки</h2><p>Працюємо з двигунами та технікою цих марок. Повне маркування й обсяг робіт уточнюємо для кожного звернення.</p><div class="brand-grid">' + brand_links + '</div><p class="section-note">Назви й логотипи наведені для ідентифікації марок. СТО працює незалежно від їхніх виробників. Логотип UralAZ — <a href="https://commons.wikimedia.org/wiki/File:UralAZ_logo.jpg">Wikimedia Commons</a>, <a href="https://creativecommons.org/licenses/by-sa/3.0/">CC BY-SA 3.0</a>.</p><p><a class="text-link" href="dvyhuny/">Усі моделі двигунів ↗</a></p></section>'
    if 'id="brands"' in home:
        home = re.sub(r'<section class="section soft-section" id="brands">.*?</section>', lambda _: brands, home, count=1, flags=re.S)
    else:
        home = home.replace('<section class="section workshop-overview"', brands + '<section class="section workshop-overview"', 1)
    home = home.replace('Контакти додамо після погодження.', 'Актуальні телефони та адресу компанії можна знайти на сторінці контактів.')
    home_path.write_text(home, encoding='utf-8')
    for path in root.rglob('index.html'):
        html = path.read_text(encoding='utf-8')
        prefix = '../' * len(path.parent.relative_to(root).parts)
        if f'href="{prefix}blog/"' not in html.partition('<footer')[2]:
            html = html.replace(f'<a href="{prefix}pytannia/">Питання</a>', f'<a href="{prefix}blog/">Блог</a><a href="{prefix}pytannia/">Питання</a>')
        path.write_text(html, encoding='utf-8')
