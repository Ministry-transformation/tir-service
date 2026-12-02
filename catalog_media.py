"""Shared category images for the service and parts directories."""

from html import escape


PARTS = (
    ('kiltsia', 'Гумові ущільнювальні кільця', 'Підбір за двигуном і вузлом.', 'rings', 'Гумові кільця різного діаметра'),
    ('prokladky', 'Прокладки', 'Підбір за моделлю або артикулом.', 'gaskets', 'Прокладка двигуна з отворами для кріплення'),
    ('remkomplekty', 'Ремкомплекти', 'Склад комплекту уточнюємо за запитом.', 'kits',
     'Ілюстрація ремкомплекту з прокладкою, кільцями та сальниками'),
)


def catalog_image(prefix, asset, alt='', css_class='directory-image', *, lazy=True):
    loading = ' loading="lazy"' if lazy else ''
    return (
        f'<img class="{css_class}" src="{prefix}assets/catalog/{asset}.webp" '
        f'width="480" height="480" alt="{escape(alt, quote=True)}"{loading} decoding="async">'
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
        directory_item(f'{shop_path}{slug}/', title, summary, catalog_image(prefix, asset) if asset else '')
        for slug, title, summary, asset, _ in items
    ) + '</ul>'
