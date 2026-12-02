# Authors: João Cruz e Tiago Santos.
"""Check reproducibility, adversarial examples and the small exact reference."""
import itertools, random, tempfile, unittest
from pathlib import Path
from scripts.run_experiments import make_graph, instances
from scripts.benchmark import ALGORITHMS, exact_weight, run_matching, validate_matching, write_graph

class ExperimentTests(unittest.TestCase):
    def test_seed_and_simple_graph_contract(self):
        for model,p in [('random',.5),('sparse',4),('path',0),('cycle',0),('star',0),('hub',0),('disconnected',0)]:
            for dist in ['uniform','equal','skewed']:
                edges=make_graph(18,model,p,dist,321)
                self.assertEqual(edges,make_graph(18,model,p,dist,321))
                self.assertEqual(len(edges),len({(u,v) for u,v,w in edges}))
                self.assertTrue(all(0<=u<v<18 and w>0 for u,v,w in edges))
        self.assertEqual(len(list(instances())),310)
        self.assertEqual(len(make_graph(128,'sparse',4,'uniform',0)),256)

    def test_exact_reference_against_edge_subset_enumeration(self):
        rng=random.Random(921)
        for _ in range(12):
            edges=[(u,v,rng.randint(1,20)) for u,v in rng.sample(list(itertools.combinations(range(7),2)),9)]
            optimum=0
            for mask in range(1<<len(edges)):
                selected=[e for i,e in enumerate(edges) if mask&(1<<i)]
                endpoints=[v for u,v,w in selected for v in (u,v)]
                if len(endpoints)==len(set(endpoints)):
                    optimum=max(optimum,sum(w for u,v,w in selected))
            self.assertEqual(exact_weight(7,edges),optimum)

    def test_known_counterexamples_and_general_graphs(self):
        cases=[(4,[(0,1,100),(1,2,101),(2,3,100)],(101,200)),
               (5,[(0,1,1),(2,3,1),(3,4,100)],(101,100)),
               (3,[(0,1,5),(1,2,6),(0,2,7)],(7,7)),
               (2,[(0,1,3),(0,1,9)],(9,9))]
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'graph.txt'
            for n,edges,expected in cases:
                write_graph(path,n,edges)
                for a,w in zip(ALGORITHMS,expected):
                    result=run_matching(a,path); validate_matching(result,edges)
                    self.assertEqual(result['weight'],w)
                    self.assertGreaterEqual(2*w,exact_weight(n,edges))

if __name__=='__main__': unittest.main()
