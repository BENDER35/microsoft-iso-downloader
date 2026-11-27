#!/usr/bin/env bash
# Genera los artefactos de una release: ZIP, DEB y RPM.
# Uso: bash packaging/build_release.sh 1.0.0
set -euo pipefail

VERSION="${1:-1.0.0}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DIST="$ROOT/dist"
WORK="$(mktemp -d /tmp/mido-build.XXXXXX)"
trap 'rm -rf "$WORK"' EXIT

echo "==> Preparando ZIP"
ZIPDIR="$WORK/zip/microsoft-iso-downloader-$VERSION"
mkdir -p "$ZIPDIR/docs"
install -m 0755 "$ROOT/microsoft_iso_downloader.py" "$ZIPDIR/"
for file in README.md LICENSE CHANGELOG.md; do
  install -m 0644 "$ROOT/$file" "$ZIPDIR/"
done
for file in "$ROOT"/docs/*.md; do
  install -m 0644 "$file" "$ZIPDIR/docs/"
done
mkdir -p "$DIST"
(cd "$WORK/zip" && zip -qr "$DIST/microsoft-iso-downloader-$VERSION.zip" "microsoft-iso-downloader-$VERSION")

echo "==> Preparando DEB"
DEBDIR="$DIST/deb/microsoft-iso-downloader_${VERSION}_all"
rm -rf "$DEBDIR"
mkdir -p "$DEBDIR/DEBIAN" "$DEBDIR/usr/bin" "$DEBDIR/usr/share/doc/microsoft-iso-downloader"
cat > "$DEBDIR/DEBIAN/control" <<EOF
Package: microsoft-iso-downloader
Version: $VERSION
Section: utils
Priority: optional
Architecture: all
Depends: python3 (>= 3.8)
Maintainer: BENDER35 <grandrodri3@gmail.com>
Homepage: https://github.com/BENDER35/microsoft-iso-downloader
Description: Official Windows ISO downloader from Microsoft servers
 Lists and downloads all Windows ISO images that Microsoft publishes,
 including evaluation editions, with optional DVD/USB writing.
 No product keys or Windows images are bundled.
EOF
install -m 0755 "$ROOT/microsoft_iso_downloader.py" "$DEBDIR/usr/bin/microsoft-iso-downloader"
for file in README.md LICENSE CHANGELOG.md; do
  install -m 0644 "$ROOT/$file" "$DEBDIR/usr/share/doc/microsoft-iso-downloader/"
done
for file in "$ROOT"/docs/*.md; do
  install -m 0644 "$file" "$DEBDIR/usr/share/doc/microsoft-iso-downloader/"
done
dpkg-deb --build --root-owner-group "$DEBDIR" "$DIST/microsoft-iso-downloader_${VERSION}_all.deb"

echo "==> Preparando RPM"
RPMTOP="$WORK/rpmbuild"
mkdir -p "$RPMTOP"/{BUILD,RPMS,SOURCES,SPECS,SRPMS,rpmdb}
for file in microsoft_iso_downloader.py README.md LICENSE CHANGELOG.md; do
  cp "$ROOT/$file" "$RPMTOP/SOURCES/"
done
for file in "$ROOT"/docs/*.md; do
  cp "$file" "$RPMTOP/SOURCES/"
done
rpmbuild --define "_version $VERSION" --define "_topdir $RPMTOP" \
         --define "_sourcedir $RPMTOP/SOURCES" \
         --define "_dbpath $RPMTOP/rpmdb" \
         --define "_rpmdb $RPMTOP/rpmdb" \
         -bb "$ROOT/packaging/microsoft-iso-downloader.spec"
find "$RPMTOP/RPMS" -name '*.rpm' -exec cp {} "$DIST/" \;

echo "==> Artefactos generados en $DIST"
ls -lh "$DIST"/*.zip "$DIST"/*.deb "$DIST"/*.rpm
