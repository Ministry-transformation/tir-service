"""Editorial sections and structured metadata for the static preview."""
import json
from customer_guides import enrich
import re
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).parent
BASE = 'https://ministry-transformation.github.io/tir-service/'
paths = dict(zip('diag repair gear susp brake fuel cool electric'.split(),
                 ['posluhy/'+slug for slug in 'diahnostyka remont-dyzelnykh-dvyhuniv remont-kpp remont-khodovoi remont-halmivnoi-systemy remont-palyvnoi-systemy remont-systemy-okholodzhennia remont-elektryky'.split()]))
paths.update(ring='mahazyn/kiltsia', gasket='mahazyn/prokladky', kit='mahazyn/remkomplekty',
             prep='blog/yak-pidhotuvaty-zvernennia', seal='blog/yak-pidibraty-ushchilnennia',
             stages='blog/etapy-remontu-dvyhuna', guide='blog/remont-dyzelnykh-dvyhuniv-posibnyk',
             delivery='dostavka', contact='kontakty')

def rows(block):
    for line in block.splitlines():
        key,*data=line.split('|')
        yield key,data

motors,services,misc,topics = [dict(rows(b)) for b in (ROOT/'reading.txt').read_text('utf-8-sig').strip().split('\n\n')]
notes = {'dvyhuny/'+k:v for k,v in motors.items()}
notes.update({paths[k]:v for k,v in services.items()})
notes.update({paths.get(k,k):v for k,v in misc.items() if not k.endswith('pryklad')})
for key,slug in zip(('ring','gasket','kit'),('kilce-pryklad','prokladka-pryklad','remkomplekt-pryklad')):
    notes[paths[key]+'/'+slug]=misc[slug]

heads = {
    '.':'Ремонт двигунів вантажівок і спецтехніки',
    'blog':'Блог про ремонт дизельних двигунів',
    'dvyhuny':'Каталог двигунів для ремонту',
    'dostavka':'Доставка двигунів і запчастин та оплата',
    'kontakty':'Контакти СТО Stavitel у Харкові',
    'pro-kompaniiu':'Про СТО Stavitel та ремонтну майстерню',
    'pytannia':'Запитання про ремонт двигунів і запчастини',
    'ushchilnennia':'Підбір кілець і прокладок за моделлю двигуна',
    'yak-my-pratsiuiemo':'Етапи ремонту двигуна на СТО Stavitel',
    'posluhy':'Послуги СТО для вантажівок і спецтехніки',
    'mahazyn/kiltsia':'Гумові ущільнювальні кільця для двигунів',
}
titles = {'.':'Ремонт двигунів вантажівок та спецтехніки у Харкові',
          'dvyhuny':'Ремонт дизельних двигунів за маркою та моделлю',
          'mahazyn':'Кільця, прокладки та ремкомплекти для дизелів',
          'blog':'Статті про ремонт дизелів та підбір запчастин',
          paths['guide']:'Ремонт дизельних двигунів — посібник для власника',
          paths['prep']:'Які дані підготувати перед ремонтом двигуна',
          paths['repair']:'Ремонт дизельних двигунів вантажної техніки'}
descriptions={
'.':'Діагностика та ремонт дизельних двигунів вантажівок і спецтехніки. Знайдіть модель, перегляньте етапи ремонту або підберіть кільця й прокладки.',
'dvyhuny':'Знайдіть двигун за маркою або індексом. ЯМЗ-238, Cummins, Detroit Diesel та інші моделі. Як звірити маркування перед ремонтом і запитом на деталь.',
'blog':'Практичні статті СТО Stavitel про діагностику, дефектацію та випробування дизелів. Приклади звернень до майстра й підбору ущільнень.',
'kontakty':'Телефони СТО Stavitel та адреса компанії у Харкові. Уточніть місце приймання техніки, обговоріть ремонт двигуна або підбір запчастин.',
'dostavka':'Як погодити передачу двигуна в ремонт, скласти опис комплектності, уточнити вартість перевезення, спосіб оплати й отримання запчастин.',
'pro-kompaniiu':'Майстерня СТО Stavitel, обладнання для ремонту дизелів і контроль робіт від звірки заводського номера до перевірки двигуна.',
'pytannia':'Відповіді майстерні про діагностику, строки та вартість ремонту дизеля, гарантію, стендові випробування й підбір запчастин.',
'ushchilnennia':'Як звірити ущільнення за артикулом, фото чи кресленням. Підготуйте розміри кільця, контур прокладки або перелік деталей ремкомплекту.',
'yak-my-pratsiuiemo':'Як на СТО Stavitel приймають двигун, проводять дефектацію, погоджують запчастини, виконують складання й оформлюють протокол випробувань.',
'mahazyn':'Каталог запчастин для дизельних двигунів. Оберіть гумові кільця, прокладки чи ремкомплекти та уточніть сумісність, ціну й наявність за запитом.',
'posluhy':'Діагностика вантажівок і спецтехніки, ремонт двигунів, КПП, ходової, гальм, електрики, паливної системи та охолодження. Оберіть послугу за симптомами.',
}
questions=[
('З чого почати, якщо не знаю, що зламалося?', 'Розкажіть, що змінилося під час запуску, руху або роботи під навантаженням. Якщо причина невідома, почніть із діагностики.', 'diag'),
('Чи приймаєте двигуни з інших областей?', 'Так, працюємо із замовниками з усієї України. До відправлення погодьте комплектність, спосіб перевезення й точне місце приймання агрегату.', 'delivery'),
('Чи можу я передати власні запчастини?', 'До відправлення узгодьте це з майстром. Покажіть номер і стан деталі та уточніть, чи підходить вона до вашої модифікації. Передані позиції варто внести до опису комплектності.', 'stages'),
('Що отримаю після стендової перевірки?', 'Результати фіксують у протоколі та на відео. Для окремих моделей випробування проводять підрядники. Програму й місце перевірки узгоджуємо для вашого двигуна.', 'guide'),
('Як замовити кільце або прокладку без артикула?', 'Назвіть вузол і модель двигуна. Якщо є зразок, додайте його фото й розміри. Майстер підкаже, чи достатньо даних, щоб звірити деталь.', 'seal'),
('Чи можна погодити гарантію до початку ремонту?', 'Обговоріть умови до затвердження замовлення. Їх фіксують у договорі з урахуванням виду робіт і характеристик виробу, зокрема напрацювання в мотогодинах.', 'contact')]
articles={'prep':[(3,'diag'),(7,'gasket'),(10,'contact')],
          'seal':[(4,'ring'),(6,'gasket'),(9,'kit')],
          'stages':[(3,'delivery'),(6,'repair'),(10,'guide')],
          'guide':[(3,'prep'),(7,'fuel'),(11,'seal'),(15,'stages'),(18,'contact')]}
def plain(value):
    return ' '.join(unescape(re.sub('<[^>]+>', ' ', value)).split())

images=dict(rows("""diag|truck-engine-diagnostics|Механік перевіряє показники двигуна вантажівки на планшеті
contact|mechanic-repair-notes|Майстер робить позначки на кресленні двигуна біля штангенциркуля
repair|diesel-cylinder-inspection|Механік з індикаторним приладом біля блока циліндрів
stages|diesel-engine-test-stand|Дизельний двигун на випробувальному стенді
gear|truck-transmission|Коробка передач вантажівки на верстаку
brake|truck-brake-disc|Гальмівний диск і супорт на маточині колеса вантажівки
susp|truck-leaf-spring|Пакет листових ресор і кріплення під рамою вантажівки
electric|truck-wiring-multimeter|Мультиметр, джгут проводів і блок запобіжників
ring|rubber-rings-caliper|Гумові ущільнювальні кільця різних діаметрів і штангенциркуль
gasket|cylinder-head-gasket|Прокладка головки блока з отворами під чотири циліндри
kit|diesel-seal-kit|Відкрита коробка з прокладками, кільцями та шайбами
seal|gasket-rings-ruler|Ущільнювальні кільця й фланцева прокладка біля металевої лінійки
fuel|diesel-injectors-pump|Паливний насос і ряд дизельних форсунок на верстаку
cool|truck-radiator-hoses|Радіатор вантажівки й патрубки системи охолодження
delivery|diesel-engine-transport|Двигун, закріплений ременями на дерев’яному піддоні
guide|diesel-engine-block|Відкритий блок циліндрів із поршнями й рука майстра з ключем
prep|diesel-diagnostic-report|Майстер звіряє креслення поршня поруч із планшетом та двигуном"""))

def graphic(prefix,key,article=False):
    label=topics[key][0]
    name,alt=images[key]
    base=f'{prefix}assets/editorial/{name}'
    widths=[300,504,756]
    if key=='prep':
        widths.extend([1200,1536])
    sources=', '.join(f'{base}-{size}.webp {size}w' for size in widths)
    sizes='(max-width:740px) 30vw, 230px' if article else '(max-width:740px) 92vw, (max-width:1600px) 34vw, 560px'
    return f'<a class="field-photo" href="{prefix}{paths[key]}/"><img loading="lazy" decoding="async" width="756" height="504" src="{base}-756.webp" srcset="{sources}" sizes="{sizes}" alt="{alt}"><span>{label} <i aria-hidden="true">↗</i></span></a>'

def insert(html,anchor,content):
    assert anchor in html,anchor
    return html.replace(anchor,'<!--reading-->'+content+'<!--/reading-->'+anchor,1)

cases=dict(rows((ROOT/'questions.txt').read_text('utf-8-sig').strip()))
short={'blog':'Блог','dvyhuny':'Двигуни','posluhy':'Послуги','mahazyn':'Магазин','kiltsia':'Кільця','prokladky':'Прокладки','remkomplekty':'Ремкомплекти','pro-kompaniiu':'Про компанію','kontakty':'Контакти','pytannia':'Запитання','yak-my-pratsiuiemo':'Етапи ремонту','ushchilnennia':'Ущільнення','dostavka':'Доставка й оплата'}
def brief(key,names):
    slug=Path(key).name
    if key.startswith('blog/'):return 'Стаття'
    if key.endswith('pryklad'):return 'Приклад підбору'
    return short.get(slug,names[key].replace('Ремонт двигуна ','').replace('Ремонт двигунів ','').replace(' вантажної та спеціальної техніки','').replace(' вантажної техніки',''))

# Each target is a section in one of the four editorial guides.
READ_MORE = {
    'diahnostyka': ('guide',7,'Що можна перевірити до розбирання'),
    'remont-dyzelnykh-dvyhuniv': ('guide',16,'Як порівняти кошториси на ремонт'),
    'remont-kpp': ('prep',3,'Як описати несправність своїми словами'),
    'remont-elektryky': ('prep',6,'Які фотографії підготувати до огляду'),
    'remont-khodovoi': ('prep',4,'Як описати навантаження й умови роботи'),
    'remont-halmivnoi-systemy': ('prep',8,'Як узгодити приймання та доставку техніки'),
    'remont-palyvnoi-systemy': ('prep',5,'Які записи про обслуговування знадобляться'),
    'remont-systemy-okholodzhennia': ('guide',2,'Як описати зміни в роботі двигуна'),
    'kiltsia': ('seal',4,'Які розміри кільця вказати'),
    'prokladky': ('seal',5,'Як підготувати дані про прокладку'),
    'remkomplekty': ('seal',8,'Коли потрібен повний ремкомплект'),
    'kilce-pryklad': ('seal',7,'Як сфотографувати й виміряти зразок'),
    'prokladka-pryklad': ('seal',3,'Як знайти артикул на кресленні'),
    'remkomplekt-pryklad': ('seal',11,'Як підготувати повторне замовлення'),
    'dostavka': ('guide',14,'Що звірити під час отримання двигуна'),
    'kontakty': ('prep',10,'Приклад короткого звернення до майстра'),
    'dvyhuny': ('prep',2,'Як визначити модель, якщо табличка пошкоджена'),
    'posluhy': ('guide',1,'Коли звертатися на діагностику двигуна'),
    'yak-my-pratsiuiemo': ('stages',12,'Як погоджувати зміни під час ремонту'),
    'pro-kompaniiu': ('guide',13,'Як перевіряють двигун після складання'),
    'mahazyn': ('seal',9,'Що перевірити до оплати запчастин'),
    'ushchilnennia': ('seal',6,'Чому важливий матеріал ущільнення'),
    'pytannia': ('stages',11,'Від чого залежать строки та вартість ремонту'),
}

def guide_links(html,k,prefix):
    def article(key,n,label):
        return f'<a class="text-link" href="{prefix}{paths[key]}/#section-{n}">{label} →</a>'
    slug=Path(k).name
    if slug in READ_MORE:
        tag=article(*READ_MORE[slug])
        if k.startswith('posluhy/'):
            return re.sub(r'<a class="text-link" href="../../blog/[^"]+">Як підготувати інформацію перед зверненням ↗</a>',tag,html)
        return html.replace('</details></div><a class="field-photo"',f'</details><p>{tag}</p></div><a class="field-photo"',1)
    if k.startswith('dvyhuny/'):
        options={
            'stages': ('stages',9,'Складання та перевірка двигуна'),
            'delivery': ('stages',3,'Як передати двигун до майстерні'),
            'kit': ('seal',8,'Як визначити склад ремкомплекту'),
            'ring': ('seal',4,'Як записати розміри кільця'),
            'gasket': ('seal',5,'Як звірити контур прокладки'),
            'prep': ('prep',2,'Як відновити нерозбірливе маркування'),
        }
        choice=options.get(notes[k][-1],('guide',7,'Що покаже діагностика до розбирання'))
        target='yak-pidibraty-ushchilnennia' if choice[0]=='seal' else 'yak-pidhotuvaty-zvernennia'
        return re.sub(f'<a class="text-link" href="../../blog/{target}/">[^<]+</a></p>',article(*choice)+'</p>',html,1)
    return html

def content(html,k,prefix):
    if k.startswith('blog/'):
        for index,key in articles[next(n for n,v in paths.items() if v==k)]:
            insert_at=f'<h2 id="section-{index}">'
            html=insert(html,insert_at,graphic(prefix,key,article=True))
        return html
    title,a,b,key=notes[k]
    label,img,sub,c,d=topics[key]
    section=f'<section class="section field-note"><div><h2>{title}</h2><p>{a}</p><p>{b}</p><details><summary>{sub}</summary><p>{c}</p><p>{d}</p><a class="text-link" href="{prefix}{paths[key]}/">{label} →</a></details></div>{graphic(prefix,key)}</section>'
    if Path(k).name in cases:
        q,a,b,ref=cases[Path(k).name]
        extra=f'<details><summary>{q}</summary><p>{a}</p><p>{b}</p><a class="text-link" href="{prefix}{paths[ref]}/">{topics[ref][0]} →</a></details>'
        section=section.replace('</details></div>', '</details>'+extra+'</div>')
    anchor='</main>'
    if k=='.':
        section+='<section class="section soft-section"><h2>Що входить у вартість ремонту?</h2><p>До розбирання узгоджуємо обсяг первинної перевірки. Після очищення й вимірювань стає зрозуміло, які деталі можна відновити, а які потрібно замінити. Тоді погоджуємо перелік робіт, запчастини, випробування та строк ремонту.</p><div class="topic-choices"><a class="text-link" href="posluhy/">Усі послуги СТО →</a><a class="text-link" href="blog/etapy-remontu-dvyhuna/#section-7">Етапи ремонту й погодження витрат →</a><a class="text-link" href="blog/">Поради для власників техніки →</a></div></section>'
        section+='<section class="section faq field-faq" id="faq"><h2>Питання та відповіді</h2>'
        for q,answer,ref in questions:
            section+=f'<details><summary>{q}</summary><p>{answer}</p><a class="text-link" href="{paths[ref]}/">{topics[ref][0]} →</a></details>'
        section+='<a class="text-link" href="pytannia/">Усі питання про ремонт →</a></section>'
        anchor='<section class="section quick-feedback"'
    if k.startswith('dvyhuny/'):
        anchor='<section class="section faq">'
    if k.startswith('posluhy/'):
        anchor='<section class="section service-section">'
    return insert(html,anchor,section)

def url(k):
    return BASE if k=='.' else BASE+k+'/'

def render(root):
    pages={}
    names={}
    for path in root.rglob('index.html'):
        k=path.parent.relative_to(root).as_posix()
        html=re.sub(r'<!--reading-->.*?<!--/reading-->','',path.read_text('utf8'),flags=re.S)
        name=heads.get(k,plain(re.search(r'<h1.*?</h1>',html,re.S)[0]))
        if k.endswith('pryklad') and 'приклад' not in name:
            name+=' — приклад підбору'
        names[k]=name
        pages[k]=path,html
    for k,(path,html) in pages.items():
        name=names[k]
        title=titles.get(k,name)
        if 'Stavitel' not in title:
            title+=' | СТО Stavitel'
        prefix='../'*len(Path(k).parts)
        desc=descriptions.get(k,unescape(re.search('<meta name="description" content="([^"]*)"',html)[1]))
        if k.startswith('mahazyn/'):
            desc=name+'. '+notes[k][0]+'. Уточніть артикул, сумісність, кількість і ціну за запитом до СТО Stavitel.'
        html=re.sub('<h1>.*?</h1>',f'<h1>{name}</h1>',html,count=1,flags=re.S)
        html=re.sub('<title>.*?</title>',f'<title>{escape(title)}</title>',html)
        html=re.sub('<meta name="description" content="[^"]*">',f'<meta name="description" content="{escape(desc)}">',html)
        if k=='.':
            html=html.replace('Ремонтуємо двигуни вантажної та спеціальної техніки. Підбираємо кільця, прокладки та ремкомплекти.', 'Від діагностики до стендових випробувань. Підбираємо кільця, прокладки та ремкомплекти за моделлю двигуна.')
        html=enrich(html,k,prefix,paths,topics,names)
        html=guide_links(content(html,k,prefix),k,prefix)
        org={'@id':BASE+'#org','@type':'Organization','name':'СТО Stavitel','url':BASE,'logo':BASE+'assets/stavitel-mark-small.png'}
        site={'@id':BASE+'#site','@type':'WebSite','url':BASE,'name':org['name'],'publisher':{'@id':org['@id']},'inLanguage':'uk-UA'}
        typ={'pro-kompaniiu':'AboutPage','kontakty':'ContactPage','blog':'CollectionPage','mahazyn':'CollectionPage','posluhy':'CollectionPage','dvyhuny':'CollectionPage','pytannia':'FAQPage'}.get(k,'WebPage')
        page={'@id':url(k)+'#page','@type':typ,'url':url(k),'name':title,'headline':name,'description':desc,'inLanguage':'uk-UA','isPartOf':{'@id':site['@id']}}
        graph=[org,site,page]
        if k!='.':
            trail=['.']+['/'.join(k.split('/')[:i+1]) for i in range(len(k.split('/')))]
            crumbs=[{'@type':'ListItem','position':i+1,'name':'Головна' if t=='.' else names[t],'item':url(t)} for i,t in enumerate(trail)]
            page['breadcrumb']={'@type':'BreadcrumbList','itemListElement':crumbs}
            nav=' / '.join(f'<a href="{prefix}{"" if t=="." else t+"/"}">{"Головна" if t=="." else brief(t,names)}</a>' for t,item in zip(trail[:-1],crumbs))
            html=re.sub(r'(<(p|nav) class="breadcrumbs"[^>]*>).*?(</\2>)',lambda m:m[1]+nav+' / '+brief(k,names)+m[3],html,1,flags=re.S)
        children=sorted(t for t in pages if t.startswith(k+'/') and t.count('/')==k.count('/')+1)
        if children:
            page['mainEntity']={'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i,'name':names[t],'url':url(t)} for i,t in enumerate(children,1)]}
        photo=re.search(r'<main.*?<img [^>]*?src="(?:\.\./)*(assets/[^"?]+)',html,re.S)
        if photo:
            page['image']=BASE+photo[1]
        if k.startswith('blog/'):
            page['mainEntity']={'@type':'BlogPosting','headline':name,'description':desc,'author':{'@id':org['@id']},'publisher':{'@id':org['@id']},'mainEntityOfPage':{'@id':page['@id']},'image':page['image'],'inLanguage':'uk-UA'}
        if k.startswith(('dvyhuny/','posluhy/')):
            page['mainEntity']={'@type':'Service','name':name,'serviceType':name,'provider':{'@id':org['@id']},'url':url(k)}
        faq=[{'@type':'Question','name':plain(q),'acceptedAnswer':{'@type':'Answer','text':plain(' '.join(re.findall('<p>(.*?)</p>',a,re.S)))}} for q,a in re.findall(r'<details>\s*<summary>([^<]+\?)</summary>\s*(<p>.*?)</details>',html,re.S)]
        if faq:
            if typ=='FAQPage':
                page['mainEntity']=faq
            else:
                page['hasPart']={'@type':'WebPageElement','name':'Питання та відповіді','mainEntity':faq}
        data=json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
        meta=f'<link rel="canonical" href="{url(k)}"><script type="application/ld+json">{data}</script>'
        for prop,value in [('title',title),('description',desc),('url',url(k)),('type','article' if k.startswith('blog/') else 'website'),('locale','uk_UA'),('image',page.get('image',org['logo']))]:
            meta+=f'<meta property="og:{prop}" content="{escape(value)}">'
        html=insert(html,'</head>',meta)
        path.write_text(html,encoding='utf8')
