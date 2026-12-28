// Generate release notes from the exact inputs and installed packages.
const fs = require('node:fs')
const crypto = require('node:crypto')
const read = path => fs.readFileSync(path, 'utf8')
const lock = read('feeds.lock')
const digest = crypto.createHash('sha256').update(process.env.UPSTREAM + '\n' + lock).digest('hex')
const marker = '<!-- 360t7-inputs:' + digest + ' -->'

function packages(variant) {
  const result = new Map()
  for (const line of read('dist/' + variant + '/packages.manifest').trim().split(/\r?\n/)) {
    if (!line.trim()) continue
    const fields = line.trim().split(/\s+/)
    const version = fields[1] === '-' ? fields[2] : fields[1]
    if (!version) throw Error('Invalid package entry: ' + line)
    result.set(fields[0], version)
  }
  return result
}

function describe() {
  const full = packages('full')
  const lite = packages('lite')
  const cores = new Set(('nikki mihomo-meta xray-core sing-box hysteria cloudflared smartdns zerotier nlbwmon etherwake ttyd upnpd miniupnpd miniupnpd-nftables chinadns-ng dns2socks geoview haproxy ipt2socks microsocks netbird zram-swap').split(' '))
  console.log('\n### 插件与核心版本\n')
  console.log('— 表示该镜像未预装。完整软件包版本见构建资料包中的 packages.manifest。\n')
  console.log('| 软件包 | Full | Lite V2 |\n| --- | --- | --- |')
  for (const name of [...new Set([...full.keys(), ...lite.keys()])].sort()) {
    if (!/^luci-(app|theme|proto)-/.test(name) && !cores.has(name)) continue
    console.log('| `' + name + '` | ' + (full.get(name) || '—') + ' | ' + (lite.get(name) || '—') + ' |')
  }
  console.log('\n### Feed 源码版本\n')
  for (const line of lock.trim().split('\n')) {
    const [, name, source] = line.split(/\s+/)
    const [url, sha] = source.split('^')
    const repo = url.replace(/\.git$/, '')
    const ref = repo.startsWith('https://github.com/') ? '[' + sha.slice(0, 12) + '](' + repo + '/commit/' + sha + ')' : '`' + sha + '`'
    console.log('- ' + name + ' · ' + repo + ' · ' + ref)
  }
  console.log('\n' + marker)
}

if (process.argv[2] === 'check') {
  const latest = JSON.parse(read('latest.json'))
  console.log('changed=' + !String(latest.body || '').includes(marker))
} else {
  describe()
}
