import csv, gzip, os, sys, urllib.request
from collections import defaultdict

YEAR = sys.argv[1] if len(sys.argv) > 1 else "2025"
SEEDS = {"Association_football", "Basketball", "Tennis", "Baseball", "Cricket", "Ice_hockey", "Golf"}
PER_CATEGORY = 10
D = os.path.join("data", YEAR)
os.makedirs(D, exist_ok=True)
months = [f"{YEAR}-{m:02d}" for m in range(1, 13)]

def gz_path(m): return os.path.join(D, f"clickstream-enwiki-{m}.tsv.gz")

def link_rows(m):
    with gzip.open(gz_path(m), "rt", encoding="utf-8") as f:
        for line in f:
            prev, curr, typ, n = line.rstrip("\n").split("\t")
            if typ == "link":
                yield prev, curr, int(n)

for m in months:
    seed_f, pp_f = os.path.join(D, f"seed_{m}.csv"), os.path.join(D, f"pp_{m}.csv")
    if os.path.exists(pp_f):
        continue
    if not os.path.exists(gz_path(m)):
        print("downloading", m, flush=True)
        req = urllib.request.Request(f"https://dumps.wikimedia.org/other/clickstream/{m}/clickstream-enwiki-{m}.tsv.gz", headers={"User-Agent": "clickstream-fetch/1.0"})
        with urllib.request.urlopen(req) as r, open(gz_path(m) + ".tmp", "wb") as out:
            while chunk := r.read(1 << 20):
                out.write(chunk)
        os.replace(gz_path(m) + ".tmp", gz_path(m))
    print("processing", m, flush=True)
    # pass A: rows involving a sport; pages seen with a sport
    cand, seed_rows = set(), []
    for prev, curr, n in link_rows(m):
        if prev in SEEDS or curr in SEEDS:
            seed_rows.append((prev, curr, n))
            cand.add(curr if prev in SEEDS else prev)
    cand -= SEEDS
    with open(seed_f, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["prev", "curr", "n"]); w.writerows(seed_rows)
    # pass B: links among those pages
    with open(pp_f + ".tmp", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["prev", "curr", "n"])
        for prev, curr, n in link_rows(m):
            if prev in cand and curr in cand:
                w.writerow([prev, curr, n])
    os.replace(pp_f + ".tmp", pp_f)

# fixed topics: top pages per sport by clicks with that sport over the year
tot = defaultdict(lambda: defaultdict(int))
for m in months:
    with open(os.path.join(D, f"seed_{m}.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["prev"] in SEEDS: tot[r["curr"]][r["prev"]] += int(r["n"])
            elif r["curr"] in SEEDS: tot[r["prev"]][r["curr"]] += int(r["n"])
cat = {p: max(c.items(), key=lambda kv: kv[1]) for p, c in tot.items() if p not in SEEDS}
topics = {}
for s in sorted(SEEDS):
    top = sorted((p for p, (c, _) in cat.items() if c == s), key=lambda p: -cat[p][1])[:PER_CATEGORY]
    for p in top: topics[p] = (s, cat[p][1])

with open(os.path.join("data", f"topics_{YEAR}.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["page", "category", "activity"])
    for p, (s, a) in topics.items(): w.writerow([p, s, a])

with open(os.path.join("data", f"edges_{YEAR}.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["month", "prev", "curr", "n"])
    for m in months:
        with open(os.path.join(D, f"pp_{m}.csv"), encoding="utf-8") as g:
            for r in csv.DictReader(g):
                if r["prev"] in topics and r["curr"] in topics:
                    w.writerow([m, r["prev"], r["curr"], r["n"]])
# monthly activity per topic: clicks with its category's sport
with open(os.path.join("data", f"activity_{YEAR}.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["month", "page", "activity"])
    for m in months:
        act = defaultdict(int)
        with open(os.path.join(D, f"seed_{m}.csv"), encoding="utf-8") as g:
            for r in csv.DictReader(g):
                for page, other in ((r["prev"], r["curr"]), (r["curr"], r["prev"])):
                    if page in topics and other == topics[page][0]:
                        act[page] += int(r["n"])
        for p in topics:
            w.writerow([m, p, act[p]])
print("done", flush=True)
