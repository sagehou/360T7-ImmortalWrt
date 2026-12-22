## OpenWrt firmware for 360T7

Auto build OpenWrt firmware for 360T7 via GitHub Actions

[![GitHub release (latest by date)](https://img.shields.io/github/v/release/sagehou/360T7-ImmortalWrt?style=for-the-badge&label=Download)](https://github.com/sagehou/360T7-ImmortalWrt/releases/latest)

| Default ip | Default user | Default password |
| --- | --- | --- | 
| 192.168.233.1 | root | - |

Change Repo to [immortalwrt-mt798x-24.10](https://github.com/padavanonly/immortalwrt-mt798x-6.6)
BRANCH: openwrt-24.10-6.6

## 双版本构建

同一次运行锁定上游提交和 Git feeds，然后并行构建。Full 使用原版 `360t7.config`，Lite 使用 `360t7-lite.config` 和专用的 `lite/files`。更新两份配置时请注意保留必要的硬件选项。

Release 中选择 `360T7-full-YYYYMMDD-rNNN-sysupgrade.bin` 或 `360T7-lite-YYYYMMDD-rNNN-sysupgrade.bin`。同目录下载 SHA256SUMS 后执行 `sha256sum --ignore-missing -c SHA256SUMS` 并确认所选文件通过。构建资料包内的 full/ 和 lite/ 分别保存 packages.manifest、profiles.json、三份 buildinfo 和校验文件。完整 bin 目录保留在 Actions 的 bin-full 和 bin-lite 中。

## 360 T7 Lite V2（256 MB）

- 代理只选 Nikki + Mihomo Meta。保留 MTK 无线、HNAT、TurboACC 和原管理地址。默认不启动代理，不写入订阅或节点。
- 首次配置时设置 128 MiB ZRAM 和 Mihomo 的 `GOMEMLIMIT=83886080`（80 MiB）。Nikki 面板只接受整数，单位为字节。保留配置升级时将旧默认值 `80MiB` 转为 `83886080`，其他已有内存限制和 ZRAM 容量保持不变。压缩算法沿用固件默认值。软限制可能增加 GC 开销，不能保证进程常驻内存低于 80 MiB。
- 使用原始 Nikki 配置时关闭 Fake-IP 映射持久化。建议使用规则模式、Fake-IP、按需加载 MRS 规则，关闭不需要的嗅探。保留 dnsmasq 处理局域网解析，避免再串联其他 DNS 服务。
- 保留 ZeroTier、nlbwmon 按设备统计、WOL、定时重启、手动释放内存、网页终端与自定义命令。新安装时 ZeroTier、定时重启、ttyd 和 UPnP 默认关闭。nlbwmon 使用上游默认存储，重启可能丢失历史，硬件转发可能影响计数。
- Lite 不包含 NetBird、PassWall、OpenClash、Xray、Sing-box、SmartDNS、Cloudflared 或 EQoS。保留 TurboACC 所需依赖，移除非必要 USB 存储、自动挂载和部分 iptables 扩展。

### 构建和迁移

在 Actions 手动运行 Build OpenWrt，默认发布双版本，取消 publish 则只生成构建产物。向 main 推送带 `[release-both]` 的提交会触发双版本构建发布，普通推送不编译。自动上游更新仍走 repository_dispatch。历史清理仅限 main。构建会在 `make defconfig` 后检查包选择。刷机前核对 manifest 和设备型号。

先备份配置和原固件。若依赖 ZeroTier 或 Cloudflared 远程管理，请先准备本地访问。保留配置升级前，移除指向旧代理或 SmartDNS 的 DNS 转发和自定义防火墙规则。升级后检查上网和本地域名，再导入兼容的 Mihomo 配置并启用 Nikki。不要同时启用多个 DNS 劫持入口。

重启后可用以下命令检查。启用代理后再检查 Mihomo，并在大规则更新时观察可用内存与 OOM 日志。

```sh
free -m
cat /proc/swaps
sysctl vm.swappiness vm.page-cluster
uci -q get nikki.procd.env_go_mem_limit
for pid in $(pidof mihomo); do
    tr '\0' '\n' < "/proc/$pid/environ" | grep '^GOMEMLIMIT='
    grep -E 'VmRSS|VmHWM|VmSwap' "/proc/$pid/status"
done
logread | grep -iE 'oom-kill|out of memory|killed process' | tail
```
