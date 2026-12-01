"""由中文页生成对应的英文页：/slug/  ->  /slug/en/

思路
----
手写一份英文 HTML 等于把 800 行内联样式、SVG、脚本重新抄一遍，改一处就会漂移。
所以这里把「结构」和「文案」拆开：

1. --extract   扫描中文页正文里的可译块（h1/h2/h3/p/li/td/th/figcaption/…），
               给每块分配稳定编号，导出 translations/<slug>.json 供人工填写 en。
2. --build     按 JSON 里的 en 回填到从中文页复制出的副本上，并统一处理
               头部 meta、语言属性、hreflang、导航、页脚与语言按钮。
3. --check     校验生成结果里是否还有漏译的中文。

编号按「文档中出现顺序 + 内容哈希」生成，改写中文原文后编号会变，
重新 --extract 即可，已填的 en 不会丢（按 zh 原文做二次匹配）。

用法
----
    python scripts/make_en_page.py --slug what-is-rtk --extract
    python scripts/make_en_page.py --slug what-is-rtk --build
"""

import argparse
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRANS_DIR = os.path.join(ROOT, 'translations')

# 正文里需要翻译的块级元素；顺序即匹配优先级
BLOCK_TAGS = ('h1', 'h2', 'h3', 'h4', 'p', 'li', 'td', 'th', 'figcaption',
              'blockquote', 'summary', 'dt', 'dd', 'code')

CJK = re.compile(r'[\u4e00-\u9fff]')

# 不参与翻译的行内标签，遇到就跳过该块（多为纯代码、图表文字）
SKIP_HINT = re.compile(r'^\s*(?:<code>[\d\s,.()]+</code>|\d+(?:\.\d+)?(?:\s*[～~-]\s*\d+(?:\.\d+)?)?\s*(?:m|km|cm|mm)\s*)$')

PAGE_SLUGS = {'/what-is-rtk/', '/rtk-base/', '/caster/', '/about/', '/test-caster/'}

LINK_TEXT = {
    '首页': 'Home',
    '什么是 RTK': 'What is RTK',
    '基站搭建': 'Base setup',
    'Caster 搭建': 'Caster setup',
    '关于我': 'About',
    '测试服务器': 'Test server',
    '基准站地图': 'Base station map',
    'RTK 基站搭建': 'RTK base setup',
    'NTRIP Caster 搭建': 'NTRIP Caster setup',
}


def has_en(href):
    """目标页是否已经有英文版——没有就不改写链接，避免产出 404。"""
    slug = href.strip('/')
    return bool(slug) and os.path.exists(os.path.join(ROOT, 'site', slug, 'en', 'index.html'))


def localize_links(text):
    """只改「导航/页脚」这类固定文案的链接：锚文本命中词表才动，正文链接不受影响。"""
    def repl(m):
        href, attrs, inner = m.group(1), m.group(2) or '', m.group(3)
        label = inner.strip()
        new = LINK_TEXT.get(label)
        if not new:
            return m.group(0)
        if href in PAGE_SLUGS and has_en(href):
            href = href.rstrip('/') + '/en/'
        return f'<a href="{href}"{attrs}>{new}</a>'

    return re.sub(r'<a href="([^"]*)"([^>]*)>(.*?)</a>', repl, text, flags=re.S)


def nav_and_footer(text, slug):
    """导航、面包屑、页脚、按钮文案改英文，并把站内链接指向 /en/ 版本。"""
    # 语言按钮：面向英文读者显示「中文」
    text = re.sub(r'(<button id="langSwitch"[^>]*>)EN(</button>)', r'\1中文\2', text)
    text = text.replace('aria-label="2RTK.COM 首页"', 'aria-label="2RTK.COM home"')
    text = text.replace('aria-label="站点导航"', 'aria-label="Site navigation"')
    text = text.replace('免费 RTK 基准站地图 · 搭建教程 · NTRIP Caster',
                        'Free RTK base station map · Setup guides · NTRIP Caster')
    text = text.replace('data-toc aria-label="本页目录"', 'data-toc aria-label="On this page"')
    text = text.replace('2rtk.com 展示免费的 RTK 基准站公共资源 · 提供免费 NTRIP Caster 测试 · 数据每 6 小时更新',
                        '2rtk.com indexes free public RTK base stations · provides a free NTRIP Caster for testing · data refreshed every 6 hours')
    text = text.replace('若你的站点被收录且不希望展示，或认为侵犯了你的权益，请联系 i@jia.im',
                        'If your station is listed and you would rather it were not, or you believe your rights are being infringed, contact i@jia.im')
    return localize_links(text)


def body_bounds(text):
    """取 <body> 起止位置，避免误伤 head 里的 meta。"""
    start = text.index('<body>')
    end = text.rindex('</body>')
    return start, end


def normalize(inner):
    """把块内空白压平，作为匹配键，避免缩进不同导致对不上。"""
    return re.sub(r'\s+', ' ', inner).strip()


def find_blocks(text):
    """按出现顺序返回 (tag, start, end_of_open_tag, inner_start, inner_end)"""
    start, end = body_bounds(text)
    region = text[start:end]
    out = []
    pattern = re.compile(r'<(' + '|'.join(BLOCK_TAGS) + r')(\s[^>]*)?>(.*?)</\1>', re.S)
    for m in pattern.finditer(region):
        tag = m.group(1)
        inner = m.group(3)
        norm = normalize(inner)
        if not norm or not CJK.search(norm):
            continue  # 纯英文/数字/代码不处理
        if SKIP_HINT.match(norm):
            continue
        # 含子块（比如 td 里套 strong、li 里套 code）时仍然翻译，保留行内标签
        out.append({
            'tag': tag,
            'abs_start': start + m.start(),
            'inner': inner,
            'norm': norm,
        })
    return out


def key_for(index, norm):
    h = hashlib.sha1(norm.encode('utf-8')).hexdigest()[:8]
    return f'{index:03d}_{h}'


def extract(slug):
    src = os.path.join(ROOT, 'site', slug, 'index.html')
    text = open(src, encoding='utf-8').read()
    blocks = find_blocks(text)

    os.makedirs(TRANS_DIR, exist_ok=True)
    path = os.path.join(TRANS_DIR, f'{slug}.json')
    old = {}
    if os.path.exists(path):
        old = json.load(open(path, encoding='utf-8')).get('blocks', {})
    by_zh = {v['zh']: v.get('en', '') for v in old.values()}

    out = {}
    for i, b in enumerate(blocks):
        k = key_for(i, b['norm'])
        out[k] = {'zh': b['norm'], 'en': by_zh.get(b['norm'], '')}

    payload = {'slug': slug, 'blocks': out}
    json.dump(payload, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    filled = sum(1 for v in out.values() if v['en'])
    print(f'[ok] {len(out)} 个可译块 -> {os.path.relpath(path, ROOT)}（已填 {filled} 条）')


def head_for(slug, text, title_en, desc_en):
    """把 <head> 里与语言相关的部分换成英文版。"""
    text = text.replace('<html lang="zh-CN" data-lang="zh"',
                        '<html lang="en" data-lang="en"')
    text = text.replace(f'data-alt-path="/{slug}/en/"', f'data-alt-path="/{slug}/"')
    # canonical 指向 /en/，并与中文页互指
    text = re.sub(r'<link rel="canonical"[^>]*>',
                  f'<link rel="canonical" href="__SITE_ORIGIN__/{slug}/en/" />', text)
    text = re.sub(r'\s*<link rel="alternate" hreflang="[^"]*"[^>]*>', '', text)
    alts = (f'\n  <link rel="alternate" hreflang="zh-CN" href="__SITE_ORIGIN__/{slug}/" />'
            f'\n  <link rel="alternate" hreflang="en" href="__SITE_ORIGIN__/{slug}/en/" />'
            f'\n  <link rel="alternate" hreflang="x-default" href="__SITE_ORIGIN__/{slug}/" />')
    text = text.replace(f'<link rel="canonical" href="__SITE_ORIGIN__/{slug}/en/" />',
                        f'<link rel="canonical" href="__SITE_ORIGIN__/{slug}/en/" />' + alts, 1)

    if title_en:
        text = re.sub(r'<title>.*?</title>', f'<title>{title_en}</title>', text, flags=re.S)
        text = re.sub(r'(<meta property="og:title" content=")[^"]*(")',
                      lambda m: m.group(1) + title_en + m.group(2), text)
    if desc_en:
        text = re.sub(r'(<meta name="description" content=")[^"]*(")',
                      lambda m: m.group(1) + desc_en + m.group(2), text)
        text = re.sub(r'(<meta property="og:description" content=")[^"]*(")',
                      lambda m: m.group(1) + desc_en + m.group(2), text)

    text = text.replace('<meta property="og:locale" content="zh_CN" />',
                        '<meta property="og:locale" content="en_US" />\n'
                        '  <meta property="og:locale:alternate" content="zh_CN" />')
    text = re.sub(r'(<meta property="og:url" content=")[^"]*(")',
                  lambda m: m.group(1) + f'__SITE_ORIGIN__/{slug}/en/' + m.group(2), text)
    return text


def nav_and_footer(text, slug):
    """导航、页脚、按钮文案改英文，并把站内链接指向 /en/ 版本。"""
    # 语言按钮：面向英文读者显示「中文」
    text = re.sub(r'(<button id="langSwitch"[^>]*>)EN(</button>)', r'\1中文\2', text)
    text = text.replace('aria-label="2RTK.COM 首页"', 'aria-label="2RTK.COM home"')
    text = text.replace('aria-label="站点导航"', 'aria-label="Site navigation"')
    text = text.replace('免费 RTK 基准站地图 · 搭建教程 · NTRIP Caster',
                        'Free RTK base station map · Setup guides · NTRIP Caster')
    text = text.replace('data-toc aria-label="本页目录"', 'data-toc aria-label="On this page"')
    text = text.replace('2rtk.com 展示免费的 RTK 基准站公共资源 · 提供免费 NTRIP Caster 测试 · 数据每 6 小时更新',
                        '2rtk.com indexes free public RTK base stations · provides a free NTRIP Caster for testing · data refreshed every 6 hours')
    text = text.replace('若你的站点被收录且不希望展示，或认为侵犯了你的权益，请联系 i@jia.im',
                        'If your station is listed and you would rather it were not, or you believe your rights are being infringed, contact i@jia.im')
    return localize_links(text)


def build(slug):
    src = os.path.join(ROOT, 'site', slug, 'index.html')
    dst_dir = os.path.join(ROOT, 'site', slug, 'en')
    trans_path = os.path.join(TRANS_DIR, f'{slug}.json')
    if not os.path.exists(trans_path):
        sys.exit(f'[fail] 缺少 {os.path.relpath(trans_path, ROOT)}，先跑 --extract')

    payload = json.load(open(trans_path, encoding='utf-8'))
    blocks_cfg = payload['blocks']
    text = open(src, encoding='utf-8').read()
    blocks = find_blocks(text)

    by_zh = {v['zh']: v.get('en', '') for v in blocks_cfg.values() if v.get('en')}
    missing = []
    # 从后往前替换，保证前面的偏移量不失效
    for b in reversed(blocks):
        en = by_zh.get(b['norm'])
        if not en:
            missing.append(b['norm'][:60])
            continue
        open_end = text.index('>', b['abs_start']) + 1
        close_start = text.index('</' + b['tag'] + '>', open_end)
        text = text[:open_end] + en + text[close_start:]

    text = head_for(slug, text, payload.get('title_en'), payload.get('desc_en'))
    text = nav_and_footer(text, slug)

    # 补充词典：SVG 图内文字、chip 标签、流程图小字等零碎文案，
    # 按长度从长到短替换，避免「基准站」吃掉「RTK 基准站」
    extras = payload.get('extras') or {}
    for zh in sorted(extras, key=len, reverse=True):
        text = text.replace(zh, extras[zh])

    os.makedirs(dst_dir, exist_ok=True)
    out_path = os.path.join(dst_dir, 'index.html')
    open(out_path, 'w', encoding='utf-8').write(text)
    print(f'[ok] 已生成 {os.path.relpath(out_path, ROOT)}')
    if missing:
        print(f'[warn] 仍有 {len(missing)} 块未翻译：')
        for m in missing[:20]:
            print('   -', m)
    else:
        print('[ok] 所有可译块均已回填')


def check(slug):
    path = os.path.join(ROOT, 'site', slug, 'en', 'index.html')
    text = open(path, encoding='utf-8').read()
    start, end = body_bounds(text)
    body = text[start:end]
    # 语言按钮上的「中文」是刻意保留的，不算漏译
    body = re.sub(r'(<button id="langSwitch"[^>]*>)中文(</button>)', r'\1\2', body)
    hits = []
    for m in re.finditer(r'>([^<>]*[\u4e00-\u9fff][^<>]*)<', body):
        s = m.group(1).strip()
        # 界面上的语言标签「中文 / EN」「中文」是刻意保留的产品文案
        rest = s.replace('中文 / EN', '').replace('中文', '')
        if s and re.search(r'[\u4e00-\u9fff]', rest):
            hits.append(s)
    if hits:
        print(f'[warn] 正文仍残留 {len(hits)} 处中文：')
        for h in hits:
            print('   -', h[:70])
    else:
        print('[ok] 正文无中文残留')
    return len(hits)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--slug', required=True)
    ap.add_argument('--extract', action='store_true')
    ap.add_argument('--build', action='store_true')
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    if a.extract:
        extract(a.slug)
    if a.build:
        build(a.slug)
    if a.check:
        check(a.slug)
    if not (a.extract or a.build or a.check):
        ap.print_help()


if __name__ == '__main__':
    main()
