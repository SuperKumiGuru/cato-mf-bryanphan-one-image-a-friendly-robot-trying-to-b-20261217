#!/usr/bin/env python3
# A friendly tiny kitchen robot proudly holding a lopsided sourdough loaf in a warm kitchen.
"""Tiny earnest kitchen robot proudly holding a lopsided sourdough loaf.
Produces /output/entry.png -- 1024x1024 PNG, Python stdlib only."""
import os, random, struct, zlib, math


W, H = 1024, 1024

def mcanvas():
    return [[(0, 0, 0)] * W for _ in range(H)]

def P(c, x, y, r, g, b):
    if 0 <= x < W and 0 <= y < H:
        c[y][x] = (r, g, b)

def fll(c, x0, y0, x1, y1, rgb):
    rr, gg, bb = rgb
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        P(c, x0, y0, rr, gg, bb)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy

def fie(c, cx, cy, rx, ry, rgb):
    for yy in range(-ry, ry + 1):
        ww = int(round(rx * max(0, (ry * ry - yy * yy) ** 0.5) / max(ry, 1)))
        if ww < 1:
            ww = 1
        fll(c, cx - ww, cy + yy, cx + ww, cy + yy, rgb)

def fre(c, x, y_, w, h, rgb):
    for dy2 in range(h):
        fll(c, x, y_ + dy2, x + w - 1, y_ + dy2, rgb)


# ─── scene generator ─────────────────────────────────────

def gen():
    c = mcanvas()
    rng = random.Random(0xDEADBEEF)

    # warm gradient wall
    for yy in range(H):
        t = float(yy) / float(H - 1)
        r = int(round(230 * (1 - t) + 45 * t))
        g = int(round(200 * (1 - t) + 133 * t))
        b = int(round(165 * (1 - t) + 30 * min(t, 0.7)))
        v = min(255, max(0, r + g + b // 2 // 3) % 256)
        fll(c, 0, yy, W, yy, (r, g, b))

    # floor + tile lines
    ft = int(H * 0.83)
    fre(c, 0, ft, W, H - ft, (94, 76, 58))
    for xx in range(0, W + 50, 68):
        fll(c, xx, ft, xx, H, (58, 47, 36))

    # waist-high counter spanning full width (robot holds bread AT/ON counter)
    ct_y = int(H * 0.60)
    fre(c, 28, ct_y, 400, 10, (185, 140, 95))        # top edge highlight
    fre(c, 28, ct_y + 10, 500, 6, (56, 52, 46))       # front lip
    fre(c, 28, ct_y + 16, 398, H - ct_y - 16, (70, 58, 46))

    # ── robot: body oval slightly lower so arms reach bread ───
    rcx = int(W * 0.43)      # shifted left for framing
    rcy = int(H * 0.52)

    for dy_b in range(-98, 100):
        ri_b = int(round(86 * max(0, 86**2 - dy_b**2) ** 0.5 / 86)) if abs(dy_b) < 86 else 0
        if ri_b < 1:
            continue
        sh = dy_b // 4
        fll(c, rcx - ri_b, rcy + dy_b, rcx + ri_b, rcy + dy_b, (192+sh, 162+sh//2, 148-sh))

    # ── head oval above body ────────────────────────────
    hcx = rcx
    hcy = rcy - 75
    hr  = 52

    for dy_h in range(-60, 63):
        rad = int(round(hr * max(0, hr**2 - dy_h**2) ** 0.5 / hr)) if abs(dy_h) < hr else 0
        for dx_s in range(-rad, rad + 1):
            sr = min(185, max(70, 165 - dy_h // 4))
            sg = max(30, 162 + dy_h // 6)
            sb = max(45, 155 + dy_h // 5)
            P(c, hcx + dx_s, hcy + dy_h, sr, sg, sb)

    # antenna wire + red cap
    fll(c, hcx, hcy - hr, hcx + 10, hcy - hr - 28, (162, 174, 196))
    fie(c, hcx + 5, hcy - hr - 28, 9, 9, (236, 96, 74))

    # ── face: screen on the HEAD (not torso) with big eyes ──
    scr_cy = rcy - 10
    scr_lf = hcx - 35
    scr_rt = scr_lf + 72
    scr_ty = hcy - 38
    scr_bb = scr_ty + 64

    # dark screen background
    fre(c, scr_lf, scr_ty, scr_rt - scr_lf, scr_bb - scr_ty, (36, 28, 22))

    # big yellow eyes with shine/pupil
    eye_ctr_r = 19
    for ey_i in range(-eye_ctr_r - 4, eye_ctr_r + 5):
        ew_a = int(round(eye_ctr_r * max(0, eye_ctr_r**2 - ey_i**2) ** 0.5 / eye_ctr_r)) if abs(ey_i) < eye_ctr_r else 0
        for ex_o in range(-ew_a, ew_a + 1):
            d = (ex_o**2 + ey_i**2) ** 0.5
            px_e = scr_lf + 25 + ey_i // 3 + ex_o
            py_e = scr_cy + ey_i
            if   d < eye_ctr_r - 2: P(c, px_e, py_e, 248, 232, 50)
            elif d < eye_ctr_r + 1: P(c, px_e, py_e, 210, 170, 38)
            else:                   P(c, px_e, py_e, 190, 150, 30)

    # shine highlight on each eye
    for sh_y in range(-4):
        for sh_x in range(2, 7):
            if sh_y > -2 and sh_x < 4:
                P(c, scr_lf + eye_ctr_r + sh_x, scr_cy + sh_y, 255, 248, 160)

    # pupils (dark offset circles on screen)
    pupil_cx = scr_lf + 30
    for py_i in range(-8, 9):
        pw_r = int(round(10 * max(0, 36 - py_i**2) ** 0.5 / 6)) if abs(py_i) < 6 else 0
        for px_j in range(-pw_r, pw_r + 1):
            P(c, pupil_cx + px_j, scr_cy + py_i, 28, 22, 14)

    # pink cheeks (both sides) as soft ovals
    for ch_s in [-1, 1]:
        cc_x = hcx + ch_s * 35
        for cd_y in range(-10, 11):
            cw_h = int(round(12 * max(0, 144 - cd_y**2) ** 0.5 / 12)) if abs(cd_y) < 12 else 0
            for cd_x in range(-cw_h, cw_h + 1):
                dist_sq = (cd_x**2 + cd_y**2) / 144.0
                if dist_sq >= 1:
                    continue
                alpha_f = (1 - dist_sq) ** 0.85 * 0.6
                P(c, cc_x + cd_x, scr_cy + 10, int(200*alpha_f), int(140*alpha_f), int(160*alpha_f))

    # mouth: inverted U curve (cheerful smile) on screen
    for m_s in range(-15, 16):
        m_y_off = int(round(2 * m_s**2 / 30.0 - 2))
        P(c, hcx + m_s, scr_bb + m_y_off - 4, 98, 76, 58)


    # ── sourdough loaf on counter — moved left so robot holds it ───
    bc_x = int(W * 0.55)               # shifted to meet robot hands
    b_y1 = ct_y - 1                     # bread sits ON counter surface
    rx_b = 95
    ry_b = 58

    for dy_p in range(-ry_b-4, ry_b+6):
        mm_w = int(round(rx_b * max(0.5, (rx_b**2 - dy_p*dy_p)**0.5) / rx_b))
        if mm_w < 3:
            continue
        asy_v = int(mm_w * 0.4) if dy_p > -6 else 0
        xs = bc_x - mm_w + asy_v // 4
        xe = bc_x + mm_w - asy_v // 4
        for xxx in range(xs, xe+1):
            frac = (dy_p + ry_b + 4.0) / (2 * ry_b + 10)
            cv_r = int(round(255 - 60 * frac))
            cv_g = int(round(245 - 90 * frac))
            cv_b = int(round(238 - 75 * frac))
            P(c, xxx, b_y1 + dy_p, cv_r, cv_g, cv_b)

    # Dark crust outline (regular bumps)
    for ang_d in range(0, 365, 3):
        rd_a = math.radians(ang_d)
        br_a = rx_b - int(abs(math.sin(rd_a * 4)) * 18)
        dx_c = int(round(br_a * math.cos(rd_a)))
        dy_e = int(round((ry_b + 3) * math.sin(rd_a)))
        P(c, bc_x + dx_c, b_y1 + dy_e - 10, 195, 135, 72)

    # Flour spots around bread (counter area)
    for _f in range(35):
        fx_f = bc_x + rng.randint(-85, 95)
        fy_f = b_y1 - 50 + rng.randint(-38, 18)
        dist2 = ((fx_f-bc_x)/rx_b)**2 + ((fy_f-b_y1)/(ry_b+3))**2
        if dist2 < 1.6:
            e_w = min(255 - (b_y1-fy_f)//4, 255)
            P(c, fx_f, fy_f, e_w, max(0, 235+(b_y1-fy_f)//6), max(0, 210+(b_y1-fy_f)//7))

    # Scattered flour motes (air - right half)
    for _m in range(80):
        fx_m = rng.randint(int(W*0.5), int(W*0.9))
        fy_m = rng.randint(int(H*0.14), ct_y-6)
        e_w = min(255, max(0, 250-fy_m//8))
        P(c, fx_m, fy_m, e_w, max(0, 238-fy_m//12), max(0, 218-fy_m//14))

    # Flour motes near robot body (subtle)
    for _n in range(25):
        fx_n = rng.randint(int(W*0.3), int(W*0.5))
        fy_n = rng.randint(int(H*0.12), ct_y-10)
        e_w = min(255, max(0, 248-fy_n//10))
        P(c, fx_n, fy_n, e_w, max(0, 234-fy_n//15), max(0, 212-fy_n//16))

    # ── tiny apron straps on robot ────────────────────
    for sa in range(48):
        tt = float(sa) / 47.0
        ax_s = int(round(rcx - 58 + tt * 28))
        ay_s = int(round(rcy - 95 + tt * (-14)))
        P(c, ax_s, ay_s, 128, 96, 64)

    # ── window on wall upper-right ────────────────────
    wx_win = 610; wy_win = int(H * 0.26); ww_win = 144; wh_win = 130
    fre(c, wx_win, wy_win, ww_win, wh_win, (178, 216, 240))
    wtf = 6
    fre(c, wx_win-wtf, wy_win-wtf, ww_win+wtf*2, wtf, (252,236,216))
    fre(c, wx_win-wtf, wy_win+wh_win, ww_win+wtf*2, wtf, (114,98,78))
    fre(c, wx_win-wtf, wy_win, wtf, wh_win, (252,236,216))
    fre(c, wx_win+ww_win, wy_win, wtf, wh_win, (114,98,78))
    fll(c, wx_win-wtf, wy_win+wh_win//2, wx_win+ww_win+wtf, wy_win+wh_win//2, (252,236,216))



    # ── steam rising from warm bread ────────────────
    for sy in range(40):
        st_x = bc_x + rng.randint(-50, 50)
        st_y = b_y1 - 14 - sy * int(round(3.0 + rng.random() * 2))
        sw = max(0, min(255, 248 - sy//2))
        P(c, st_x, st_y, sw, max(0, 242-sy//2), max(0, 238-sy*2))


    # ══ thin wavy arms from robot shoulders to grip loaf sides ══
    for _ad in range(64):
        at_a = float(_ad) / max(1.0, 60.0)
        arc_x = int(round(rcx + math.copysign(1, bc_x - rcx) * at_a * 78))
        arc_y = int(round(rcy - 72 + at_a * (ct_y - rcy + 38)))
        P(c, arc_x, arc_y, 178, 152, 138)

    # ══ flour smudges scattered on robot face & body ("dusted in flour") ══
    for _fp in range(60):
        fpx = rcx + rng.randint(-70, 70)
        fpy = rcy + rng.randint(-45, 50)
        P(c, fpx, fpy, 238, 228, 208)

    # ══ flour spots on lower robot body ("dusted in flour" charm) ══
    for _fs in range(35):
        ftx = rcx + rng.randint(-64, 64)
        fty = rcy + rng.randint(20, 80)
        P(c, ftx, fty, 234, 224, 204)
    return c




def encode_png(c):
    """Encode canvas as PNG-8 (indexed) bytes."""
    colmap = {}   # rgb -> index

    def find_or_add(rgb):
        if rgb in colmap:
            return colmap[rgb]
        idx = len(colmap)
        if idx >= 256:
            colmap[rgb] = 0
            return 0
        colmap[rgb] = idx
        return idx

    index = [[find_or_add(c[y][x]) for x in range(W)] for y in range(H)]

    sorted_keys = sorted(colmap.keys(), key=lambda rgb: colmap[rgb])
    pal_bytes = b""
    for rgb in sorted_keys:
        pal_bytes += struct.pack("BBB", rgb[0], rgb[1], rgb[2])

    # Build raw uncompressed image data, then compress once
    raw_image = b""
    for y in range(H):
        row_data = bytes([0] + [index[y][x] for x in range(W)])
        raw_image += row_data
    idat_raw = zlib.compress(raw_image, 9)

    # PNG chunks
    def make_chunk(name_, data_):
        length = struct.pack(">I", len(data_))
        crc32_val = struct.pack(">I", zlib.crc32(name_ + data_) & 0xFFFFFFFF)
        return length + name_ + data_ + crc32_val

    result = b"\x89PNG\r\n\x1a\n"
    result += make_chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 3, 0, 0, 0))
    result += make_chunk(b"PLTE", pal_bytes)
    result += make_chunk(b"IDAT", idat_raw)
    result += make_chunk(b"IEND", b"")
    return result


def write_png(c, path):
    """Write PNG bytes to disk."""
    png = encode_png(c)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    print(f"Wrote {len(png)} bytes to {path}")


def main():
    """Entry point for the competition entry."""
    src = "/input" if os.path.isdir("/input") else "/tmp/mfi"
    dst = "/output/entry.png"

    print("Generating scene...")
    canvas = gen()
    write_png(canvas, dst)
    sz = os.path.getsize(dst)
    print(f"Output: {sz:,} bytes ({sz / 1024:.1f} KiB)")
    if sz > 1048576:
        print("WARNING: exceeds 1 MiB gate!")


if __name__ == "__main__":
    main()

