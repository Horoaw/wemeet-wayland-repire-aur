# Maintainer: Horoaw
pkgname=wemeet-wayland-repair
pkgver=0.1.0
pkgrel=1
pkgdesc='Tencent Wemeet 3.26.10.401 screen-sharing repair for Hyprland/wlr'
arch=('x86_64')
url='https://github.com/Horoaw/wemeet-wayland-repire-aur'
license=('MIT')
depends=(
  'bash'
  'bubblewrap'
  'python'
  'rtkit'
  'wemeet-bin=3.26.10.401'
  'xdg-desktop-portal'
  'xdg-desktop-portal-gtk'
  'xdg-desktop-portal-hyprland'
  'xdg-desktop-portal-wlr'
)
source=(
  'patch_hunk0.py'
  'wemeet-wayland-repair'
  'wemeet-wayland-repair-setup'
  'wemeet-wayland-repair.desktop'
  'LICENSE'
)
sha256sums=(
  '6e9f4e4ed75715cd6e23c5fabb9c18a04bf041f78bd75e33b765571d0a36d819'
  'a8b1f0f7b092d879c06137e93915ebb55669c8060ef0c46e65d8414a6ab798b0'
  '887efcea04a46ac00f7d1b3d5c2cb5c8b6bfd63049e65a7fb0a5191854abc219'
  '707cfc2ded56c410490a76fc740dec8140eab0ce0a292195a27147b807012eae'
  'cb5687759a6c0fbd2f62ffe90b1791fe06991e0073e84b44b84feef231cf5338'
)

package() {
  install -Dm755 "$srcdir/patch_hunk0.py" \
    "$pkgdir/usr/lib/$pkgname/patch_hunk0.py"
  install -Dm755 "$srcdir/wemeet-wayland-repair" \
    "$pkgdir/usr/bin/wemeet-wayland-repair"
  install -Dm755 "$srcdir/wemeet-wayland-repair-setup" \
    "$pkgdir/usr/bin/wemeet-wayland-repair-setup"
  install -Dm644 "$srcdir/wemeet-wayland-repair.desktop" \
    "$pkgdir/usr/share/applications/wemeet-wayland-repair.desktop"
  install -Dm644 "$srcdir/LICENSE" \
    "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
}
