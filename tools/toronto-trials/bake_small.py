# /// script
# dependencies = ["duckdb", "laspy[lazrs]", "numpy", "pillow", "pyproj", "pyshp", "scipy"]
# ///
"""tools/bake_toronto.py on a machine with 8 GB: light squares in pairs, heavy ones alone, all kept in
/home/user/toronto-cache.  uv run bake_small.py REPO SOURCES OUT   or, for some squares only:
uv run bake_small.py REPO squares 7,8 8,5 ..."""
import contextlib, hashlib, inspect, multiprocessing as mp, os, pickle, sys, time
sys.path.insert(0, sys.argv[1] + '/tools') if len(sys.argv) > 1 else None
import bake_toronto as b
cache = '/home/user/toronto-cache'; os.makedirs(cache, exist_ok=True)
real, real_wreck = b.extract, b.wreck
key = hashlib.md5((''.join(map(inspect.getsource, (b.wreck, b.corner_codes, b.fill, b.noise, b.chance)))
                   + repr((b.THRESHOLD, b.STUMP, b.TOWER, b.STADIUM))).encode()).hexdigest()[:8]
def file(job): return f'{cache}/{key}-{job[2]}_{job[3]}_{job[4]}.pickle'
def run(job):
    if not os.path.exists(file(job)):
        found = real_wreck(job)
        with open(file(job) + '.part', 'wb') as f: pickle.dump(found, f)
        os.replace(file(job) + '.part', file(job))
def weight(job):
    return sum(os.path.getsize(p) for i in (-1, 0, 1) for j in (-1, 0, 1)
               if os.path.exists(p := f'{cache}/{job[2] + i}_{job[3] + j}.npz')) * (4 if job[4] == 5 else 1)
class Pool:
    def __init__(self, n): pass
    def __enter__(self): return self
    def __exit__(self, *a): pass
    def map(self, f, jobs):
        jobs = list(jobs); todo = [j for j in jobs if not os.path.exists(file(j))]
        for n, some in ((2, [j for j in todo if weight(j) < 3e8]), (1, [j for j in todo if weight(j) >= 3e8])):
            print(len(some), 'squares,', n, 'at a time', flush=True); start = time.time()
            with mp.get_context('fork').Pool(n, maxtasksperchild=1) as pool:
                for i, _ in enumerate(pool.imap_unordered(run, some)):
                    if i % 10 == 9: print(i + 1, round(time.time() - start), 's', flush=True)
        return (pickle.load(open(file(j), 'rb')) for j in jobs)
def extract(gdb, out):
    if os.path.exists(cache + '/done'): return
    real(gdb, out); open(cache + '/done', 'w').close()
if __name__ == '__main__':
    b.extract = extract; b.ProcessPoolExecutor = Pool
    b.tempfile.TemporaryDirectory = lambda: contextlib.nullcontext(cache)
    if sys.argv[2] == 'squares':
        base = b.level_ground(cache); jobs = []
        for s in sys.argv[3:]:
            x, y = map(int, s.split(',')); far = max(abs(-b.HALF + (v + .5) * b.SQUARE) for v in (x, y))
            jobs.append((cache, base, x, y, 5. if far < b.NEAR else 10.))
        print(sum(r is not None for r in Pool(1).map(run, jobs)), 'squares', key)
    else: b.main(*sys.argv[2:])
