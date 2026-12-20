#!/bin/bash
# Build a relocatable CLI for MAS's darwin-x86_64 runtime (also used under Rosetta).
set -euo pipefail

output="$PWD/macosx"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
prefix="$work/deps"
jobs=$(sysctl -n hw.logicalcpu)
export MACOSX_DEPLOYMENT_TARGET=10.15
export CFLAGS="-Os"
export PKG_CONFIG_PATH=
export PKG_CONFIG_LIBDIR="$prefix/lib/pkgconfig"

fetch() {
    local url="$1" sha="$2"
    curl --fail --show-error --location --retry 3 "$url" -o source.tar
    echo "$sha  source.tar" | shasum -a 256 -c -
    tar -xf source.tar
}

# Limit the build to the image codecs used by MVista. GIF and BMP are built in.
fetch https://github.com/madler/zlib/releases/download/v1.4/zlib-1.4.tar.gz \
    02dd159783677a749c04adbdd02b55b8a2bcc7e054f51b76b549199a916ad584
fetch https://codeload.github.com/pnggroup/libpng/tar.gz/refs/tags/v1.6.59 \
    2540302a1844ad2b2b501977abecfa850f265f97b78f065a712ab4074a89f5b5
fetch https://github.com/libjpeg-turbo/libjpeg-turbo/releases/download/3.2.2/libjpeg-turbo-3.2.2.tar.gz \
    6d47c2b56790451c118a7a5d6a905c7a0f0ca51ba7adeaf5321f576d95ed385a
fetch https://storage.googleapis.com/downloads.webmproject.org/releases/webp/libwebp-1.6.0.tar.gz \
    e4ab7009bf0629fd11982d4c2aa83964cf244cffba7347ecd39019a9e38c4564
fetch https://github.com/ImageMagick/ImageMagick/releases/download/7.1.2-38/ImageMagick-7.1.2-38.tar.xz \
    5e0a1e8bee1cf891e543e79c14e2f5debd44a40fe6badf6ae4471fdb20581038

build_library() (
    cd "$1"
    shift
    ./configure --prefix="$prefix" "$@"
    make -j"$jobs"
    make install
)

build_library zlib-1.4 --static
export CPPFLAGS="-I$prefix/include"
export LDFLAGS="-L$prefix/lib"
build_library libpng-1.6.59 --disable-shared --disable-tests --disable-tools
build_library libwebp-1.6.0 --disable-shared --disable-gl --disable-sdl \
    --disable-png --disable-jpeg --disable-tiff --disable-gif
cmake -S libjpeg-turbo-3.2.2 -B jpeg -DCMAKE_INSTALL_PREFIX="$prefix" \
    -DCMAKE_BUILD_TYPE=MinSizeRel -DENABLE_SHARED=OFF -DWITH_TURBOJPEG=OFF \
    -DWITH_TOOLS=OFF -DWITH_TESTS=OFF -DWITH_SIMD=OFF
cmake --build jpeg --parallel "$jobs" --target install

(
    cd ImageMagick-7.1.2-38
    PKG_CONFIG="pkg-config --static" ./configure --prefix="$prefix" \
        --disable-installed --enable-zero-configuration --disable-shared --enable-static \
        --disable-openmp --disable-docs --disable-hdri --with-quantum-depth=8 \
        --without-modules --without-magick-plus-plus --without-perl --without-x \
        --without-bzlib --without-lzma --without-zip --without-jbig --without-tiff --without-xml
    make -j"$jobs"
    mkdir -p "$output"
    install -m 755 utilities/magick "$output/magick"
    strip "$output/magick"
    codesign --force --sign - "$output/magick"
    cp LICENSE NOTICE "$output/"
)

cp libpng-1.6.59/LICENSE "$output/libpng-LICENSE"
cp zlib-1.4/LICENSE "$output/zlib-LICENSE"
cp libjpeg-turbo-3.2.2/LICENSE.md "$output/libjpeg-turbo-LICENSE.md"
cp libjpeg-turbo-3.2.2/README.ijg "$output/"
cp libwebp-1.6.0/COPYING "$output/libwebp-COPYING"
cp libwebp-1.6.0/PATENTS "$output/libwebp-PATENTS"
echo "This software is based in part on the work of the Independent JPEG Group." > "$output/JPEG-NOTICE"
