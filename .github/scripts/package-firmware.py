"""Stage uniquely named assets and regenerate their checksums."""
import hashlib
import json
import sys
from pathlib import Path

root, variant, stamp = sys.argv[1:]
root = Path(root)
if variant not in ('full', 'lite') or not list(root.glob('*360t7*sysupgrade*.bin')):
    raise SystemExit('Expected a 360 T7 sysupgrade image')
manifest, = root.glob('*.manifest')
packages = {line.split()[0] for line in manifest.read_text().splitlines() if line.strip()}
required = {'luci-app-nikki', 'nikki', 'mihomo-meta', 'zram-swap',
            'luci-app-wol', 'etherwake', 'luci-i18n-wol-zh-cn'}
extra = {'luci-app-passwall', 'luci-app-openclash', 'xray-core', 'sing-box'}
if variant == 'full':
    required |= extra
else:
    required.update({
        'luci-app-zerotier', 'zerotier', 'luci-app-nlbwmon', 'nlbwmon',
        'luci-app-autoreboot', 'luci-app-ramfree',
        'luci-app-ttyd', 'luci-app-turboacc-mtk', 'luci-app-mtwifi-cfg',
        'kmod-mediatek_hnat', 'kmod-mt_wifi', 'kmod-warp', 'mtk-smp',
        'kmod-nft-tproxy', 'kmod-nft-socket', 'kmod-tun', 'firewall4',
    })
    forbidden = extra | {'luci-app-passwall2', 'smartdns', 'hysteria',
                         'netbird', 'luci-app-netbird', 'cloudflared', 'mihomo-alpha'}
    if packages & forbidden:
        raise SystemExit(f'Unexpected Lite packages: {sorted(packages & forbidden)}')
if required - packages:
    raise SystemExit(f'Missing packages: {sorted(required - packages)}')

out = Path('dist') / variant
out.mkdir(parents=True)
image, = root.glob('*360t7*sysupgrade*.bin')
name = f'360T7-{variant}-{stamp}-sysupgrade.bin'
data = json.loads((root / 'profiles.json').read_text())
entry, = (item for profile in data['profiles'].values()
          for item in profile['images'] if item['name'] == image.name)
if entry['sha256'] != hashlib.sha256(image.read_bytes()).hexdigest():
    raise SystemExit('Image checksum differs from profiles.json')
entry['name'] = name
(out / name).write_bytes(image.read_bytes())
(out / 'profiles.json').write_text(json.dumps(data, indent=2) + '\n')
(out / 'packages.manifest').write_bytes(manifest.read_bytes())
for field in ('config', 'feeds', 'version'):
    path = root / f'{field}.buildinfo'
    (out / path.name).write_bytes(path.read_bytes())

lines = [f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n'
         for p in sorted(out.iterdir())]
(out / 'SHA256SUMS').write_text(''.join(lines))
