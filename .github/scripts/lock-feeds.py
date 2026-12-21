"""Resolve upstream feed refs once for both 360 T7 images."""
import re
import subprocess
import sys
from pathlib import Path

seen = set()
for line in Path(sys.argv[1]).read_text().splitlines():
    line = line.partition('#')[0].strip()
    if not line:
        continue
    kind, name, source = line.split()
    if kind not in ('src-git', 'src-git-full') or name in seen:
        raise SystemExit(f'Unexpected or duplicate feed: {line}')
    seen.add(name)
    url, _, sha = source.partition('^')
    url, _, branch = url.partition(';')
    if not sha:
        ref = f'refs/heads/{branch}' if branch else 'HEAD'
        sha = subprocess.check_output(
            ['git', 'ls-remote', '--exit-code', url, ref], text=True
        ).split()[0]
    if not re.fullmatch('[0-9a-f]{40}', sha):
        raise SystemExit(f'Invalid revision for {name}: {sha}')
    print(f'{kind} {name} {url}^{sha}')

if not {'nikki', 'packages', 'luci'} <= seen:
    raise SystemExit('Missing Nikki, packages or LuCI feed')
