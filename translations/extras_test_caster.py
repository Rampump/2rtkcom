"""test-caster 的补充词典：chip 标签、代码块标题、命令里的占位符与中文注释。"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'translations', 'test-caster.json')

EXTRAS = {
    # hero chips
    '免费测试服务': 'Free test service',
    '自助注册 · 无需申请': 'Self-service · no application',
    '仅限测试': 'Testing only',

    # 代码块标题
    'shell · 串口推到测试 Caster': 'shell · push a serial port to the test Caster',
    'shell · 拉取源表并筛选自己的挂载点': 'shell · fetch the sourcetable and filter your mountpoint',
    'shell · 拉 60 秒存成 RTCM 文件': 'shell · pull 60 seconds into an RTCM file',

    # 命令中的占位符
    '你的挂载点': 'YOURMOUNT',
    '用户名': 'USER',
    '密码': 'PASS',

    # 命令里的中文注释
    '# 整张源表': '# whole sourcetable',
    '# 只看你的挂载点（把 MOUNT 换成实际名字）': '# only your mountpoint (replace MOUNT with its actual name)',
    '# 拉 60 秒，存成 rtcm3 文件': '# pull for 60 s and save as an rtcm3 file',
    '# 用 RTKLIB 的 rtkconv 转成 RINEX 看观测值': '# convert to RINEX with RTKLIB rtkconv to inspect the observations',
}


def main():
    data = json.load(open(PATH, encoding='utf-8'))
    data['extras'] = EXTRAS
    json.dump(data, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f'[ok] test-caster 补充译文 {len(EXTRAS)} 条')


if __name__ == '__main__':
    main()
