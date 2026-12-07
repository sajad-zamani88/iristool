"""
اصلاح URLهای Schema که با .html#anchor تمام می‌شوند
"""

import re
from pathlib import Path

SITE_DIR = '.'
DRY_RUN = False

def fix_schema_anchors(html: str) -> tuple[str, int]:
    count = 0
    
    def replace_url(m):
        nonlocal count
        prefix = m.group(1)  # "
        url = m.group(2)     # URL کامل
        suffix = m.group(3)  # "
        
        if '.html#' in url:
            new_url = url.replace('.html#', '#')
            count += 1
            return f'{prefix}{new_url}{suffix}'
        return m.group(0)
    
    pattern = r'(")(https?://[^"]*\.html#[^"]*)(")'
    html = re.sub(pattern, replace_url, html)
    
    return html, count


def process_file(filepath: Path):
    with open(filepath, 'r', encoding='utf-8') as f:
        original = f.read()
    
    new_html, count = fix_schema_anchors(original)
    
    if count > 0:
        print(f'  ✅ {count} anchor URL اصلاح شد')
        if not DRY_RUN:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_html)
            print(f'  💾 ذخیره شد')
        else:
            print(f'  ⚠️ DRY RUN')
    else:
        print(f'  ⏭️ تغییری لازم نبود')


def main():
    print('=' * 60)
    print('🔧 اصلاح anchor URLها در Schema')
    print('=' * 60)
    print(f'🔍 DRY RUN: {DRY_RUN}')
    print('=' * 60)
    
    html_files = sorted(Path(SITE_DIR).glob('*.html'))
    print(f'\n📊 تعداد فایل‌ها: {len(html_files)}\n')
    
    total = 0
    for filepath in html_files:
        print(f'📄 {filepath.name}')
        process_file(filepath)
        with open(filepath, 'r', encoding='utf-8') as f:
            _, c = fix_schema_anchors(f.read())
        total += c
    
    print(f'\n✅ مجموع: {total} anchor URL')
    
    if DRY_RUN:
        print('\n⚠️ DRY RUN - برای اعمال واقعی: DRY_RUN = False')


if __name__ == '__main__':
    main()