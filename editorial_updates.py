"""Editorial content for the client preview."""
from html import escape
from urllib.parse import quote
import re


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
    ]
    links = ''.join(f'<li><a class="text-link" href="{slug}/">{escape(title)} ↗</a><p>{escape(intro)}</p></li>' for slug, title, intro, _ in articles)
    page('blog', 'Статті про ремонт двигунів і підбір запчастин', 'Практичні матеріали про звернення щодо ремонту двигуна та підбір ущільнень.', hero('Блог', 'Корисно перед зверненням', 'Поради щодо ремонту двигунів і підбору запчастин.', request=('#articles', 'Переглянути статті')) + f'<section class="section" id="articles"><h2>Статті</h2><ul class="clean-list">{links}</ul></section>')
    for slug, title, intro, sections in articles:
        body = hero(f'<a href="../">Блог</a> / Стаття', escape(title), escape(intro), '../../', request=('../../kontakty/#request-form', 'Підготувати звернення'))
        body += '<section class="section inner-content"><div>' + ''.join(f'<h2>{escape(h)}</h2><p>{escape(p)}</p>' for h, p in sections) + '</div><div><h2>Корисні розділи</h2><p><a class="text-link" href="../../dvyhuny/">Знайти двигун ↗</a></p><p><a class="text-link" href="../../posluhy/remont-dyzelnykh-dvyhuniv/">Ремонт двигунів ↗</a></p><p><a class="text-link" href="../../mahazyn/">Запчастини ↗</a></p></div></section>'
        page('blog/' + slug, title, intro, body)

    for model, relative in model_paths.items():
        path = root / 'dvyhuny' / relative / 'index.html'
        html = path.read_text(encoding='utf-8')
        name = escape(model)
        request = quote(model)
        html = re.sub(r'<title>.*?</title>', f'<title>Ремонт двигуна {name} | STO Stavitel</title>', html, count=1)
        html = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="Ремонт двигуна {name}: підготовка до звернення, етапи ремонту та запит на підбір ущільнень.">', html, count=1)
        html = html.replace(' / Двигуни / ', ' / <a href="../">Двигуни</a> / ', 1)
        extra = f'''<section class="section faq"><h2>Запитання про {name}</h2><details><summary>Які дані потрібні для звернення?</summary><p>Підготуйте повне маркування, модель техніки, опис несправності та фото таблички, якщо воно є.</p></details><details><summary>Як уточнити підбір ущільнень?</summary><p>Вкажіть модифікацію, вузол, кількість і артикул або фото деталі. Сумісність перевіряють за запитом.</p></details><p><a class="text-link" href="../../posluhy/remont-dyzelnykh-dvyhuniv/">Послуга ремонту двигунів ↗</a></p><p><a class="text-link" href="../../mahazyn/">Категорії запчастин ↗</a></p><p><a class="text-link" href="../../kontakty/?type=parts&amp;engine={request}#request-form">Запитати деталь для {name} ↗</a></p><p><a class="text-link" href="../">Усі двигуни ↗</a></p></section>'''
        html = html.replace('</main>', extra + '</main>')
        path.write_text(html, encoding='utf-8')

    home_path = root / 'index.html'
    home = home_path.read_text(encoding='utf-8')
    brands = '<section class="section soft-section" id="brands"><h2>Марки двигунів і техніки</h2><p>У переліку звернень — двигуни та техніка цих марок. Модель і можливість ремонту уточнюємо за маркуванням.</p><div class="engine-grid">' + ''.join(f'<span><a href="dvyhuny/{slug}/">{label}</a></span>' for label, slug in [('ЯМЗ','yamz-238'), ('КамАЗ','kamaz'), ('Урал','ural'), ('КрАЗ','kraz'), ('Cummins','cummins-isle-350'), ('Detroit Diesel','detroit-diesel')]) + '</div><p><a class="text-link" href="dvyhuny/">Усі моделі двигунів ↗</a></p></section>'
    if 'id="brands"' not in home:
        home = home.replace('<section class="section workshop-overview"', brands + '<section class="section workshop-overview"', 1)
    home = home.replace('Контакти додамо після погодження.', 'Актуальні телефони та адресу компанії можна знайти на сторінці контактів.')
    home_path.write_text(home, encoding='utf-8')
    for path in root.rglob('index.html'):
        html = path.read_text(encoding='utf-8')
        prefix = '../' * len(path.parent.relative_to(root).parts)
        if f'href="{prefix}blog/"' not in html:
            html = html.replace(f'<a href="{prefix}pytannia/">Питання</a>', f'<a href="{prefix}blog/">Блог</a><a href="{prefix}pytannia/">Питання</a>')
        path.write_text(html, encoding='utf-8')
