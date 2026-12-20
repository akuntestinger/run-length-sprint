import os

os.umask(0o022)
name = os.listdir("/input")[0]
with open("/input/" + name, "rb") as f:
    d = f.read().rstrip(b"\r\n")
n = len(d)
if n == 0:
    out = b""
else:
    # Byte i of the XOR is d[i] ^ d[i+1]: 0 exactly where a run continues.
    # Translating gives a mask that is 0 at each run's last letter and 1
    # elsewhere, so interleaving d with the mask and splitting on 0 cuts
    # the line into its runs (each chunk letter,1,letter,1,...,letter).
    x = int.from_bytes(d, "little")
    mask = (x ^ (x >> 8)).to_bytes(n, "little").translate(b"\x01" + b"\x00" * 255)
    if mask.find(0) == n - 1:
        out = d[:1] + str(n).encode()
    elif b"\x01" not in mask:
        buf = bytearray(2 * n)
        buf[0::2] = d
        buf[1::2] = b"1" * n
        out = bytes(buf)
    else:
        class Enc(dict):
            def __missing__(self, chunk):
                v = chunk[:1] + str((len(chunk) + 1) // 2).encode()
                self[chunk] = v
                return v

        # Prebuild only the common short runs; __missing__ caches the rest
        # on first sight, so a longer table would just cost startup time.
        enc = Enc(
            {
                (bytes([c]) + b"\x01") * (length - 1) + bytes([c]): bytes([c])
                + str(length).encode()
                for c in range(97, 123)
                for length in range(1, 5)
            }
        )
        buf = bytearray(2 * n)
        buf[0::2] = d
        buf[1::2] = mask
        chunks = bytes(buf).split(b"\x00")
        del chunks[-1]
        out = b"".join(map(enc.__getitem__, chunks))
with open("/output/" + name[:-3] + ".out", "wb") as f:
    f.write(out)
