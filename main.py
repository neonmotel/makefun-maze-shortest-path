import os

# TBL01: '.' 'S' 'E' -> '1'，其余（'#' '\n'）-> '0'
TBL01 = bytearray(b"0" * 256)
for _ch in (".", "S", "E"):
    TBL01[ord(_ch)] = 0x31
TBL01 = bytes(TBL01)

# TBL10: '1' -> 0（未访问开放格），'0' -> 1（墙/已访问）
TBL10 = bytearray(b"\x01" * 256)
TBL10[ord("1")] = 0
TBL10 = bytes(TBL10)


def bfs_cells(g, cur, d, W, epi):
    # 逐格层 BFS，1 为墙或已访问，0 为未访问开放格
    while cur:
        nxt = []
        ap = nxt.append
        for n in cur:
            m = n - 1
            if not g[m]:
                if m == epi:
                    return d + 1
                g[m] = 1
                ap(m)
            m = n + 1
            if not g[m]:
                if m == epi:
                    return d + 1
                g[m] = 1
                ap(m)
            m = n - W
            if not g[m]:
                if m == epi:
                    return d + 1
                g[m] = 1
                ap(m)
            m = n + W
            if not g[m]:
                if m == epi:
                    return d + 1
                g[m] = 1
                ap(m)
        cur = nxt
        d += 1
    return -1


def solve(chunk):
    if not chunk.endswith(b"\n"):
        chunk += b"\n"
    W = chunk.find(b"\n") + 1
    L = len(chunk)
    sp = chunk.find(b"S")
    ep = chunk.find(b"E")
    # 让目标 E 的位下标在较小一端
    rev = ep < L - 1 - ep
    if rev:
        open_bits = int(chunk[::-1].translate(TBL01), 2)
        sbit = 1 << sp
        ebit = 1 << ep
    else:
        open_bits = int(chunk.translate(TBL01), 2)
        sbit = 1 << (L - 1 - sp)
        ebit = 1 << (L - 1 - ep)

    avail = open_bits ^ sbit
    f = sbit
    d = 0
    maxf = 0
    open_count = open_bits.bit_count()
    d_limit = (1200 * open_count) // L
    switched = False
    while f:
        nb = ((f << 1) | (f >> 1) | (f << W) | (f >> W)) & avail
        if not nb:
            return -1
        d += 1
        if nb & ebit:
            return d
        avail ^= nb
        f = nb
        # 只在前 48 层统计最大宽度，第 48 层先更新再判断
        if d <= 48:
            bc = f.bit_count()
            if bc > maxf:
                maxf = bc
            if d == 48 and maxf <= 16:
                switched = True
                break
        # 走廊型或位集已不划算时切换
        if d >= 64 and d > d_limit:
            switched = True
            break
    if not switched:
        return -1

    # 位集状态转逐格状态，接着当前层 d 继续
    s = format(avail, "0%db" % L)
    if rev:
        s = s[::-1]
    g = [1] * W + list(s.encode().translate(TBL10)) + [1] * W
    fs = format(f, "0%db" % L)
    if rev:
        fs = fs[::-1]
    cur = []
    ap = cur.append
    i = fs.find("1")
    while i >= 0:
        ap(i + W)
        i = fs.find("1", i + 1)
    return bfs_cells(g, cur, d, W, ep + W)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    files = os.listdir(in_dir)
    cand = [f for f in files if f.endswith(".in")]
    name = cand[0] if cand else files[0]
    ident = name[:-3] if name.endswith(".in") else name

    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()

    answers = [solve(c) for c in data.split(b"\n\n") if c]

    os.makedirs(out_dir, exist_ok=True)
    out = ("\n".join(map(str, answers)) + "\n").encode()
    with open(os.path.join(out_dir, ident + ".out"), "wb") as f:
        f.write(out)


if __name__ == "__main__":
    main()
