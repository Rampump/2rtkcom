"""what-is-rtk 的补充词典：SVG 图内文字、chip 标签、流程图小字。

这些零碎文案不由块级提取器处理（它们在 <text>/<span>/<div> 里），
这里按整串替换写入 translations/what-is-rtk.json 的 extras 字段。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'translations', 'what-is-rtk.json')

EXTRAS = {
    # hero / chips
    'RTK 入门': 'RTK basics',
    '厘米级定位': 'Centimetre accuracy',
    '载波相位': 'Carrier phase',
    '整周模糊度': 'Integer ambiguity',

    # 页首动图的外框与说明
    'RTK 链路实时动画': 'RTK link, live',
    'RTK 数据流动画：卫星以载波播发信号，RTK 基准站生成 RTCM 改正数，经 2RTK NTRIP Server 推向 2RTK NTRIP Caster，再由 2RTK01/02/03 三个挂载点分发给流动站':
        'RTK data-flow animation: satellites broadcast carrier signals, the RTK base station generates RTCM corrections, 2RTK NTRIP Server pushes them to 2RTK NTRIP Caster, which fans them out to rovers through the mountpoints 2RTK01/02/03',

    # SVG 内节点文字
    'GNSS 卫星：以载波形式持续向地面播发测距信号': 'GNSS satellite: continuously broadcasts ranging signals on a carrier',
    'RTK 基准站：坐标已知，用观测值反算误差，生成 RTCM 改正数': 'RTK base station: known coordinates, derives errors from its own observations and generates RTCM corrections',
    'RTK 基准站': 'RTK base station',
    'RTK BASE · 坐标已知': 'RTK BASE · position known',
    'Δ 生成 RTCM 改正数': 'Δ generates RTCM corrections',
    '数传 · 电台直连': 'data link · radio, direct',
    '2RTK NTRIP Caster：存放挂载点、鉴权与源表，把一个挂载点的流同时转发给多个用户':
        '2RTK NTRIP Caster: holds mountpoints, authentication and the sourcetable, forwarding one mountpoint stream to many users at once',
    '2RTK NTRIP Client · 各用户拉流': '2RTK NTRIP Client · each user pulls',
    '上传写入挂载点': 'uploads into a mountpoint',
    '一个挂载点 · 同时转发给 N 个用户': 'one mountpoint · fanned out to N users',
    '挂载点 2RTK01：基准站经 NTRIP Server 上传到这里的一路 RTCM 流': 'Mountpoint 2RTK01: one RTCM stream uploaded here by a base station through an NTRIP Server',
    '挂载点 2RTK02：基准站经 NTRIP Server 上传到这里的一路 RTCM 流': 'Mountpoint 2RTK02: one RTCM stream uploaded here by a base station through an NTRIP Server',
    '挂载点 2RTK03：基准站经 NTRIP Server 上传到这里的一路 RTCM 流': 'Mountpoint 2RTK03: one RTCM stream uploaded here by a base station through an NTRIP Server',
    '挂载点': 'Mountpoint',
    '流动站 ROVER：订阅挂载点，收到改正数后解出厘米级坐标': 'Rover: subscribes to a mountpoint and solves a centimetre position once corrections arrive',
    '流动站 ROVER': 'Rover',
    '手簿 / 车载 / 无人机': 'controller / vehicle / drone',

    # 图例
    'RTCM 改正数': 'RTCM corrections',
    'Caster 分发与拉流': 'Caster fan-out and pull',
    '卫星载波信号': 'satellite carrier signal',
    '数传直连（不经 Caster）': 'radio link, direct (bypasses the Caster)',

    # 正文里的 .flow 流程条
    '基准站': 'Base station',
    '坐标已知 · 固定不动': 'position known · never moves',
    '观测 → 算改正数': 'observe → compute corrections',
    '数据链路': 'Data link',
    '电台 / 4G / NTRIP': 'radio / 4G / NTRIP',
    'RTCM 3.x 二进制流': 'RTCM 3.x binary stream',
    '流动站': 'Rover',
    '接收改正数': 'receives corrections',
    '解算 → 固定解': 'solve → fixed solution',
    '基站侧': 'base side',
    '把 RTCM 推上去': 'pushes RTCM up',
    '中心分发': 'central fan-out',
    '鉴权 + 一对多': 'auth + one-to-many',
    '流动站/手簿': 'rover / controller',
    '按挂载点拉流': 'pulls by mountpoint',
}


def main():
    data = json.load(open(PATH, encoding='utf-8'))
    data['extras'] = EXTRAS
    json.dump(data, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f'[ok] 写入 {len(EXTRAS)} 条补充译文')


if __name__ == '__main__':
    main()
