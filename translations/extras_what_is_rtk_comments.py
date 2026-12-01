"""把 what-is-rtk 英文页里剩余的脚本注释、HTML 注释一并英化。"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'translations', 'what-is-rtk.json')

ADD = {
    '/* ===== 页首 RTK 链路动图：卫星波场 + 各链路数据包 ===== */':
        '/* ===== hero RTK chain animation: satellite wave field + packets per link ===== */',
    '/* ===== 页首 RTK 链路动图 ===== */': '/* ===== hero RTK chain animation ===== */',
    '/* 图内文字 */': '/* in-figure text */',
    '/* 流动虚线 / 旋转 / 呼吸 */': '/* dashed flow / rotation / breathing */',
    '/* Rover设备的无线信号扇形波 */': '/* wireless fan-shaped waves from the rover */',
    '/* Base station数传扇形波 */': '/* radio fan-shaped waves from the base station */',
    '/* 1. 卫星电磁波：同心圆持续扩散 */': '/* 1. satellite waves: concentric circles spreading out */',
    '/* 2. 各链路上的数据包 */': '/* 2. packets travelling on each link */',
    '/* 3. 渲染 */': '/* 3. render */',
    '/* 4. 离开视口就停算，回到视口继续，省电 */':
        '/* 4. pause when offscreen, resume when back, to save power */',
    '<!-- 唯一的一颗卫星 -->': '<!-- the only satellite -->',
    '<!-- 数传直连：Base station以扇形波直接把改正数发给Rover（不经 Caster） -->':
        '<!-- direct radio: the base station sends corrections straight to the rover (no Caster) -->',
    '<!-- 上传：Base station → 2RTK NTRIP Server → Mountpoint -->':
        '<!-- upload: base station → 2RTK NTRIP Server → mountpoint -->',
    '<!-- 转发：Caster 从Mountpoint → 2RTK NTRIP Client → 各用户 -->':
        '<!-- relay: Caster from mountpoint → 2RTK NTRIP Client → each user -->',
    '<!-- 三个Mountpoint -->': '<!-- three mountpoints -->',
    '<!-- 图例 -->': '<!-- legend -->',
}


def main():
    data = json.load(open(PATH, encoding='utf-8'))
    extras = data.get('extras', {})
    extras.update(ADD)
    data['extras'] = extras
    json.dump(data, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print('extras', len(extras))


if __name__ == '__main__':
    main()
