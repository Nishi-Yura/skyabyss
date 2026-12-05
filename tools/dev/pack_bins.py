# -*- coding: utf-8 -*-
"""jar に入る (build/resources/main の) data/ の gzip の .bin を xz に詰め直す。中身 (ほどいたバイト) は同じ。
読む側は jp.revati.skyabyss.util.Packed (先頭の 6 バイトで gzip / xz を見分ける)。src は gzip のまま。
xz-java は辞書の大きさを丸ごと確保するので、辞書はほどいた大きさに合わせる (最大 8MiB)。
同じ中身は build/tmp/packbins に取っておき、2 回目からは詰めない。
使い方: python -I tools/dev/pack_bins.py build/resources/main
"""
import gzip
import hashlib
import lzma
import os
import sys

XZ = b"\xfd7zXZ\x00"
CACHE = os.path.join("build", "tmp", "packbins")


def dict_size(n):
    s = 1 << 16
    while s < n and s < (8 << 20):
        s <<= 1
    return s


def main(root):
    os.makedirs(CACHE, exist_ok=True)
    before = after = count = 0
    for d, _, fs in os.walk(os.path.join(root, "data")):
        for f in fs:
            if not f.endswith(".bin"):
                continue
            p = os.path.join(d, f)
            g = open(p, "rb").read()
            if g[:6] == XZ or g[:2] != b"\x1f\x8b":
                continue
            raw = gzip.decompress(g)
            key = os.path.join(CACHE, hashlib.sha1(raw).hexdigest() + ".xz")
            if os.path.exists(key):
                x = open(key, "rb").read()
            else:
                x = lzma.compress(raw, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC32,
                                  filters=[{"id": lzma.FILTER_LZMA2, "preset": 9 | lzma.PRESET_EXTREME,
                                            "dict_size": dict_size(len(raw))}])
                if lzma.decompress(x) != raw:
                    sys.exit("xz round trip mismatch: " + p)
                open(key, "wb").write(x)
            if len(x) >= len(g):
                continue
            open(p, "wb").write(x)
            before += len(g)
            after += len(x)
            count += 1
    print("pack_bins: %d files %.1fMB -> %.1fMB" % (count, before / 1e6, after / 1e6))


if __name__ == "__main__":
    main(sys.argv[1])
