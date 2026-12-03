# Authors: João Cruz (xcruzjo00) and Tiago Santos (xsantot00)

import argparse, hashlib, json, os, platform, random, statistics, subprocess, tempfile
from pathlib import Path
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
ALGORITHMS = ("greedy", "path-growing")
BINARY = ROOT / "build" / "matching"


def write_graph(path, vertices, edges):
    with path.open("w") as file:
        file.write(f"{vertices} {len(edges)}\n")
        for u, v, weight in edges:
            file.write(f"{u} {v} {weight}\n")


def run_matching(algorithm, path):
    output = subprocess.run(
        [str(BINARY), algorithm, str(path)], check=True, capture_output=True, text=True,
    )
    return json.loads(output.stdout)


def validate_matching(result, edges):
    used = set()
    weight = 0
    for edge_id in result["edge_ids"]:
        if not 0 <= edge_id < len(edges):
            raise ValueError(f"Invalid edge ID: {edge_id}")
        u, v, value = edges[edge_id]
        if u in used or v in used:
            raise ValueError("2 selected edges share a vertex")
        used.update((u, v))
        weight += value
    if weight != result["weight"]:
        raise ValueError(f"Expected matching weight {weight}, got {result['weight']}")


def exact_weight(vertices, edges):
    adjacency = [[] for _ in range(vertices)]
    for u, v, weight in edges:
        adjacency[u].append((v, weight))
        adjacency[v].append((u, weight))

    @lru_cache(maxsize=None)
    def best(remaining):
        if not remaining:
            return 0
        first_bit = remaining & -remaining
        u = first_bit.bit_length() - 1
        without_u = remaining ^ first_bit
        optimum = best(without_u)
        for v, weight in adjacency[u]:
            partner_bit = 1 << v
            if without_u & partner_bit:
                optimum = max(optimum, weight + best(without_u ^ partner_bit))
        return optimum

    return best((1 << vertices) - 1)


def make_graph(n, model, parameter, distribution, seed):
    rng=random.Random(seed)
    if model=='random':
        total=n*(n-1)//2
        count=round(parameter*total)
        pairs=set()
        # Sample unique vertex pairs.
        while len(pairs)<count:
            u,v=rng.sample(range(n),2)
            pairs.add((min(u,v),max(u,v)))
        pairs=sorted(pairs)
    elif model=='sparse':
        count=min(round(parameter*n/2),n*(n-1)//2)
        pairs=set()
        while len(pairs)<count:
            u,v=rng.sample(range(n),2); pairs.add((min(u,v),max(u,v)))
        pairs=sorted(pairs)
    elif model=='path': pairs=[(u,u+1) for u in range(n-1)]
    elif model=='cycle': pairs=[(u,u+1) for u in range(n-1)]+[(0,n-1)]
    elif model=='star': pairs=[(0,v) for v in range(1,n)]
    elif model=='disconnected':
        pairs=[(u,v) for u in range(n) for v in range(u+1,n) if u//3==v//3]
    elif model=='hub':
        pairs=[(u,v) for u in range(n) for v in range(u+1,n) if u<2 or v==u+1]
    else: raise ValueError(f"Unknown graph model: {model}")
    def weight():
        if distribution=='uniform': return rng.randint(1,100)
        if distribution=='equal': return 10
        return 1000 if rng.random()<.1 else rng.randint(1,10)
    edges=[(u,v,weight()) for u,v in pairs]
    rng.shuffle(edges)  # Input order breaks weight ties.
    return edges


def instances():
    seed_rng=random.Random(20261201)
    for n in [128,256,512,1024,2048]:
        for model,p in [('random',.02),('random',.15),('sparse',4),('sparse',16)]:
            for k in range(5):
                yield dict(suite='scaling',n=n,model=model,parameter=p,distribution='uniform',seed=seed_rng.getrandbits(32))
    for n in [10,14,18]:
        for p in [.15,.5,.9]:
            for distribution in ['uniform','equal','skewed']:
                for k in range(5):
                    yield dict(suite='quality',n=n,model='random',parameter=p,distribution=distribution,seed=seed_rng.getrandbits(32))
    for model in ['path','cycle','star','disconnected','hub']:
        for distribution in ['uniform','equal','skewed']:
            for k in range(5):
                yield dict(suite='structured',n=18,model=model,parameter=0,distribution=distribution,seed=seed_rng.getrandbits(32))


def environment():
    cpu = platform.machine()
    try:
        result = subprocess.run(
            ['/usr/sbin/system_profiler', 'SPHardwareDataType', '-json'],
            capture_output=True, text=True, timeout=20,
        )
        hardware = json.loads(result.stdout)['SPHardwareDataType'][0]
        cpu = hardware.get('chip_type', hardware.get('cpu_type', cpu))
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired):
        pass
    compiler = subprocess.run(
        [os.environ.get('CXX', 'c++'), '--version'], capture_output=True, text=True,
    ).stdout.splitlines()[0]
    return dict(os=platform.platform(), cpu=cpu, compiler=compiler,
                compile_flags='-O2 -Wall -Wextra -Wpedantic -std=c++17')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'experiments/data/experiments.json')
    parser.add_argument('--repeats',type=int,default=7)
    args=parser.parse_args()
    if args.repeats<1: parser.error('Repeats must be positive')
    results=[]
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/'graph.txt'
        for index,spec in enumerate(instances()):
            edges=make_graph(spec['n'],spec['model'],spec['parameter'],spec['distribution'],spec['seed'])
            write_graph(path,spec['n'],edges)
            optimum=exact_weight(spec['n'],edges) if spec['n']<=20 else None
            record=dict(spec,edges=len(edges),graph_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),optimum=optimum,algorithms={})
            for algorithm in ALGORITHMS: validate_matching(run_matching(algorithm,path),edges)
            timings={a:[] for a in ALGORITHMS}; answers={}
            # Alternate the execution order.
            for repeat in range(args.repeats):
                order=ALGORITHMS if (index+repeat)%2==0 else tuple(reversed(ALGORITHMS))
                for algorithm in order:
                    r=run_matching(algorithm,path); validate_matching(r,edges)
                    if optimum is not None: assert r['weight']<=optimum and 2*r['weight']>=optimum
                    if algorithm in answers: assert answers[algorithm]==r['weight']
                    answers[algorithm]=r['weight']; timings[algorithm].append(r['elapsed_ns'])
            for a in ALGORITHMS:
                record['algorithms'][a]=dict(weight=answers[a],raw_ns=timings[a],median_ns=statistics.median(timings[a]),fraction_of_optimum=answers[a]/optimum if optimum else None)
            results.append(record)
            if (index+1)%25==0: print('Measured',index+1,'graphs',flush=True)
    document=dict(protocol=dict(master_seed=20261201,repeats=args.repeats,warmups=1),environment=environment(),graphs=results)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    header=json.dumps({k:v for k,v in document.items() if k!='graphs'},indent=2)
    payload=header[:-2]+',\n  \"graphs\": [\n'+',\n'.join('    '+json.dumps(g,separators=(',',':')) for g in results)+'\n  ]\n}\n'
    args.output.write_text(payload)
    print('Saved',len(results),'graphs to',args.output)

if __name__=='__main__': main()
