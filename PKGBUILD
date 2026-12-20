# Maintainer: Sebastien Rousseau <contact@beonux.com>
pkgname=beonux-recovery
pkgver=0.0.1
pkgrel=1
pkgdesc='Self-contained EFI recovery environment for Beonux OS (A/B UKI rollback, Btrfs snapshot & LUKS2 repair)'
arch=('any')
url='https://github.com/beonux/beonux-recovery'
license=('MIT')
depends=(
    'bash'
    'btrfs-progs'
    'cryptsetup'
    'mkinitcpio'
    'systemd'
)
optdepends=(
    'beonux-upgrade: atomic A/B OS updater and manifest verifier'
)

package() {
    cd "$startdir"
    make install DESTDIR="$pkgdir"
    install -Dm644 LICENSE "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
}
