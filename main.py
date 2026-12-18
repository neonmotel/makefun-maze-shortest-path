import os

# TBL01: '.' 'S' 'E' -> '1'，其余（'#' '\n'）-> '0'
TBL01 = bytearray(b"0" * 256)
for _ch in (".", "S", "E"):
    TBL01[ord(_ch)] = 0x31
TBL01 = bytes(TBL01)

# T01: '.' 'S' 'E' -> 0（开放格），其余字节（含 '#' '\n'）-> 1（墙）
T01 = bytearray(b"\x01" * 256)
for _ch in (".", "S", "E"):
    T01[ord(_ch)] = 0
T01 = bytes(T01)

# 位集 bfs 的切换阈值系数
SLOW_K = 15000
BUDGET_K = 2000


def cell_bfs(chunk, W, sp, ep):
    # 逐格分层 BFS：1 为墙或已访问，0 为未访问开放格；每层结束检查 E 是否已访问
    g = list(b"\x01" * W + chunk.translate(T01) + b"\x01" * W)
    spi = sp + W
    epi = ep + W
    g[spi] = 1
    cur = [spi]
    d = 0
    while cur:
        nxt = []
        ap = nxt.append
        for n in cur:
            m = n - 1
            if not g[m]:
                g[m] = 1
                ap(m)
            m = n + 1
            if not g[m]:
                g[m] = 1
                ap(m)
            m = n - W
            if not g[m]:
                g[m] = 1
                ap(m)
            m = n + W
            if not g[m]:
                g[m] = 1
                ap(m)
        if g[epi]:
            return d + 1
        cur = nxt
        d += 1
    return -1


def solve(chunk):
    if not chunk.endswith(b"\n"):
        chunk += b"\n"
    W = chunk.find(b"\n") + 1
    L = len(chunk)
    C = W - 1
    R = L // W
    sp = chunk.find(b"S")
    ep = chunk.find(b"E")
    sr, sc = divmod(sp, W)
    er, ec = divmod(ep, W)
    md = abs(sr - er) + abs(sc - ec)

    # 廉价捷径
    if md == 1:
        return 1
    # 端点封死
    for p in (sp, ep):
        c = p % W
        if ((p >= W and chunk[p - W] != 35)
                or (p + W < L and chunk[p + W] != 35)
                or (c > 0 and chunk[p - 1] != 35)
                or (c < C - 1 and chunk[p + 1] != 35)):
            continue
        return -1
    # 无墙
    if 35 not in chunk:
        return md
    # 同行/同列直线可达
    if sr == er:
        a, b = (sp, ep) if sp < ep else (ep, sp)
        if 35 not in chunk[a + 1:b]:
            return md
        if R == 1:
            return -1
    elif sc == ec:
        a, b = (sp, ep) if sp < ep else (ep, sp)
        if 35 not in chunk[a + W:b:W]:
            return md
        if C == 1:
            return -1
    # 整行/整列全墙隔断
    if sr != er:
        lo, hi = (sr, er) if sr < er else (er, sr)
        if b"#" * C in chunk[(lo + 1) * W:hi * W]:
            return -1
    if sc != ec:
        lo, hi = (sc, ec) if sc < ec else (ec, sc)
        wall = b"#" * R
        base = (R >> 1) * W
        row = chunk[base:base + C]
        j = row.find(b"#")
        while j >= 0:
            if lo < j < hi and chunk[j:L:W] == wall:
                return -1
            j = row.find(b"#", j + 1)

    # 位图解析与完美迷宫判定
    rev = ep < L - 1 - ep
    if rev:
        open_bits = int(chunk[::-1].translate(TBL01), 2)
        sbit = 1 << sp
        ebit = 1 << ep
        blocks = open_bits & (open_bits << 1) & (open_bits << W) & (open_bits << (W + 1))
    else:
        open_bits = int(chunk.translate(TBL01), 2)
        sbit = 1 << (L - 1 - sp)
        ebit = 1 << (L - 1 - ep)
        blocks = open_bits & (open_bits >> 1) & (open_bits >> W) & (open_bits >> (W + 1))
    open_count = open_bits.bit_count()
    nb = blocks.bit_count()
    # 完美迷宫判定：排除贴边界（shift 越界）的假 2x2 块
    if nb and nb * 20 < open_count:
        ba = bytearray(b"0" * L)
        ba[0:C] = b"1" * C
        ba[L - W:L - W + C] = b"1" * C
        ba[::W] = b"1" * R
        ba[W - 2::W] = b"1" * R
        border = int(ba if not rev else ba[::-1], 2)
        if rev:
            touch = border | (border << 1) | (border << W) | (border << (W + 1))
        else:
            touch = border | (border >> 1) | (border >> W) | (border >> (W + 1))
        nb = (blocks & ~touch).bit_count()
    if nb == 0 and open_count * 5 <= L * 3:
        return cell_bfs(chunk, W, sp, ep)

    # 位集 BFS 快路径
    avail = open_bits ^ sbit
    f = sbit
    d = 0
    slow = False
    while f:
        nb_ = ((f << 1) | (f >> 1) | (f << W) | (f >> W)) & avail
        if not nb_:
            return -1
        d += 1
        if nb_ & ebit:
            return d
        avail ^= nb_
        f = nb_
        if d == 32:
            bc = f.bit_count()
            if bc <= 5:
                return cell_bfs(chunk, W, sp, ep)
            slow = SLOW_K * bc < L
        elif d == 48:
            bc = f.bit_count()
            if bc <= 5 or (slow and SLOW_K * bc < L):
                return cell_bfs(chunk, W, sp, ep)
        elif d == 96:
            if f.bit_count() <= 14:
                return cell_bfs(chunk, W, sp, ep)
        if d >= 64 and d > (BUDGET_K * open_count) // L:
            return cell_bfs(chunk, W, sp, ep)
    return -1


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
