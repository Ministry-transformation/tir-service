"""Shared category images for the service and parts directories."""

from html import escape


PARTS = (
    ('kiltsia', 'Гумові ущільнювальні кільця', 'Підбір за двигуном і вузлом.', 'rings', 'Гумові кільця різного діаметра'),
    ('prokladky', 'Прокладки', 'Підбір за моделлю або артикулом.', 'gaskets', 'Прокладка двигуна з отворами для кріплення'),
    ('remkomplekty', 'Ремкомплекти', 'Склад комплекту уточнюємо за запитом.', 'kits',
     'Ілюстрація ремкомплекту з прокладкою, кільцями та сальниками'),
)

HERO_MEDIA = {
    'services': ('catalog/services-hero', 'Вантажівка з піднятою кабіною в ремонтному боксі'),
    'engines': ('catalog/engines-hero', 'Дизельний двигун вантажівки на сервісному стенді'),
    'about': ('catalog/workshop-about', 'Ремонтний бокс із підйомним обладнанням і двигуном на стенді'),
    'workflow': ('catalog/engine-repair-process', 'Руки майстра в рукавицях вимірюють деталь штангенциркулем'),
    'delivery': ('catalog/parts-delivery', 'Коробка й дерев’яний ящик на піддоні в зоні відвантаження'),
    'contacts': ('catalog/service-desk', 'Телефон і записник на стійці приймання майстерні'),
    'faq': ('catalog/workshop-notes', 'Відкритий записник, ліхтар і металева деталь на верстаку'),
    'parts': ('parts-illustration', 'Гумові кільця та прокладки для двигуна на робочому столі'),
}


def catalog_image(prefix, asset, alt, css_class='directory-image', *, lazy=True, decorative=False):
    loading = ' loading="lazy"' if lazy else ''
    hidden = ' aria-hidden="true"' if decorative else ''
    return (
        f'<img class="{css_class}" src="{prefix}assets/catalog/{asset}.webp" '
        f'width="480" height="480" alt="{escape(alt, quote=True)}"{hidden}{loading} decoding="async">'
    )


def hero_backdrop(prefix, key):
    asset, alt = HERO_MEDIA[key]
    mobile_width, width, height = (720, 1752, 897) if key == 'parts' else (960, 1774, 887)
    src = f'{prefix}assets/{asset}'
    return (
        '<picture class="catalog-hero-media">'
        f'<source media="(max-width: 720px)" srcset="{src}-{mobile_width}.webp">'
        f'<img src="{src}.webp" alt="{escape(alt, quote=True)}" width="{width}" height="{height}" decoding="async">'
        '</picture>'
    )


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
