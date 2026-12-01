"""images/ 资源瘦身：超出显示宽度的截图降采样 + PNG/JPG 转 WebP。

策略
----
1. 正文栏宽度 .prose 为 780px，高清屏按 2x 取 1600px 作为上限，
   超过该宽度的截图等比缩放，避免把 2800px 的原始截图塞进 4G 网络。
2. PNG（截图，大面积纯色文字）转 WebP q88 基本无损，通常省 40%~55%。
   JPG（实物照片）同样转 WebP，只有确实变小才替换。
3. 转换成功后同步改写 HTML 中的 *.png / *.jpg 引用，并删除原文件。
4. 收益不足 5% 的文件保持原样，避免无意义改动。

用法
----
    python scripts/optimize_images.py --dry-run   # 只报告，不改文件
    python scripts/optimize_images.py             # 实际执行
"""

import argparse
import io
import os
import re
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES = os.path.join(ROOT, 'images')
MAX_WIDTH = 1600
QUALITY = 88
MIN_GAIN = 0.05  # 至少省 5% 才替换


def collect_html():
    files = []
    for base in (ROOT, os.path.join(ROOT, 'site')):
        for dirpath, _dirs, names in os.walk(base):
            if '\\.git' in dirpath or '\\dist' in dirpath or '\\.tmp' in dirpath:
                continue
            for n in names:
                if n.endswith('.html'):
                    files.append(os.path.join(dirpath, n))
    return files


def rewrite_refs(html_files, old_name, new_name):
    """把 HTML 里对 old_name 的引用换成 new_name，返回改到的文件数。"""
    pat = re.compile(r'(?<![0-9A-Za-z_-])' + re.escape(old_name) + r'(?![\w.-])')
    touched = 0
    for path in html_files:
        with open(path, 'r', encoding='utf-8') as f:
            text = f.read()
        if not pat.search(text):
            continue
        with open(path, 'w', encoding='utf-8') as f:
            f.write(pat.sub(new_name, text))
        touched += 1
    return touched


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--max-width', type=int, default=MAX_WIDTH)
    ap.add_argument('--quality', type=int, default=QUALITY)
    args = ap.parse_args()

    html_files = collect_html()
    targets = []
    for dirpath, _dirs, names in os.walk(IMAGES):
        for n in sorted(names):
            if n.lower().endswith(('.png', '.jpg', '.jpeg')):
                targets.append(os.path.join(dirpath, n))

    total_before = total_after = 0
    changed = []
    print(f"{'原大小':>9}  {'新大小':>9}  {'省':>5}  {'尺寸':>12}  文件")
    print('-' * 78)

    for src in targets:
        before = os.path.getsize(src)
        total_before += before
        try:
            im = Image.open(src)
            im.load()
        except Exception as exc:  # 损坏文件不阻断整体流程
            print(f"[skip] 无法读取 {src}: {exc}", file=sys.stderr)
            total_after += before
            continue

        w, h = im.size
        resized = False
        if w > args.max_width:
            nh = round(h * args.max_width / w)
            im = im.resize((args.max_width, nh), Image.LANCZOS)
            resized = True

        has_alpha = im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info)
        work = im if has_alpha else im.convert('RGB')
        buf = io.BytesIO()
        work.save(buf, 'WEBP', quality=args.quality, method=6)
        after = buf.tell()

        new_name = os.path.splitext(os.path.basename(src))[0] + '.webp'
        dst = os.path.join(os.path.dirname(src), new_name)
        old_name = os.path.basename(src)
        gain = 1 - after / before
        same_name = old_name == new_name

        # 已是 webp 目标名的 png（罕见）或收益不足，都不动
        if gain < MIN_GAIN and not resized:
            total_after += before
            print(f"{before/1024:8.0f}K  {after/1024:8.0f}K  {gain*100:4.0f}%  {w}x{h}  {os.path.relpath(src, ROOT)}  （收益不足，保留）")
            continue

        rel = os.path.relpath(src, ROOT).replace('\\', '/')
        print(f"{before/1024:8.0f}K  {after/1024:8.0f}K  {gain*100:4.0f}%  {w}x{h}{' ->' + str(work.size) if resized else ''}  {rel}")
        total_after += after

        if args.dry_run:
            continue

        with open(dst, 'wb') as f:
            f.write(buf.getvalue())
        if not same_name:
            os.remove(src)
            n = rewrite_refs(html_files, old_name, new_name)
            print(f"         -> 已改写 {n} 个 HTML 中的引用为 {new_name}")
        changed.append((rel, before, after))

    print('-' * 78)
    print(f"合计 {total_before/1024/1024:.2f} MB -> {total_after/1024/1024:.2f} MB"
          f"（省 {(1 - total_after/total_before)*100:.1f}%）")
    if changed:
        print(f"实际替换 {len(changed)} 个文件" + ("（dry-run 未落盘）" if args.dry_run else ""))


if __name__ == '__main__':
    main()
