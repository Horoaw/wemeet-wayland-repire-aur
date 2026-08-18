# wemeet-wayland-repair

腾讯会议 Linux `3.26.10.401` 在 Hyprland/wlr 环境下的屏幕共享修复包。

本项目针对以下现象：点击“共享屏幕”后可以选择显示器，但随后没有开始共享；
`xdg-desktop-portal` 日志中能看到 `SelectSources`，却没有有效的 `Start` 和
PipeWire 视频流。

> [!WARNING]
> 二进制补丁目前只支持腾讯会议 `3.26.10.401` x86_64。脚本会逐字节校验目标
> 文件；遇到新版本、未知版本或部分修改过的文件会直接退出，不会盲目写入。

## 修复内容

修复由三部分组成：

1. 只应用 `libscreen_share_module.so` 的 **Hunk 0**，将 `Start` 移到
   `SelectSources` 完成回调之后，修复 DBus 异步调用竞态。
2. 在 Hyprland 的 portal 配置中，仅将 `ScreenCast` 路由给
   `xdg-desktop-portal-wlr`；截图继续使用 Hyprland，文件选择使用 GTK。
3. 为腾讯会议共享控制条写入 Hyprland 窗口规则：精确匹配 class/title 均为
   `wemeetapp` 的小浮栏，将它固定并移动到当前显示器上方中央，保证“结束共享”
   按钮可用。规则由 Hyprland 自身执行，没有常驻守护进程。

本项目**不会**应用颜色转换 Hunk 1a/1b，也**不会**加载 `libhook.so`。部分后端
在应用颜色补丁后会出现白屏或颜色错误，因此这里保留 Wemeet 原始颜色格式。

系统 `/opt/wemeet` 不会被修改。补丁后的库保存在：

```text
${XDG_DATA_HOME:-$HOME/.local/share}/wemeet-wayland-repair/
```

启动时通过 Bubblewrap `--ro-bind` 覆盖映射到 Wemeet 沙箱内。Wemeet 更新后，
补丁器会重新校验系统库；不兼容时会拒绝启动并提示，而不是损坏安装。

## 适用环境

- Arch Linux 或 Arch 系发行版
- Hyprland Wayland 会话
- x86_64
- AUR `wemeet-bin` 版本 `3.26.10.401`
- NVIDIA 独显/独显直连可用；启动器会在 Mesa EGL vendor 文件存在时，仅为
  Wemeet 设置 `__EGL_VENDOR_LIBRARY_FILENAMES`

## 安装

克隆后运行：

```bash
git clone https://github.com/Horoaw/wemeet-wayland-repire-aur.git
cd wemeet-wayland-repire-aur
./install.sh
```

`install.sh` 使用 `paru -Bi` 构建并安装本地 PKGBUILD，然后运行用户级 portal
设置程序。安装依赖和包时会要求输入管理员密码。

也可以手动执行：

```bash
paru -Bi .
wemeet-wayland-repair-setup
```

配置完成后，从应用菜单启动：

```text
腾讯会议
```

设置程序使用同一个 `wemeetapp.desktop` ID 覆盖原入口，所以应用菜单中只显示一个
腾讯会议；它会启动修复命令，而不是普通的 `/usr/bin/wemeet`。

## 状态检查

```bash
wemeet-wayland-repair-setup --status
systemctl --user status xdg-desktop-portal xdg-desktop-portal-wlr
```

预期 portal 配置为：

```ini
[preferred]
default=hyprland
org.freedesktop.impl.portal.ScreenCast=wlr
org.freedesktop.impl.portal.Screenshot=hyprland
org.freedesktop.impl.portal.FileChooser=gtk
```

测试共享时查看日志：

```bash
journalctl --user -f \
  -u xdg-desktop-portal \
  -u xdg-desktop-portal-wlr
```

检查 Wemeet 是否使用了修复启动器：

```bash
ps -eo pid,args | grep '[w]emeet-wayland-repair'
```

## 卸载与回滚

```bash
./uninstall.sh
```

卸载脚本会：

- 恢复安装前的 `~/.config/xdg-desktop-portal/hyprland-portals.conf`；
- 恢复安装前的 `~/.local/share/applications/wemeetapp.desktop`；
- 从 `~/.config/hypr/custom/rules.lua` 中只移除本项目添加的控制条规则；
- 删除用户目录中的补丁库；
- 卸载 `wemeet-wayland-repair` 包。

也可以只恢复 portal 配置：

```bash
wemeet-wayland-repair-setup --restore
```

## Wemeet 更新后怎么办

不要复用旧偏移。先运行：

```bash
python3 /usr/lib/wemeet-wayland-repair/patch_hunk0.py \
  --source /opt/wemeet/bin/modules/screen_share/libscreen_share_module.so \
  --check
```

如果提示 `unsupported bytes`，说明二进制已经变化。应针对新版本重新逆向并更新
偏移、原始字节和补丁字节，不要取消校验强行应用。

## 开发与测试

```bash
python3 -m unittest discover -s tests -v
shellcheck install.sh uninstall.sh wemeet-wayland-repair \
  wemeet-wayland-repair-setup
makepkg --printsrcinfo > .SRCINFO
```

## 技术来源

- [Matheritasiv/wemeet-screenshare-patch](https://github.com/Matheritasiv/wemeet-screenshare-patch)
- [腾讯会议 v3.26.10.401 Wayland 屏幕共享解决方案](https://forum.archlinuxcn.org/t/topic/16614)
- [机械革命泰钽 Plus Debian Wayland 独显直连调优记录](https://hellodk.cn/post/1227/comment-page-1)
- [XDG Desktop Portal ScreenCast API](https://flatpak.github.io/xdg-desktop-portal/docs/doc-org.freedesktop.portal.ScreenCast.html)

## 许可

MIT。Wemeet/腾讯会议及其二进制文件不包含在本仓库中，其商标和版权归原权利人所有。
