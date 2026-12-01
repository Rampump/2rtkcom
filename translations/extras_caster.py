"""caster 的补充词典：SVG 图内文字、代码块标题、命令里的中文注释。"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'translations', 'caster.json')

EXTRAS = {
    # 导语区的小标签
    '服务端教程': 'Server guide',
    '不想自建，点此去使用测试服务器': 'No self-hosting? Use the test server instead',

    # 架构示意图
    'Server（源）': 'Server (source)',
    '基站侧，主动推': 'base side, pushes',
    '占用 1 个上行连接': 'uses 1 uplink',
    'Caster（中枢）': 'Caster (hub)',
    '收 1 份，发 N 份': 'receives 1, sends N',
    '鉴权 + 源表': 'auth + sourcetable',
    'Client（流动站）': 'Client (rover)',
    '主动拉': 'pulls',
    '按挂载点选流': 'picks a stream by mountpoint',

    # 代码块标题
    'shell · 国内服务器（GitCode）': 'shell · server in mainland China (GitCode)',
    'shell · 海外服务器（GitHub）': 'shell · overseas server (GitHub)',
    'shell · Docker 快速试跑': 'shell · quick Docker trial',
    'shell · 带持久化': 'shell · with persistence',
    'shell · 源码运行': 'shell · run from source',
    'shell · 自检': 'shell · self-check',
    'shell · 中继测试': 'shell · relay test',

    # 命令里的中文注释
    '# 国内（腾讯云镜像，免登录）': '# mainland China (Tencent Cloud mirror, no login)',
    '# 海外（Docker Hub）': '# overseas (Docker Hub)',
    '# 先把配置模板抠出来': '# first extract the config template',
    '# 然后改掉里面的 admin 密码': '# then change the admin password inside it',
    '# 服务在跑没': '# is the service running',
    '# 两个端口有没有在听': '# are both ports listening',
    '# 期望 {"status":"ok","version":"2.3.4",...}': '# expected {"status":"ok","version":"2.3.4",...}',
    '# 从公共源拉一路，转推到自己的 Caster': '# pull one public stream and relay it into your own Caster',
    'shell · 读源表': 'shell · read the sourcetable',
    'http://你的域名:2101/': 'http://YOUR-DOMAIN:2101/',
    'SOURCETABLE 的实际返回（未在线挂载点不会出现）':
        'An actual SOURCETABLE response (offline mountpoints do not appear)',
    'shell · 升级': 'shell · upgrade',
    '# 当初 clone 的目录': '# the directory you originally cloned into',
    '# 先把 update.sh 自己更新到最新': '# first bring update.sh itself up to date',
    'shell · 强制更新 / 指定源': 'shell · force update / pick the source',
    '# 不比版本，直接更': '# skip the version check, update directly',
    '# 源码模式走 GitHub': '# source mode via GitHub',
    '# 源码模式走 GitCode': '# source mode via GitCode',
    '# Docker 模式走腾讯云镜像': '# Docker mode via the Tencent Cloud mirror',
    'shell · 没有源码目录': 'shell · no source directory',
    '你的域名': 'YOUR-DOMAIN',
    '挂载点密码': 'MOUNTPOINT_PASSWORD',
}


def main():
    data = json.load(open(PATH, encoding='utf-8'))
    data['extras'] = EXTRAS
    json.dump(data, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f'[ok] caster 补充译文 {len(EXTRAS)} 条')


if __name__ == '__main__':
    main()

