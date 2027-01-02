#!/usr/bin/env python3
"""
convert_taillard_fssolver.py - corrigido: transpoe machine x job -> job x machine.
"""
import sys, os, glob, re

DUE_FACTOR = 1.3

def convert(src, dst):
    with open(src) as f:
        lines = f.readlines()
    n = m = None; start = 0
    for idx, l in enumerate(lines):
        mt = re.match(r'^\s*(\d+)\s+(\d+)', l)
        if mt:
            n, m = int(mt.group(1)), int(mt.group(2))
            start = idx + 1
            break
    if n is None:
        print(f"[SKIP] {src}"); return

    proc_start = start
    for i in range(start, len(lines)):
        if 'processing' in lines[i].lower():
            proc_start = i + 1
            break

    nums = []
    for l in lines[proc_start:]:
        nums.extend(int(x) for x in l.split() if x.isdigit())
    if len(nums) < n * m:
        print(f"[AVISO] {src}: {len(nums)} nums, esperado {n*m}"); return
    nums = nums[:n * m]

    # CORRECAO: source e machine x job -> p[job][machine] = nums[machine * n + job]
    p = [[0] * m for _ in range(n)]
    for i in range(m):
        for j in range(n):
            p[j][i] = nums[i * n + j]

    with open(dst, 'w') as f:
        f.write(f"{n} {m}\n")
        for j in range(n):
            row = [f"{i} {p[j][i]}" for i in range(m)]
            f.write(" ".join(row) + "\n")
        f.write("Reldue\n")
        for j in range(n):
            dd = int(round(DUE_FACTOR * sum(p[j])))
            f.write(f"-1 {dd} -1 1\n")
    print(f"[OK] {dst}  (n={n} m={m})")

if __name__ == "__main__":
    src_dir = sys.argv[1] if len(sys.argv) > 1 else \
        "instances_taillard_fsp/iars-benchmarks/instances/taillard_pfsp"
    dst_dir = sys.argv[2] if len(sys.argv) > 2 else "instances_fssolver"
    os.makedirs(dst_dir, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src_dir, "*.fsp")))
    print(f"[INFO] {len(files)} arquivos")
    for f in files:
        base = os.path.splitext(os.path.basename(f))[0]
        convert(f, os.path.join(dst_dir, base + ".dat"))