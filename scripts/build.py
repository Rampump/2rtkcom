"""Cloudflare Pages 构建脚本。

职责：
1. 由环境变量生成 dist/config.js（Ion token 不进代码库）
2. 扫描 data/*.json 生成 data/files.json（避免手工维护遗漏）
3. 替换 index.html 与 site/ 下内容页中的 __SITE_ORIGIN__ / __BUILD_ID__ 占位符
4. 生成 robots.txt 与 sitemap.xml（SEO，收录地图页与全部内容页）
5. 组装 dist/ 产物目录（index.html、site 内容页、assets/、images/、data/）

环境变量（均为可选）：
    CESIUM_ION_TOKEN   Cesium Ion 访问令牌
    SITE_ORIGIN        站点域名，默认 https://2rtk.com
    HOME_ORIGIN        首页站域名，默认 https://2rtk.com（地图与内容页同站）

用法：
    python scripts/build.py                 # 完整构建到 dist/
    python scripts/build.py --files-json    # 仅刷新 data/files.json（供 Actions 采集后调用）
"""
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, 'data')
DIST_DIR = os.path.join(ROOT, 'dist')
SITE_DIR = os.path.join(ROOT, 'site')

# files.json 不收录的自身元数据文件
EXCLUDED = {'files.json', 'meta.json'}
# 不生成瘦身索引的文件：卫星星历/元信息不是"站点表"，字段有各自语义
LITE_EXCLUDED = {'sat-meta.json', 'meta.json', 'files.json', 'tle-gnss.json'}

DEFAULT_SITE_ORIGIN = 'https://2rtk.com'
DEFAULT_HOME_ORIGIN = 'https://2rtk.com'

# 内容页清单：目录名 -> (sitemap 权重, 更新频率)
# 顺序即 sitemap 中的顺序，首页单独处理
PAGES = [
    ('rtk-base', '1.0', 'monthly'),
    ('caster', '0.9', 'monthly'),
    ('what-is-rtk', '0.8', 'monthly'),
    ('test-caster', '0.7', 'weekly'),
    ('about', '0.4', 'yearly'),
]


def get_site_origin():
    """地图站根地址，去掉末尾斜杠"""
    origin = os.environ.get('SITE_ORIGIN', '').strip() or DEFAULT_SITE_ORIGIN
    return origin.rstrip('/')


def get_home_origin():
    """首页站根地址（教程 / 2RTK Server / Caster 页面所在域名）"""
    origin = os.environ.get('HOME_ORIGIN', '').strip() or DEFAULT_HOME_ORIGIN
    return origin.rstrip('/')


def collect_json_files():
    """扫描 data 目录下的站点数据文件，返回排序后的文件名列表"""
    if not os.path.isdir(DATA_DIR):
        return []
    names = []
    for name in os.listdir(DATA_DIR):
        if not name.endswith('.json'):
            continue
        if name in EXCLUDED:
            continue
        path = os.path.join(DATA_DIR, name)
        # 校验 JSON 合法性，坏文件不进入列表，避免前端整体加载失败
        try:
            with open(path, 'r', encoding='utf-8') as f:
                json.load(f)
        except Exception as exc:
            print(f"[skip] {name} JSON 无效: {exc}")
            continue
        names.append(name)
    return sorted(names)


def write_files_json():
    names = collect_json_files()
    target = os.path.join(DATA_DIR, 'files.json')
    with open(target, 'w', encoding='utf-8') as f:
        json.dump(names, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(f"[ok] data/files.json 已更新，共 {len(names)} 个数据文件")
    return names


def config_js_content():
    """config.js 的内容（同时也是内联进 index.html 的那一段）"""
    ion_token = os.environ.get('CESIUM_ION_TOKEN', '').strip()
    payload = {
        'cesiumIonToken': ion_token,
        'siteOrigin': get_site_origin(),
        'homeOrigin': get_home_origin(),
    }
    return (
        '/* 由 scripts/build.py 生成，请勿手工编辑或提交 */\n'
        'window.__2RTK_CONFIG = '
        + json.dumps(payload, ensure_ascii=False)
        + ';\n'
    )


def write_config_js(dist_dir):
    ion_token = os.environ.get('CESIUM_ION_TOKEN', '').strip()
    origin = get_site_origin()
    home = get_home_origin()

    if ion_token:
        print("[ok] 已注入 CESIUM_ION_TOKEN")
    else:
        print("[info] 未配置 Ion 凭证，将使用公共图源（Esri 影像 / Esri 街道 / OSM）")
    print(f"[info] 地图站: {origin} | 首页站: {home}")

    content = config_js_content()
    with open(os.path.join(dist_dir, 'config.js'), 'w', encoding='utf-8') as f:
        f.write(content)
    # 同步一份到根目录，便于本地直接 python -m http.server 预览（已在 .gitignore 中排除）
    # Cloudflare Pages 构建环境里不需要这份副本，跳过以免污染构建缓存
    if not os.environ.get('CF_PAGES'):
        with open(os.path.join(ROOT, 'config.js'), 'w', encoding='utf-8') as f:
            f.write(content)


def write_lite_data(dst_data):
    """为每个站点数据文件生成瘦身索引 <name>.lite.json。

    为什么需要：全量数据里塞了大量"点开详情才用得到"的字段
    （NTRIP 源的 registration_address/username/password，IGS 的站志
    Antenna/Receiver/Product 日期表），单站 0.5~1.3 KB，135 个 IGS 站
    就要 705 KB，国内链路首屏十几秒。瘦身文件只保留画点与列表所需字段，
    IGS 705 KB -> 65 KB，其余源各瘦 50%~60%。
    前端先画瘦身索引秒出点位，再后台拉全量补详情，语义完全不变。
    """
    if not os.path.isdir(dst_data):
        return
    # NTRIP 类源（数组结构）保留的字段；顺序即输出顺序
    keep = ['name', 'latitude', 'longitude', 'height', 'country',
            'network', 'format', 'systems', 'server_host', 'server_port']
    total_src = total_lite = 0
    for name in os.listdir(dst_data):
        if not name.endswith('.json') or name in EXCLUDED or name in LITE_EXCLUDED:
            continue
        if name.endswith('.lite.json'):
            continue
        src = os.path.join(dst_data, name)
        try:
            with open(src, 'r', encoding='utf-8') as f:
                raw = f.read()
            data = json.loads(raw)
        except Exception:
            continue

        if isinstance(data, dict):
            # IGS：以站点号为键的对象，字段名保持 PascalCase，
            # 前端 normalizeIgsStations() 无需改动即可识别
            lite = {}
            for key, st in data.items():
                if not isinstance(st, dict):
                    continue
                lite[key] = {
                    'id': key,
                    'name': key,
                    'Latitude': st.get('Latitude'),
                    'Longitude': st.get('Longitude'),
                    'Height': st.get('Height', 0),
                    'CountryOrRegion': st.get('CountryOrRegion', ''),
                }
        elif isinstance(data, list):
            lite = []
            for st in data:
                if not isinstance(st, dict):
                    continue
                item = {}
                for k in keep:
                    if k in st:
                        item[k] = st[k]
                lite.append(item)
        else:
            continue

        out = json.dumps(lite, ensure_ascii=False, separators=(',', ':'))
        with open(os.path.join(dst_data, name.replace('.json', '.lite.json')),
                  'w', encoding='utf-8') as f:
            f.write(out)
        total_src += len(raw)
        total_lite += len(out)
    if total_src:
        print(f"[ok] 已生成瘦身索引，{total_src / 1024:.0f} KB -> {total_lite / 1024:.0f} KB"
              f"（省 {(1 - total_lite / total_src) * 100:.0f}%）")


def sync_language_versions(dist_dir):
    """没有英文版的页面：清空 data-alt-path，但保留语言按钮。

    保留按钮是刻意的：按钮在缺少对侧页面时会回首页（首页支持双语），
    否则英文读者点进未翻译页面后会彻底找不到切回英文的入口。
    清空 data-alt-path 则能阻止渲染前的自动跳转打到 404。
    """
    if not os.path.isdir(SITE_DIR):
        return 0
    downgraded = 0
    for slug in os.listdir(SITE_DIR):
        slug_dir = os.path.join(SITE_DIR, slug)
        if not os.path.isdir(slug_dir) or slug == 'assets':
            continue
        en_page = os.path.join(slug_dir, 'en', 'index.html')
        zh_dist = os.path.join(dist_dir, slug, 'index.html')
        if os.path.exists(en_page) or not os.path.exists(zh_dist):
            continue
        with open(zh_dist, 'r', encoding='utf-8') as f:
            text = f.read()
        patched = text.replace(f'data-alt-path="/{slug}/en/"', 'data-alt-path=""')
        if patched != text:
            with open(zh_dist, 'w', encoding='utf-8') as f:
                f.write(patched)
            downgraded += 1
            print(f"[warn] {slug} 缺少英文版：按钮降级为「回首页」，且不参与 ?lang=en 跳转")
    return downgraded


def get_file_lastmod(rel_path, fallback):
    """获取源文件真实最后修改日期（优先 Git 提交日期，回退文件 mtime）。

    避免每 6 小时自动采集 data/ 触发重建时，把未改动教程页的 lastmod 全部刷成当天。
    """
    abs_path = os.path.join(ROOT, rel_path)
    try:
        out = subprocess.check_output(
            ['git', 'log', '-1', '--format=%cs', '--', rel_path],
            cwd=ROOT,
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        if len(out) == 10 and out[4] == '-' and out[7] == '-':
            return out
    except Exception:
        pass
    try:
        return datetime.fromtimestamp(os.path.getmtime(abs_path)).strftime('%Y-%m-%d')
    except Exception:
        return fallback


def write_seo_files(dist_dir):
    """生成 robots.txt 与 sitemap.xml。

    地图页与内容页现在同属一个站点（SITE_ORIGIN），sitemap 统一收录。
    """
    origin = get_site_origin()

    robots = (
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {origin}/sitemap.xml\n"
    )
    with open(os.path.join(dist_dir, 'robots.txt'), 'w', encoding='utf-8') as f:
        f.write(robots)

    today = datetime.now().strftime('%Y-%m-%d')
    urls = [('/', '1.0', 'daily', today)]
    for slug, prio, freq in PAGES:
        rel_zh = os.path.join('site', slug, 'index.html')
        urls.append(('/%s/' % slug, prio, freq, get_file_lastmod(rel_zh, today)))
    # 英文版单独收录；缺失的页面不写进 sitemap，避免出现 404 条目
    for slug, prio, freq in PAGES:
        rel_en = os.path.join('site', slug, 'en', 'index.html')
        if os.path.exists(os.path.join(ROOT, rel_en)):
            urls.append(('/%s/en/' % slug, prio, freq, get_file_lastmod(rel_en, today)))

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for path, prio, freq, lastmod in urls:
        lines += [
            '  <url>',
            f'    <loc>{origin}{path}</loc>',
            f'    <lastmod>{lastmod}</lastmod>',
            f'    <changefreq>{freq}</changefreq>',
            f'    <priority>{prio}</priority>',
            '  </url>',
        ]
    lines.append('</urlset>')
    with open(os.path.join(dist_dir, 'sitemap.xml'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')

    print(f"[ok] 已生成 robots.txt 与 sitemap.xml（{len(urls)} 条 URL）")


def render_pages(dist_dir, build_id, origin):
    """把 site/ 下的静态内容页渲染到 dist/，并替换占位符。

    site/ 目录结构与最终 URL 一一对应：
        site/assets/site.css      -> /assets/site.css
        site/what-is-rtk/index.html -> /what-is-rtk/
    """
    if not os.path.isdir(SITE_DIR):
        print("[warn] 未找到 site/ 目录，跳过内容页")
        return 0

    count = 0
    for dirpath, _dirnames, filenames in os.walk(SITE_DIR):
        rel_dir = os.path.relpath(dirpath, SITE_DIR)
        out_dir = dist_dir if rel_dir == '.' else os.path.join(dist_dir, rel_dir)
        os.makedirs(out_dir, exist_ok=True)

        for name in filenames:
            # 备份 / 草稿不进产物：*.bak、*.old、以 . 开头
            if name.endswith(('.bak', '.old', '.orig')) or name.startswith('.'):
                continue
            src = os.path.join(dirpath, name)
            dst = os.path.join(out_dir, name)
            # Cloudflare Pages 专属配置：原样复制到产物根目录，不做占位符替换
            #（_redirects / _headers 必须位于 dist 根，CF 才会读取）
            if name in ('_redirects', '_headers', '_routes.json') and rel_dir == '.':
                shutil.copy2(src, dst)
                print(f"[ok] 已复制 Cloudflare 配置 {name}")
                continue
            if name.endswith(('.html', '.js', '.css', '.xml', '.txt')):
                with open(src, 'r', encoding='utf-8') as f:
                    text = f.read()
                text = text.replace('__SITE_ORIGIN__', origin)
                text = text.replace('__BUILD_ID__', build_id)
                leftover = [p for p in ('__SITE_ORIGIN__', '__BUILD_ID__') if p in text]
                if leftover:
                    raise SystemExit(f"[fail] {name} 中仍有未替换的占位符: {leftover}")
                with open(dst, 'w', encoding='utf-8') as f:
                    f.write(text)
                if name.endswith('.html'):
                    count += 1
            else:
                shutil.copy2(src, dst)
    print(f"[ok] 内容页渲染完成，共 {count} 个 HTML 页面")
    return count


def ensure_optional_data():
    """2rtk.json 缺失时生成空数组占位，避免前端按钮 404"""
    path = os.path.join(DATA_DIR, '2rtk.json')
    if not os.path.exists(path):
        with open(path, 'w', encoding='utf-8') as f:
            f.write('[]\n')
        print("[ok] data/2rtk.json 缺失，已生成空占位")


def build():
    write_files_json()
    ensure_optional_data()
    # 占位文件需重新纳入 files.json
    write_files_json()

    # 增量覆盖而非整目录删除，避免触发文件保护策略
    os.makedirs(DIST_DIR, exist_ok=True)

    # 站点主体：替换站点域名占位符与构建版本号
    build_id = datetime.now().strftime('%Y%m%d%H%M%S')
    origin = get_site_origin()
    home = get_home_origin()
    with open(os.path.join(ROOT, 'index.html'), 'r', encoding='utf-8') as f:
        html = f.read()
    html = html.replace('__SITE_ORIGIN__', origin)
    html = html.replace('__HOME_ORIGIN__', home)
    html = html.replace('__BUILD_ID__', build_id)

    # config.js 只有 3 个字段（181 字节），却要多花一次完整往返：
    # 国内链路上这 181 字节实测 4.3 秒，直接内联进 HTML 省掉。
    inline_cfg = '<script>window.__2RTK_CONFIG = ' + json.dumps(
        {'cesiumIonToken': os.environ.get('CESIUM_ION_TOKEN', '').strip(),
         'siteOrigin': origin, 'homeOrigin': home}, ensure_ascii=False) + ';</script>'
    html_inlined = re.sub(r'<script src="\./config\.js\?v=[^"]*"[^>]*></script>',
                          inline_cfg, html, count=1)
    if html_inlined == html:
        print("[warn] 未找到 config.js 外链标签，保持原样（不内联）")
    else:
        html = html_inlined
        print("[ok] config.js 已内联进 index.html（省 1 次请求）")
    with open(os.path.join(DIST_DIR, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(html)

    # 兜底：源码里若残留占位符，说明有遗漏，直接报错避免线上出现脏字符串
    leftover = [p for p in ('__SITE_ORIGIN__', '__HOME_ORIGIN__', '__BUILD_ID__') if p in html]
    if leftover:
        raise SystemExit(f"[fail] index.html 中仍有未替换的占位符: {leftover}")

    # 图片资源
    src_images = os.path.join(ROOT, 'images')
    if os.path.isdir(src_images):
        dst_images = os.path.join(DIST_DIR, 'images')
        shutil.copytree(src_images, dst_images, dirs_exist_ok=True)
        # 与 data/ 同样处理：源里已删除的图不能继续留在产物里被打包上传
        pruned = 0
        for dirpath, _dirs, names in os.walk(dst_images):
            rel_dir = os.path.relpath(dirpath, dst_images)
            for name in names:
                if not os.path.exists(os.path.join(src_images, rel_dir, name)):
                    os.remove(os.path.join(dirpath, name))
                    pruned += 1
        if pruned:
            print(f"[ok] 已清理 dist/images 残留 {pruned} 个文件")
    # 数据文件
    dst_data = os.path.join(DIST_DIR, 'data')
    os.makedirs(dst_data, exist_ok=True)
    for name in os.listdir(DATA_DIR):
        if not name.endswith('.json'):
            continue
        # 源文件保留缩进便于 review，产物写成紧凑 JSON：语义不变，体积通常省 30%~45%
        src_json = os.path.join(DATA_DIR, name)
        dst_json = os.path.join(dst_data, name)
        try:
            with open(src_json, 'r', encoding='utf-8') as f:
                payload = json.load(f)
            with open(dst_json, 'w', encoding='utf-8') as f:
                json.dump(payload, f, ensure_ascii=False, separators=(',', ':'))
        except (ValueError, UnicodeDecodeError) as exc:
            # 非法 JSON 不阻断构建，退回原样复制，交由采集侧排查
            print(f"[warn] {name} 解析失败（{exc}），按原文件复制")
            shutil.copy2(src_json, dst_json)

    # 清理 dist/data 中源目录已不存在的残留（数据源停用后旧 json 不应继续发布）
    stale = [
        name for name in os.listdir(dst_data)
        if name.endswith('.json') and not os.path.exists(os.path.join(DATA_DIR, name))
    ]
    for name in stale:
        os.remove(os.path.join(dst_data, name))
    if stale:
        print(f"[ok] 已清理 dist/data 残留 {len(stale)} 个：{', '.join(sorted(stale))}")

    # 卫星 TLE（前端优先读这份本地文件，避免被 CelesTrak 限流时画不出卫星）
    tle_src = os.path.join(DATA_DIR, 'tle-gnss.txt')
    if os.path.exists(tle_src):
        shutil.copy2(tle_src, os.path.join(dst_data, 'tle-gnss.txt'))
        print(f"[ok] 已同步 data/tle-gnss.txt（{os.path.getsize(tle_src) / 1024:.1f} KB）")
    else:
        print("[warn] 缺少 data/tle-gnss.txt，前端将回退到 CelesTrak 实时接口（容易被限流）")
        print("       执行 python scripts/fetch_tle.py 生成")

    write_config_js(DIST_DIR)
    write_lite_data(dst_data)
    render_pages(DIST_DIR, build_id, origin)
    sync_language_versions(DIST_DIR)
    write_seo_files(DIST_DIR)
    print(f"[ok] 构建完成 -> {DIST_DIR}")


if __name__ == '__main__':
    if '--files-json' in sys.argv:
        write_files_json()
    else:
        build()
