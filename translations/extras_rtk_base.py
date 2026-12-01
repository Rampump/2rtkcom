"""rtk-base 的补充词典：SVG 示意图文字、chip 标签、代码块标题与 ASCII 接线图。"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'translations', 'rtk-base.json')

EXTRAS = {
    # 导语 chips
    '在家搭站 · 四步上手': 'Home base station · four steps',
    '512 MB 内存够用': '512 MB RAM is enough',
    '3 张实物图 + 6 张界面图': '3 hardware photos + 6 UI screenshots',

    # 架构示意图
    '│  室外天线   │': '│  Antenna    │',
    '室外天线': 'Antenna',
    '窗外 / 楼顶': 'outdoors   ',
    '要看见天空': 'needs sky view',
    'RTK 模块': 'RTK module',
    'USB 串口': 'USB serial',
    '吐 RTCM 3': 'emits RTCM 3',
    'Armbian 盒子': 'Armbian box',
    '跑 2RTK Server': 'runs 2RTK Server',
    '功耗 3～5 W': '3–5 W draw',
    '你的 Caster': 'your Caster',
    '云端 / 本地': 'cloud / local',
    '或电台': 'or radio',
    '流动站': 'rover',
    '手簿 / 无人机': 'controller / drone',
    '农机 / 测量杆': 'machine / pole',

    # 四步流程图
    '① 备料': '① Parts',
    '盒子 + 模块': 'box + module',
    '+ USB 线 + 天线': '+ USB cable + antenna',
    '② 接线': '② Wiring',
    '串起来加电': 'connect and power',
    '天线放出室外': 'antenna outdoors',
    '③ 装程序': '③ Install',
    '盒子上': 'on the box',
    '一条命令': 'one command',
    '④ 网页配置': '④ Web config',
    '串口 + Caster': 'serial + Caster',
    '保存重启': 'save & restart',
    '出数据': 'data out',
    '状态页看到': 'status page',
    'RTCM 在推': 'RTCM flowing',

    # ASCII 接线图（按显示宽度等价替换，保持对齐）
    '接线顺序（模块自带 USB 口）': 'Wiring order (module with its own USB port)',
    'USB 数据线': 'USB cable',
    'Armbian 盒': 'Armbian  ',
    'GNSS 模块': 'GNSS unit',

    # 代码块标题与注释
    'shell · 一键安装（GitCode 优先，失败回退 GitHub）':
        'shell · one-command install (GitCode first, GitHub fallback)',
    'shell · 看服务状态': 'shell · check service status',
    'shell · 环境自检': 'shell · environment self-check',
    'Reference · 后半篇': 'Reference · later chapters',
    '# 应该是 aarch64 或 armv7l': '# should be aarch64 or armv7l',
    '# 3.8 以上': '# 3.8 or newer',
    '# 至少留 2 GB 空余': '# keep at least 2 GB free',
    '# 512 MB 也能跑，1 GB 更稳': '# 512 MB runs it, 1 GB is safer',

    # 标定流程图
    '① 切流动站': '① Switch to rover',
    '模块当 Rover': 'module as Rover',
    '准备吃差分': 'ready for corrections',
    '② 连 CORS': '② Connect CORS',
    '登录 NTRIP': 'log into NTRIP',
    '订阅挂载点': 'subscribe mountpoint',
    '③ 等固定解': '③ Wait for a fix',
    '单点解': 'single fix',
    '收敛到 Fixed': 'converge to Fixed',
    '④ 测坐标': '④ Survey',
    'Fixed 下平均': 'average under Fixed',
    '厘米级点位': 'centimetre point',
    '⑤ 写回切 Base': '⑤ Write back, switch Base',
    '坐标写进模块': 'coordinate into module',
    '开始发 RTCM': 'RTCM starts flowing',
}


def main():
    data = json.load(open(PATH, encoding='utf-8'))
    data['extras'] = EXTRAS
    json.dump(data, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f'[ok] rtk-base 补充译文 {len(EXTRAS)} 条')


if __name__ == '__main__':
    main()

