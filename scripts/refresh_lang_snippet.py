"""刷新内容页 <head> 里的语言判定脚本（所有页面统一一份）。

规则（与用户要求一致）：
1. ?lang=zh|en  最高优先级，且双向生效（英文页上写 ?lang=zh 也会回到中文）
2. localStorage['2rtk-lang']  其次，同样双向生效
3. 都没给时看浏览器语言：zh* 用中文，其余用英文；
   这种情况只做「中文页 → 英文页」单向跳转，
   这样非中文访客不会落在中文页，而英文页的直访链接也不会被抢走
"""
import glob
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SNIPPET = '''  <!-- 语言偏好：?lang= > localStorage > 浏览器语言（zh* 用中文，其余用英文） -->
  <script>
    (function () {
      try {
        var root = document.documentElement;
        var cur = root.getAttribute('data-lang') === 'en' ? 'en' : 'zh';
        var alt = root.getAttribute('data-alt-path');
        var q = new URLSearchParams(location.search).get('lang');
        var stored = null;
        try { stored = localStorage.getItem('2rtk-lang'); } catch (e) { /* 隐私模式 */ }

        var pref = (q === 'zh' || q === 'en') ? q : ((stored === 'zh' || stored === 'en') ? stored : null);
        if (q === 'zh' || q === 'en') {
          try { localStorage.setItem('2rtk-lang', q); } catch (e) {}
        }

        if (!pref) {
          // 没有任何明确偏好：非中文浏览器看中文页时改送英文版
          var browserZh = (navigator.language || 'en').toLowerCase().indexOf('zh') === 0;
          if (!browserZh && cur === 'zh' && alt) {
            location.replace(alt + location.search + location.hash);
          }
          return;
        }

        // 有明确偏好：两个方向都跟随，避免「改回 ?lang=zh 没反应」
        if (pref !== cur && alt) {
          location.replace(alt + location.search + location.hash);
        }
      } catch (e) { /* 任何异常都保持当前语言，绝不白屏 */ }
    })();
  </script>'''


def patch(path):
    text = open(path, encoding='utf-8').read()
    pattern = re.compile(
        r'  <!-- 语言偏好：.*?</script>', re.S)
    if not pattern.search(text):
        return False
    new_text = pattern.sub(lambda m: SNIPPET, text, count=1)
    if new_text == text:
        return False
    open(path, 'w', encoding='utf-8').write(new_text)
    return True


def main():
    files = sorted(glob.glob(os.path.join(ROOT, 'site', '*', 'index.html')) +
                   glob.glob(os.path.join(ROOT, 'site', '*', 'en', 'index.html')))
    changed = 0
    for f in files:
        if patch(f):
            changed += 1
            print('updated', os.path.relpath(f, ROOT))
    print(f'[ok] 共更新 {changed}/{len(files)} 个页面')


if __name__ == '__main__':
    main()
