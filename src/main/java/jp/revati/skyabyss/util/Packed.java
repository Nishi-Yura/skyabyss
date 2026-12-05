package jp.revati.skyabyss.util;

import java.io.BufferedInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.zip.GZIPInputStream;
import org.tukaani.xz.XZInputStream;

// 詰めたデータ (.bin) を開く。src では gzip、jar では xz (build.gradle の packBins が jar を作るときだけ詰め直す)。
// 先頭の 6 バイトで見分けるので、どちらでも同じに読める
public final class Packed {
    private static final byte[] XZ = {(byte) 0xFD, '7', 'z', 'X', 'Z', 0};

    public static InputStream open(InputStream raw) throws IOException {
        BufferedInputStream in = new BufferedInputStream(raw, 1 << 16);
        in.mark(XZ.length);
        byte[] head = in.readNBytes(XZ.length);
        in.reset();
        if (java.util.Arrays.equals(head, XZ)) {
            return new XZInputStream(in);
        }
        return new GZIPInputStream(in, 1 << 16);
    }

    private Packed() {
    }
}
