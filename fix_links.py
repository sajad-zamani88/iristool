"""
اسکریپت حذف .html از لینک‌های داخلی سایت iristool.com
- فقط hrefهای داخلی را تغییر می‌دهد
- لینک‌های خارجی (http/https) دست‌نخورده می‌مانند
- index.html به / تبدیل می‌شود (نه به index)
- قبل از تغییر، backup می‌سازد
"""

import re
import shutil
from pathlib import Path

# ============================================================
# تنظیمات
# ============================================================
SITE_DIR = '.'
DRY_RUN = False  # اول True بگذار، بعد False کن
BACKUP_DIR = '.backup_links'  # پوشه backup

# ============================================================
# تابع اصلی
# ============================================================

def fix_internal_links(html: str) -> tuple[str, int]:
    """
    حذف .html از انتهای لینک‌های داخلی
    
    Returns:
        tuple: (html جدید, تعداد تغییرات)
    """
    count = 0
    
    def replace_href(m):
        nonlocal count
        prefix = m.group(1)   # href=" یا href='
        url = m.group(2)      # محتوای URL
        suffix = m.group(3)   # " یا '
        
        if url.endswith('.html'):
            # حذف .html
            new_url = url[:-5]
            
            # تبدیل index به /
            if new_url == 'index' or new_url.endswith('/index'):
                new_url = new_url.replace('index', '').rstrip('/') or '/'
                if not new_url.startswith('/'):
                    new_url = '/' + new_url if new_url else '/'
            
            count += 1
            return f'{prefix}{new_url}{suffix}'
        
        return m.group(0)
    
    # regex: فقط hrefهای داخلی (نه http/https) که با .html تمام می‌شوند
    pattern = r'(href=["\'])(?!https?://)([^"\'\s#]+\.html)(["\'])'
    html = re.sub(pattern, replace_href, html)
    
    return html, count


def process_file(filepath: Path):
    """پردازش یک فایل HTML"""
    with open(filepath, 'r', encoding='utf-8') as f:
        original = f.read()
    
    new_html, count = fix_internal_links(original)
    
    if count > 0:
        print(f'  ✅ {count} لینک اصلاح شد')
        
        if not DRY_RUN:
            # ساخت backup
            backup_path = Path(BACKUP_DIR) / filepath.name
            backup_path.parent.mkdir(exist_ok=True)
            shutil.copy2(filepath, backup_path)
            print(f'  💾 Backup: {backup_path}')
            
            # ذخیره فایل جدید
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_html)
            print(f'  💾 فایل ذخیره شد')
        else:
            print(f'  ⚠️ DRY RUN - تغییرات اعمال نشد')
    else:
        print(f'  ⏭️ لینکی برای اصلاح نبود')


# ============================================================
# اجرای اصلی
# ============================================================

def main():
    print('=' * 60)
    print('🔧 حذف .html از لینک‌های داخلی')
    print('=' * 60)
    print(f'📁 پوشه: {Path(SITE_DIR).absolute()}')
    print(f'🔍 DRY RUN: {DRY_RUN}')
    print('=' * 60)
    
    html_files = sorted(Path(SITE_DIR).glob('*.html'))
    print(f'\n📊 تعداد فایل‌ها: {len(html_files)}\n')
    
    total_changes = 0
    
    for filepath in html_files:
        print(f'📄 {filepath.name}')
        process_file(filepath)
        
        # محاسبه تعداد تغییرات برای آمار
        with open(filepath, 'r', encoding='utf-8') as f:
            _, count = fix_internal_links(f.read())
        total_changes += count
    
    print('\n' + '=' * 60)
    print(f'✅ مجموع لینک‌های اصلاح‌شده: {total_changes}')
    print('=' * 60)
    
    if DRY_RUN:
        print('\n⚠️ این فقط پیش‌نمایش بود.')
        print('برای اعمال واقعی: DRY_RUN = False بگذار و دوباره اجرا کن.')
    else:
        print(f'\n💾 Backupها در پوشه {BACKUP_DIR}/ ذخیره شدند.')
        print('برای بازگرداندن: git checkout . یا کپی از backup')


if __name__ == '__main__':
    main()