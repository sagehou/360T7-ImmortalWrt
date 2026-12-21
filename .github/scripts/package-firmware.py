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
required = {'luci-app-nikki', 'nikki', 'mihomo-meta', 'zram-swap'}
extra = {'luci-app-passwall', 'luci-app-openclash', 'xray-core', 'sing-box'}
if variant == 'full':
    required |= extra
elif packages & (extra | {'luci-app-passwall2', 'smartdns', 'hysteria', 'zerotier', 'cloudflared'}):
    raise SystemExit('Unexpected Lite package in manifest')
if required - packages:
    raise SystemExit(f'Missing packages: {sorted(required - packages)}')

out = Path('dist')
out.mkdir()
names = {}
for path in sorted(root.iterdir()):
    if not path.is_file() or path.name.startswith('sha256sums'):
        continue
    name = (f'{path.stem}-{variant}-{stamp}.bin' if path.suffix == '.bin'
            else f'{variant}-{path.name}')
    names[path.name] = name
    (out / name).write_bytes(path.read_bytes())

profiles = out / f'{variant}-profiles.json'
if profiles.exists():
    data = json.loads(profiles.read_text())
    for profile in data.get('profiles', {}).values():
        for image in profile.get('images', []):
            image['name'] = names[image['name']]
    profiles.write_text(json.dumps(data, indent=2) + '\n')

lines = [f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n'
         for p in sorted(out.iterdir())]
(out / f'{variant}-sha256sums').write_text(''.join(lines))
