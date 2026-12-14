#!/usr/bin/env python3
"""
Dich mot doan path sang trai/phai (theo phap tuyen) de tranh tuong o cho hep.

  python3 shift_path.py IN.csv OUT.csv 125:155:+0.12 [300:310:-0.08 ...]

Moi doan: start_idx:end_idx:offset_m
  offset > 0  -> dich sang TRAI theo chieu xe chay (phia e_y duong)
  offset < 0  -> dich sang PHAI (phia e_y am)
Hai dau doan duoc vuot muot (cosine) trong 'ramp' diem de khong tao gap khuc.
Cot yaw duoc tinh lai sau khi dich.
"""
import csv
import math
import sys

RAMP = 10  # so diem chuyen tiep moi ben (~1 m)


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)
    src, dst, specs = sys.argv[1], sys.argv[2], sys.argv[3:]

    rows = []
    with open(src, newline='') as f:
        for r in csv.reader(f):
            try:
                rows.append([float(r[1]), float(r[2])])
            except (ValueError, IndexError):
                continue
    n = len(rows)

    def yaw_at(pts, i):
        j, k = min(i + 1, n - 1), max(i - 1, 0)
        return math.atan2(pts[j][1] - pts[k][1], pts[j][0] - pts[k][0])

    offset = [0.0] * n
    for s in specs:
        a, b, d = s.split(':')
        a, b, d = int(a), int(b), float(d)
        for i in range(max(0, a - RAMP), min(n, b + RAMP + 1)):
            if i < a:
                w = 0.5 - 0.5 * math.cos(math.pi * (i - (a - RAMP)) / RAMP)
            elif i > b:
                w = 0.5 - 0.5 * math.cos(math.pi * ((b + RAMP) - i) / RAMP)
            else:
                w = 1.0
            offset[i] += d * w

    out = []
    for i, (x, y) in enumerate(rows):
        yw = yaw_at(rows, i)
        out.append([x - math.sin(yw) * offset[i], y + math.cos(yw) * offset[i]])

    with open(dst, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['index', 'x', 'y', 'yaw_rad'])
        for i, (x, y) in enumerate(out):
            w.writerow([i, f'{x:.4f}', f'{y:.4f}', f'{yaw_at(out, i):.5f}'])

    moved = max(abs(o) for o in offset)
    print(f'{n} diem, dich toi da {moved:.2f} m -> {dst}')


if __name__ == '__main__':
    main()
