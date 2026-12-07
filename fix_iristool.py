"""
اسکریپت اصلاح خودکار SEO برای سایت iristool.com
استراتژی: بدون .html (چون GitHub Pages ریدایرکت می‌کند)
"""

import os
import re
from pathlib import Path

# ============================================================
# تنظیمات
# ============================================================
SITE_DIR = '.'
DOMAIN = 'https://IrisTool.com'
DRY_RUN = False  # قبلاً True بود

# ============================================================
# توابع کمکی
# ============================================================

def remove_html_from_url(url: str) -> str:
    """حذف .html از انتهای URL"""
    if url.endswith('/index.html'):
        return url.replace('/index.html', '/')
    if url.endswith('.html'):
        return url[:-5]
    return url


def fix_canonical(html: str, filename: str) -> str:
    slug = filename.replace('.html', '')
    new_url = f'{DOMAIN}/{slug}' if slug != 'index' else f'{DOMAIN}/'
    
    pattern = r'<link\s+rel=["\']canonical["\']\s+href=["\']([^"\']+)["\']'
    match = re.search(pattern, html, re.IGNORECASE)
    
    if match:
        old_url = match.group(1)
        new_canonical = f'<link rel="canonical" href="{new_url}">'
        html = html.replace(match.group(0), new_canonical)
        print(f'  ✅ canonical: {old_url} → {new_url}')
    
    return html


def fix_hreflang(html: str, filename: str) -> str:
    slug = filename.replace('.html', '')
    page_url = f'{DOMAIN}/{slug}' if slug != 'index' else f'{DOMAIN}/'
    
    # hreflang="en"
    html = re.sub(
        r'(<link\s+rel=["\']alternate["\']\s+hreflang=["\']en["\']\s+href=["\'])[^"\']+(["\'])',
        rf'\g<1>{page_url}\g<2>',
        html,
        flags=re.IGNORECASE
    )
    
    # hreflang="x-default"
    html = re.sub(
        r'(<link\s+rel=["\']alternate["\']\s+hreflang=["\']x-default["\']\s+href=["\'])[^"\']+(["\'])',
        rf'\g<1>{page_url}\g<2>',
        html,
        flags=re.IGNORECASE
    )
    
    print(f'  ✅ hreflang en و x-default → {page_url}')
    return html


def fix_og_twitter(html: str) -> str:
    """اصلاح og:url و twitter:url"""
    
    # og:url — فقط ۲ گروه، lambda درست
    def fix_og_url(m):
        prefix = m.group(1)
        quote = m.group(2)
        url = m.group(3)
        fixed = remove_html_from_url(url)
        return f'{prefix}{fixed}{quote}'
    
    html = re.sub(
        r'(<meta\s+property=["\']og:url["\']\s+content=["\'])([^"\']+)(["\'])',
        fix_og_url,
        html,
        flags=re.IGNORECASE
    )
    
    # twitter:url
    def fix_twitter_url(m):
        prefix = m.group(1)
        quote = m.group(2)
        url = m.group(3)
        fixed = remove_html_from_url(url)
        return f'{prefix}{fixed}{quote}'
    
    html = re.sub(
        r'(<meta\s+name=["\']twitter:url["\']\s+content=["\'])([^"\']+)(["\'])',
        fix_twitter_url,
        html,
        flags=re.IGNORECASE
    )
    
    print(f'  ✅ og:url و twitter:url اصلاح شد')
    return html


def fix_schema_jsonld(html: str) -> str:
    """اصلاح تمام URLها در Schema JSON-LD"""
    
    def replace_in_json(match):
        json_str = match.group(0)
        
        def fix_url_in_json(url_match):
            url = url_match.group(0).strip('"')
            if url.startswith(DOMAIN) and '.html' in url:
                fixed = remove_html_from_url(url)
                return f'"{fixed}"'
            return url_match.group(0)
        
        json_str = re.sub(
            rf'"{re.escape(DOMAIN)}[^"]*\.html[^"]*"',
            fix_url_in_json,
            json_str
        )
        return json_str
    
    html = re.sub(
        r'<script\s+type=["\']application/ld\+json["\'][^>]*>.*?</script>',
        replace_in_json,
        html,
        flags=re.DOTALL | re.IGNORECASE
    )
    
    print(f'  ✅ Schema JSON-LD اصلاح شد')
    return html


def process_file(filepath: Path):
    print(f'\n📄 {filepath.name}')
    
    with open(filepath, 'r', encoding='utf-8') as f:
        original_html = f.read()
    
    html = original_html
    filename = filepath.name
    
    html = fix_canonical(html, filename)
    html = fix_hreflang(html, filename)
    html = fix_og_twitter(html)
    html = fix_schema_jsonld(html)
    
    if html != original_html:
        if DRY_RUN:
            print(f'  ⚠️ DRY RUN - تغییرات اعمال نشد (DRY_RUN=True)')
        else:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html)
            print(f'  💾 فایل ذخیره شد')
    else:
        print(f'  ⏭️ تغییری لازم نبود')


# ============================================================
# اجرای اصلی
# ============================================================

def main():
    print('=' * 60)
    print('🔧 اسکریپت اصلاح SEO سایت iristool.com')
    print('=' * 60)
    print(f'📁 پوشه: {Path(SITE_DIR).absolute()}')
    print(f'🌐 دامنه: {DOMAIN}')
    print(f'🔍 DRY RUN: {DRY_RUN}')
    print('=' * 60)
    
    html_files = sorted(Path(SITE_DIR).glob('*.html'))
    html_files = [f for f in html_files if f.name != 'index.html']
    
    print(f'\n📊 تعداد فایل‌های HTML: {len(html_files)}')
    
    index_file = Path(SITE_DIR) / 'index.html'
    if index_file.exists():
        print(f'\n🏠 پردازش index.html (homepage)...')
        process_file(index_file)
    
    for filepath in html_files:
        process_file(filepath)
    
    print('\n' + '=' * 60)
    print('✅ پردازش تمام شد!')
    print('=' * 60)
    
    if DRY_RUN:
        print('\n⚠️ این فقط پیش‌نمایش بود.')
        print('برای اعمال واقعی، DRY_RUN = False بگذار و دوباره اجرا کن.')


if __name__ == '__main__':
    main()
    