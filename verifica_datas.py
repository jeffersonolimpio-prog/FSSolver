import glob

def read_dat(path):
    tok = open(path).read().split()
    i = 0
    n, m = int(tok[i]), int(tok[i+1]); i += 2
    p = [[0]*m for _ in range(n)]
    for j in range(n):
        for _ in range(m):
            mach, t = int(tok[i]), int(tok[i+1]); i += 2
            p[j][mach] = t
    while i < len(tok) and tok[i].lower() != 'reldue':
        i += 1
    i += 1
    dd = []
    for _ in range(n):
        a, d, b, w = int(tok[i]), int(tok[i+1]), int(tok[i+2]), int(tok[i+3]); i += 4
        dd.append(d)
    return n, m, p, dd

for path in sorted(glob.glob('instances_fssolver/*.dat')):
    try:
        n, m, p, dd = read_dat(path)
        pred = [round(1.3 * sum(row)) for row in p]
        diffs = [a - b for a, b in zip(pred, dd)]
        status = 'OK' if all(d == 0 for d in diffs) else 'DIFF'
        print(f"{path}: n={n} m={m} {status} maxdiff={max(abs(d) for d in diffs)}")
    except Exception as e:
        print(f"{path}: ERRO {e}")
