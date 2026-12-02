"""Shared category images for the service and parts directories."""

from html import escape


PARTS = (
    ('kiltsia', 'Гумові ущільнювальні кільця', 'Підбір за двигуном і вузлом.', 'rings', 'Гумові кільця різного діаметра'),
    ('prokladky', 'Прокладки', 'Підбір за моделлю або артикулом.', 'gaskets', 'Прокладка двигуна з отворами для кріплення'),
    ('remkomplekty', 'Ремкомплекти', 'Склад комплекту уточнюємо за запитом.', 'kits',
     'Ілюстрація ремкомплекту з прокладкою, кільцями та сальниками'),
)

HERO_MEDIA = {
    'home': ('workshop', 'Дизельний двигун на стенді в ремонтній майстерні'),
    'services': ('catalog/services-hero', 'Вантажівка з піднятою кабіною в ремонтному боксі'),
    'engines': ('catalog/engines-hero', 'Дизельний двигун вантажівки на сервісному стенді'),
    'about': ('catalog/workshop-about', 'Ремонтний бокс із підйомним обладнанням і двигуном на стенді'),
    'workflow': ('catalog/engine-repair-process', 'Руки майстра в рукавицях вимірюють деталь штангенциркулем'),
    'delivery': ('catalog/parts-delivery', 'Коробка й дерев’яний ящик на піддоні в зоні відвантаження'),
    'contacts': ('catalog/service-desk', 'Телефон і записник на стійці приймання майстерні'),
    'faq': ('catalog/workshop-notes', 'Відкритий записник, ліхтар і металева деталь на верстаку'),
    'parts': ('parts-illustration', 'Гумові кільця та прокладки для двигуна на робочому столі'),
}


def web_image(path, alt, width, height, *, variants, sizes, css_class=None, lazy=True, decorative=False):
    source_set = ', '.join(f'{path}-{size}.webp {size}w' for size in variants)
    style = f' class="{css_class}"' if css_class else ''
    loading = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    alt_text = '' if decorative else escape(alt, quote=True)
    return (
        f'<img{style} src="{path}.webp" srcset="{source_set}, {path}.webp {width}w" '
        f'sizes="{sizes}" width="{width}" height="{height}" alt="{alt_text}"{loading}>'
    )


def catalog_image(prefix, asset, alt, css_class='directory-image', *, lazy=True, decorative=False):
    sizes = {
        'directory-image': '(max-width: 700px) 56px, (max-width: 1150px) 8vw, 92px',
        'category-photo': '(max-width: 720px) 280px, 300px',
        'service-hero-image': '(max-width: 420px) 90vw, (max-width: 720px) 380px, (max-width: 1400px) 31vw, 440px',
    }
    return web_image(f'{prefix}assets/catalog/{asset}', alt, 480, 480, variants=(112, 224),
                     sizes=sizes[css_class], css_class=css_class, lazy=lazy, decorative=decorative)


def hero_backdrop(prefix, key, css_class='catalog-hero-media'):
    asset, alt = HERO_MEDIA[key]
    width, height = (1752, 897) if key == 'parts' else (1774, 887)
    image = web_image(f'{prefix}assets/{asset}', alt, width, height, variants=(640, 1100), sizes='100vw', lazy=False)
    return f'<picture class="{css_class}">{image}</picture>'


def directory_item(url, title, summary, image=''):
    item_class = ' class="directory-link has-image"' if image else ' class="directory-link"'
    details = f'<span class="directory-summary">{escape(summary)}</span>' if summary else ''
    return (
        f'<li><a{item_class} href="{url}">{image}<span><strong>{escape(title)}</strong>'
        f'{details}</span>'
        '<span class="directory-arrow" aria-hidden="true">→</span></a></li>'
    )


def parts_directory(prefix, shop_path, *, include_kits=False):
    items = PARTS if include_kits else PARTS[:2]
    return '<ul class="catalog-directory">' + ''.join(
        directory_item(f'{shop_path}{slug}/', title, summary, catalog_image(prefix, asset, alt, decorative=True))
        for slug, title, summary, asset, alt in items
    ) + '</ul>'
