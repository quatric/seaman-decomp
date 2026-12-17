import re, glob, sys, collections

R = sys.argv[1]
hdr = re.compile(r"^/\* (\S+) @ ([0-9a-f]{8}) callers=(\d+) callees=(\d+) \*/$", re.M)
num = re.compile(r"\b0x([0-9a-fA-F]{8})\b")


def klass(v):
    if 0xA05F8000 <= v < 0xA05F9000 or 0xA0000000 | 0x5F8000 <= v < 0xA05F9000 or 0x105F8000 <= v < 0x105F9000:
        return "pvr"
    if 0xA05F7000 <= v < 0xA05F7500:
        return "gdrom"
    if 0xA05F6800 <= v < 0xA05F6900:
        return "g2dma"
    if 0xA05F6000 <= v < 0xA05F6800:
        return "asic"
    if 0xA05F7400 <= v < 0xA05F7500:
        return "g1"
    if 0xA0700000 <= v < 0xA0800000:
        return "aica_reg"
    if 0xA0800000 <= v < 0xA0A00000:
        return "aica_ram"
    if 0xA05F9000 <= v < 0xA0600000:
        return "g2"
    if 0xA0400000 <= v < 0xA0800000 and False:
        return "vram"
    if 0xA4000000 <= v < 0xA5000000:
        return "vram64"
    if 0xA5000000 <= v < 0xA5800000:
        return "vram"
    if 0x10000000 <= v < 0x10800000:
        return "ta_fifo"
    if v in (0xFFA00000, 0xFFA0000C, 0xFFA00010, 0xFFA00014, 0xFFA00018):
        return "dmac"
    if 0xFF000000 <= v < 0xFF100000:
        return "sh4_ccn"
    if 0xFFA00000 <= v < 0xFFA10000:
        return "sh4_dmac"
    if 0xFFD80000 <= v < 0xFFD90000:
        return "sh4_tmu"
    if v in (0x8C0000B0, 0x8C0000B4, 0x8C0000B8, 0x8C0000BC, 0x8C0000C0):
        return "syscall"
    return None


rows = []
cnt = collections.Counter()
for f in sorted(glob.glob(R + "/src/clean/mod_*.c")):
    t = open(f).read()
    ms = list(hdr.finditer(t))
    for i, m in enumerate(ms):
        body = t[m.end() : ms[i + 1].start() if i + 1 < len(ms) else len(t)]
        ks = collections.Counter(k for k in (klass(int(x, 16)) for x in num.findall(body)) if k)
        if ks:
            top = ks.most_common(1)[0][0]
            rows.append((int(m.group(2), 16), m.group(1), top, dict(ks)))
            cnt[top] += 1
print(cnt)
open(R + "/notes/hw_functions.tsv", "w").write("".join("%08x\t%s\t%s\t%s\n" % (a, n, k, ks) for a, n, k, ks in rows))
open(R + "/notes/names_hw.tsv", "w").write(
    "".join("%08x\t%s_%06x\n" % (a, k, a & 0xFFFFFF) for a, n, k, ks in rows if n.startswith("FUN_"))
)
