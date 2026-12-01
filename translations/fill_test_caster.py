"""test-caster 的英文译文。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'translations', 'test-caster.json')

TITLE = 'Free NTRIP Caster test server: self-service mountpoints, 2rtk.net:2101 | 2RTK'
DESC = ('A free NTRIP Caster test server run by 2RTK, for verifying RTK base station pushing and rover '
        'pulling. No application needed: add your own username and mountpoint in the web admin (add-only, '
        'no edit or delete). Push with 2RTK_NTRIPserver by filling in the Caster address. Includes '
        'connection parameters, registration steps, self-check commands and a troubleshooting table. '
        'Testing only, not for production.')

EN = {
 '000_54a29b75': 'NTRIP Caster test server',
 '001_ea549b98': 'This is an NTRIP Caster I run myself, using the <a href="/caster/">open-source project described on this page</a>, opened up as a public test environment. Before you go live, use it to verify the two most critical links: whether your base station can push, and whether your rover can pull. No server to buy, no domain to configure.',
 '002_df1fee2e': '<strong>No application needed.</strong> The admin page is open to anyone — <strong>you add the username and mountpoint yourself</strong>.',
 '003_76fa699f': '<a class="cta" href="http://2rtk.net:5757/" target="_blank" rel="noopener"> <span class="cta-arrow">→</span> Open the admin, add your account and mountpoint </a>',
 '004_d32ed8fa': '<b>This is a test environment — do not use it in production.</b> The server <strong>wipes the database and resets to the initial program from time to time</strong>, so accounts and mountpoints you add may vanish without notice. No availability guarantee, no data retention. Do not run work that is producing real results on it.',
 '005_6ecc2fb4': 'How to use it: register yourself',
 '006_e9c4e43e': 'There is no application process and no email to send. Open the admin, <strong>add a username and a mountpoint yourself</strong>, and you can push immediately.',
 '007_8c7f9c16': 'Admin page',
 '008_e006d7c6': 'Anyone can open it and add mountpoints and users. The default login is pre-set on the server.',
 '009_ed0d50b4': 'What you can do',
 '010_50d4eb3f': 'What you cannot do',
 '011_de2ac96a': 'Add a username (account)',
 '012_e8246d3d': 'Modify an existing username',
 '013_8725b147': 'Add a mountpoint',
 '014_9d2fd79e': 'Modify an existing mountpoint',
 '015_d8685570': 'Push and pull with the account you added',
 '016_a464f1f7': 'Delete any account or mountpoint',
 '017_ae5eeaa5': 'The admin is deliberately <strong>add-only: no edit, no delete</strong>. If you get something wrong, just add a new one under a different name — the old one disappears at the next reset. That also guarantees nobody can accidentally change someone else’s mountpoint.',
 '018_363362e3': '<b>Cannot reach the server?</b> Most likely this test machine has been suspended for unpaid billing. Email <a href="mailto:i@jia.im">i@jia.im</a> and I will top it up when I see it. I pay for this machine out of my own pocket, so it is not guaranteed to stay online.',
 '019_6e2b96af': 'Connection parameters',
 '020_07d35c54': 'Caster address',
 '021_cd6c91d7': '<code>2rtk.net</code> (use this host for both push and pull; the port is entered separately as 2101)',
 '022_a7fda69a': 'NTRIP port',
 '023_5ab8ce3c': '2101 (both push and pull)',
 '024_2487f7e5': 'Web admin port',
 '025_42885052': '<a href="http://2rtk.net:5757/" target="_blank" rel="noopener">2rtk.net:5757</a> (self-service registration)',
 '026_b0c43167': 'Protocol',
 '027_05d24a95': 'NTRIP 2.0 (accepts NTRIP 1.0 source pushes)',
 '028_8517da78': 'Mountpoint',
 '029_80c8f855': 'Add your own, e.g. TEST01',
 '030_7e7cb84c': 'Username / password',
 '031_4f538206': 'Add your own; the default login is shown in the admin',
 '032_82734e48': 'Data retention',
 '033_8f316070': 'Not stored; forwarded in real time only',
 '034_d42da9e2': 'Service status',
 '035_76ecd0c2': '<span class="tag tag-ok">Running</span> database reset periodically',
 '036_6b70e561': 'This test Caster was installed on an ordinary cloud server following the <a href="/caster/">Caster setup guide</a>, so the UI, ports and default account you see in the screenshots and the guide are exactly the same. Get it working here first, then copy the same settings onto your own machine.',
 '037_162668b6': '<b>Read this first:</b> accounts and mountpoints are <strong>yours to add and yours to look after</strong>. Put your own identifier in the name (e.g. <code>WENQI01</code>) rather than taking something generic like <code>TEST</code> or <code>RTK</code> — it keeps things clear for others and easier for you to find.',
 '038_2d31d13c': 'What it helps you verify',
 '039_f828593f': 'Push path',
 '040_4db9cc1d': 'Whether the receiver’s NTRIP Server settings are right, whether the credentials are mistyped, and whether the network can reach the public internet.',
 '041_d442fdd1': 'Message completeness',
 '042_13298ceb': 'Whether 1005 and the MSM observations are actually being sent, at the right interval, and whether the rover can fix on them.',
 '043_0e284fca': 'Pull configuration',
 '044_813ec23d': 'How to fill in address, port and mountpoint in a controller, an app or RTKLIB — get it working on the desk before going to the site.',
 '045_e2cece67': 'Network quality',
 '046_4a7c4273': 'Uplink stability from your base to the internet, and the 4G latency and packet loss between the test point and the field.',
 '047_745f2e4c': '<b>Once verified, move it onto your own machine.</b> This one is only good for confirming “does it work end to end”, not for leaving running. For commercial or long-term use, build your own Caster — see <a href="/caster/">NTRIP Caster setup</a>.',
 '048_2232e264': 'Step 1: push your base station stream up',
 '049_6bedfaa0': 'The least painful way to push is <a href="/rtk-base/">2RTK_NTRIPserver</a> — the same program you installed on the box when building the base station. It handles the serial port, RTCM messages and reconnection for you; all you do is <strong>enter this test Caster’s address and your account</strong> on its settings page.',
 '050_68f1415c': 'Push with 2RTK_NTRIPserver (recommended)',
 '051_53cc1baa': 'Open the box’s web UI at <code>http://box-ip:5757</code>, log in, go to <strong>Settings</strong>, scroll to the <em>NTRIP Caster Upload</em> block and fill it in as below:',
 '052_77a49f2c': 'Field',
 '053_bf97ccb0': 'What to enter',
 '054_67d2d797': 'Address',
 '055_6cbb7335': 'Port',
 '056_8517da78': 'Mountpoint',
 '057_8b43fb04': 'The name you added in the admin, <b>case-sensitive</b>',
 '058_7e7cb84c': 'Username / password',
 '059_7f344503': 'The account you added in the admin',
 '060_f3010581': 'Upload interval',
 '061_02e32621': 'The default is fine; leave it alone',
 '062_a1bd8f00': '<b>This block is switched off by default.</b> After filling it in, turn the switch on, scroll to the bottom and save — the service restarts once. With the switch off, no amount of correct addressing will push anything. This is the step people miss most often.',
 '063_1ba20eba': 'After saving, go back to the status page (<code>/</code>). Within 10–20 seconds you should see the satellite count climbing, the RTCM output area scrolling messages, and the Caster row turning connected. All three, then move on.',
 '064_1dc2ea74': 'If the box does not have the program installed yet, or you are unsure about the serial port and baud rate, go straight to <a href="/rtk-base/#step4">Base setup → Step 4: open the web UI, configure serial and Caster</a> — it has screenshots for everything from scanning ports to filling in the Caster row.',
 '065_04f99a12': 'Use the receiver’s built-in push (when you have no box)',
 '066_0fb80471': 'Survey-grade receivers usually have an NTRIP Server built in. On its “NTRIP push” page, enter the same items:',
 '067_77a49f2c': 'Field',
 '068_321b9558': 'Value',
 '069_d61e5ded': 'Server / Caster',
 '070_6cbb7335': 'Port',
 '071_aa20eb75': 'Mountpoint',
 '072_8b43fb04': 'The name you added in the admin, <b>case-sensitive</b>',
 '073_7e7cb84c': 'Username / password',
 '074_7f344503': 'The account you added in the admin',
 '075_44f68d95': 'Data format',
 '076_f4c2085f': 'Auto reconnect',
 '077_65fc81e1': 'On',
 '078_556dc1e2': 'Forward manually with RTKLIB (temporary check)',
 '079_2262c63b': 'If you only have a laptop and want a quick check of whether the link works, forward the serial port directly with <code>str2str</code>:',
 '080_df31cf86': 'This stops as soon as you close the terminal, so it is only good for a temporary check. For long runs use 2RTK_NTRIPserver, which has auto reconnect and a status page.',
 '081_0f1caddd': 'Step 2: read the sourcetable, confirm the stream is listed',
 '082_fe3926d5': 'A Caster’s sourcetable is the list of streams it currently holds. Open it in a browser, or with curl:',
 '083_3d41f24a': 'If you can see a line like <code>STR;your-mountpoint;…</code>, the Caster has received and registered your stream. If not, check in this order:',
 '084_09b6aa61': 'Whether the receiver reports “connected / sending”.',
 '085_89f20fb1': 'Whether the mountpoint name matches exactly what you added in the admin (case, stray spaces).',
 '086_fb8a09ba': 'Whether a space got pasted into the username or password.',
 '087_0ee844da': 'Whether the base station’s network can reach port 2101 on the internet (some corporate networks block non-standard ports).',
 '088_a347d528': 'Step 3: pull the stream and inspect the messages',
 '089_75e18d4d': 'Saving the stream to a file with RTKLIB’s <code>str2str</code> is the most direct way to inspect messages — you can see whether observation data is really there and whether the interval is steady:',
 '090_4db83b98': 'An easier read is <strong>RTKLIB’s strsvr</strong> GUI: set Input to NTRIP Client, fill in the parameters, and the panel below shows received bytes, message types and satellite count in real time. If you see 1005 plus the MSM sets for each constellation scrolling past, the data is healthy.',
 '091_c2eb8ca9': 'Step 4: connect a rover and check the fix',
 '092_2667b953': 'Create a new NTRIP profile in your controller or phone app:',
 '093_77a49f2c': 'Field',
 '094_321b9558': 'Value',
 '095_7efaed61': 'Your mountpoint',
 '096_15d95032': 'The account you added',
 '097_bc7e87fe': 'Antenna height',
 '098_2c84c6c8': 'Enter your actual pole height',
 '099_9a57d648': 'Once connected, watch the solution state: the step from <span class="tag tag-warn">Float</span> to <span class="tag tag-ok">Fixed</span> usually takes 5–30 seconds. If it is still Float after 3 minutes, confirm the baseline and messages first, then read the table below.',
 '100_6a14cd9a': 'Symptom',
 '101_99c1f836': 'What it almost certainly means',
 '102_40e1f3d4': 'Always Single',
 '103_3082b430': 'Not connected to the Caster, or wrong mountpoint / account',
 '104_3fa931f9': 'Connected but zero bytes',
 '105_74449892': 'The mountpoint exists but nothing is pushing to it',
 '106_cb4181da': 'Always Float',
 '107_22ac589a': 'Missing 1005, missing observations for that constellation, or the baseline is too long',
 '108_537203f1': 'Fixed but the position jumps',
 '109_a40caab1': 'Inaccurate base coordinates / antenna wobble / multipath',
 '110_eb86accd': 'Drops every minute',
 '111_21e45b10': 'Unstable 4G at the base, or auto reconnect is off',
 '112_d7ea9629': 'Common clients',
 '113_a72ef18d': 'Tool',
 '114_e4b9d694': 'Platform',
 '115_7c49c8f2': 'Use',
 '116_86111812': 'The most reliable diagnostic tool; shows message detail',
 '117_3e160a08': 'Forwards an NTRIP stream to a serial port for a receiver',
 '118_9475bebc': 'Phone connected over Bluetooth to a receiver for RTK; quick field verification',
 '119_76918bc6': 'The receiver’s own web UI',
 '120_88d650dd': 'Browser',
 '121_4b4fe0d2': 'Survey-grade devices usually have an NTRIP client built in — least effort',
 '122_b50ca6ad': 'Terms of use',
 '123_bb5eb841': '<strong>Functional testing only</strong>: verifying links, messages and client configuration. Not for production.',
 '124_47961b28': '<strong>Add your own account and mountpoint</strong>: the admin is add-only, no edit or delete. If you get it wrong, add another under a new name — no need to ask anyone.',
 '125_084acae0': '<strong>The database is wiped periodically</strong>: all accounts and mountpoints can be reset to the initial state at any time, and <strong>data is not preserved</strong>. Do not run important work on it.',
 '126_ab6202ee': '<strong>The server may be suspended</strong>: I pay for this machine personally, and it stops when the bill is unpaid. If you cannot connect, that is likely why — a short email is enough.',
 '127_166b2c95': '<strong>No availability guarantee</strong>: it may restart, rate-limit or shut down at any time. Do not use it for work that depends on continuity.',
 '128_41a27088': '<strong>No data retention</strong>: streams are forwarded and gone — not stored, not analysed, not resold.',
 '129_e5b7fc45': '<strong>No abuse</strong>: do not use it for large-scale relaying, load testing, or providing a commercial service to others.',
 '130_c5fef6f0': '<strong>Coordinates are your responsibility</strong>: the accuracy and correctness of test data depend entirely on your own base station.',
 '131_b9e11e47': '<b>Want your station to appear on the map?</b> As soon as you set up a base station on 2rtk.net it shows up in the 2RTK source of the <a href="/">base station map</a>, synced every 6 hours. No extra application needed.',
 '132_248d5cd9': 'Moving this to your own environment',
 '133_640f5694': 'Once it all works, move the same configuration onto your own Caster — only the address and password change.',
 '134_fee9c90b': '<a href="/rtk-base/">→ RTK base station setup</a> &nbsp;·&nbsp; <a href="/caster/">→ NTRIP Caster setup</a>',
}


def main():
    data = json.load(open(PATH, encoding='utf-8'))
    data['title_en'] = TITLE
    data['desc_en'] = DESC
    hits = 0
    for k, v in data['blocks'].items():
        if k in EN:
            v['en'] = EN[k]
            hits += 1
    json.dump(data, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f'[ok] test-caster 回填 {hits}/{len(data["blocks"])} 块')


if __name__ == '__main__':
    main()
