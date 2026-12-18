"""Prepare search metadata in a release copy of the static site."""

import argparse
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET


ROBOTS = re.compile(r'<meta name="robots" content="[^"]*">')
CANONICAL = re.compile(r'<link rel="canonical" href="[^"]*">')
ROUTE = re.compile(r'/(?:[a-z0-9][a-z0-9-]*/)*')


def prepare(site_root, config):
    base_url = config.get('base_url')
    if not isinstance(base_url, str):
        raise ValueError('Вкажіть погоджений HTTPS URL сайту в base_url.')
    base = urlsplit(base_url)
    if (base.scheme != 'https' or not base.hostname or base.username or base.password
            or base.query or base.fragment or not ROUTE.fullmatch(base.path.rstrip('/') + '/')):
        raise ValueError('base_url має бути HTTPS URL сайту без параметрів, фрагмента та облікових даних.')
    base_url = base_url.rstrip('/')

    approved_routes = config.get('approved_routes')
    if not isinstance(approved_routes, list) or not approved_routes:
        raise ValueError('Додайте щонайменше одну погоджену адресу до approved_routes.')
    if any(not isinstance(route, str) or not ROUTE.fullmatch(route) for route in approved_routes):
        raise ValueError('Кожна погоджена адреса має бути шляхом із завершальним /.')
    approved = set(approved_routes)
    if len(approved) != len(approved_routes):
        raise ValueError('В approved_routes є повтори адрес.')

    pages = {
        '/' + path.relative_to(site_root).as_posix().removesuffix('index.html'): path
        for path in site_root.rglob('index.html')
        if not any(part.startswith('.') for part in path.relative_to(site_root).parts)
    }
    if '/' not in pages:
        raise ValueError('У вказаній копії сайту немає головної сторінки index.html.')
    missing = approved - pages.keys()
    if missing:
        raise ValueError('Не знайдені сторінки: ' + ', '.join(sorted(missing)))

    updates = {}
    for route, path in pages.items():
        html = path.read_text(encoding='utf-8')
        if len(ROBOTS.findall(html)) != 1 or '</head>' not in html:
            raise ValueError(f'Некоректні метадані robots або відсутній head: {path}')
        if 'assets/preview-candidates/' in html:
            raise ValueError(f'Збірка містить зображення для локального перегляду: {path}')
        html = CANONICAL.sub('', html).replace('https://ministry-transformation.github.io/tir-service/', base_url + '/')
        if route in approved:
            url = escape(base_url + route, quote=True)
            metadata = f'<meta name="robots" content="index, follow"><link rel="canonical" href="{url}">'
        else:
            metadata = '<meta name="robots" content="noindex, nofollow">'
        updates[path] = ROBOTS.sub(lambda _: metadata, html, count=1)

    for path, html in updates.items():
        path.write_text(html, encoding='utf-8')
    sitemap = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for route in sorted(approved):
        ET.SubElement(ET.SubElement(sitemap, 'url'), 'loc').text = base_url + route
    ET.indent(sitemap)
    ET.ElementTree(sitemap).write(site_root / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    (site_root / 'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: ' + base_url + '/sitemap.xml\n', encoding='utf-8')
    print(f'Підготовлено {len(approved)} адрес для індексації. Решта сторінок має noindex.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site-root', type=Path, required=True, help='Окрема копія сайту для публікації.')
    parser.add_argument('--config', type=Path, required=True, help='JSON із base_url і approved_routes.')
    args = parser.parse_args()
    try:
        prepare(args.site_root.resolve(), json.loads(args.config.read_text(encoding='utf-8')))
    except (OSError, ValueError) as error:
        parser.exit(1, f'{error}\n')
