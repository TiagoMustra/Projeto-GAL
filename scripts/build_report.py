#!/usr/bin/env python3
# Authors: João Cruz and Tiago Santos.
"""Build the report and figures."""
import argparse, json, math, statistics
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.graphics.shapes import Drawing, Line, Circle, String, Rect, PolyLine
from reportlab.graphics import renderPDF, renderSVG
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Preformatted
from reportlab.lib.enums import TA_LEFT
ROOT=Path(__file__).resolve().parents[1]
BLUE=colors.HexColor('#14628E'); GREEN=colors.HexColor('#09806B'); INK=colors.HexColor('#102C47'); GRAY=colors.HexColor('#657487')
ALG=['greedy','path-growing']; NAMES=['Greedy','Path Growing']; COL=[BLUE,GREEN]

def med(values): return statistics.median(values)
def means(gs,a): return statistics.mean(g['algorithms'][a]['fraction_of_optimum'] for g in gs)
def summary(data):
    out=dict(environment=data['environment'],protocol=data['protocol'],scaling=[],quality=[],families=[],counts={})
    for model,p in [('random',.02),('random',.15),('sparse',4),('sparse',16)]:
        for n in [128,256,512,1024,2048]:
            gs=[g for g in data['graphs'] if g['suite']=='scaling' and g['model']==model and g['parameter']==p and g['n']==n]
            row=dict(model=model,parameter=p,n=n,m=gs[0]['edges'],algorithms={})
            for a in ALG:
                vs=[g['algorithms'][a]['median_ns']/1e6 for g in gs]
                row['algorithms'][a]=dict(median_ms=med(vs),min_ms=min(vs),max_ms=max(vs))
            out['scaling'].append(row)
    for suite in ['scaling','quality','structured']:
        gs=[g for g in data['graphs'] if g['suite']==suite]
        out['counts'][suite]=dict(graphs=len(gs),greedy_wins=sum(g['algorithms'][ALG[0]]['weight']>g['algorithms'][ALG[1]]['weight'] for g in gs),path_wins=sum(g['algorithms'][ALG[0]]['weight']<g['algorithms'][ALG[1]]['weight'] for g in gs),ties=sum(g['algorithms'][ALG[0]]['weight']==g['algorithms'][ALG[1]]['weight'] for g in gs))
    for dist in ['uniform','equal','skewed']:
        gs=[g for g in data['graphs'] if g['suite']=='quality' and g['distribution']==dist]
        out['quality'].append(dict(distribution=dist,count=len(gs),algorithms={a:dict(mean=means(gs,a),minimum=min(g['algorithms'][a]['fraction_of_optimum'] for g in gs)) for a in ALG}))
    for family in ['path','cycle','star','disconnected','hub']:
        gs=[g for g in data['graphs'] if g['suite']=='structured' and g['model']==family]
        out['families'].append(dict(family=family,count=len(gs),algorithms={a:dict(mean=means(gs,a),minimum=min(g['algorithms'][a]['fraction_of_optimum'] for g in gs)) for a in ALG}))
    return out

def label(d,x,y,text,size=8,color=INK,anchor='start'):
    d.add(String(x,y,text,fontName='Helvetica',fontSize=size,fillColor=color,textAnchor=anchor))

def scaling_plot(s,model,params,title):
    d=Drawing(510,218)
    label(d,0,205,title,11,INK)
    for j,p in enumerate(params):
        left=45+j*255; bottom=39; width=194; height=132
        rs=[r for r in s['scaling'] if r['model']==model and r['parameter']==p]
        values=[r['algorithms'][a][k] for r in rs for a in ALG for k in ['min_ms','max_ms']]
        lo=10**math.floor(math.log10(min(values))); hi=10**math.ceil(math.log10(max(values)))
        X=lambda n:left+math.log2(n/128)/4*width
        Y=lambda v:bottom+(math.log10(v)-math.log10(lo))/(math.log10(hi)-math.log10(lo))*height
        for power in range(round(math.log10(lo)),round(math.log10(hi))+1):
            y=Y(10**power); d.add(Line(left,y,left+width,y,strokeColor=colors.HexColor('#DBE3EA'),strokeWidth=.5)); label(d,left-5,y-3,f'{10**power:g}',7,GRAY,'end')
        for n in [128,256,512,1024,2048]: label(d,X(n),bottom-13,str(n),7,GRAY,'middle')
        label(d,left+width/2,bottom-27,'Vertices n',8,GRAY,'middle'); label(d,left,bottom+height+14,f'density {p:g}' if model=='random' else f'm = {p//2}n (mean degree {p})',9)
        for a,c,name in zip(ALG,COL,NAMES):
            points=[]
            for r in rs:
                v=r['algorithms'][a]; x=X(r['n']); y=Y(v['median_ms']); points.extend([x,y])
                d.add(Line(x,Y(v['min_ms']),x,Y(v['max_ms']),strokeColor=c,strokeWidth=1)); d.add(Circle(x,y,2.4,fillColor=c,strokeColor=c))
            d.add(PolyLine(points,strokeColor=c,strokeWidth=1.5))
    label(d,1,184,'ms',8,GRAY)
    for i,(name,c) in enumerate(zip(NAMES,COL)):
        d.add(Line(145+i*130,8,162+i*130,8,strokeColor=c,strokeWidth=2));label(d,168+i*130,5,name,8)
    return d

def quality_plot(s):
    d=Drawing(510,188); label(d,0,176,'Quality against the exact optimum',11)
    cats=s['quality']; left=48; bottom=33; width=420; height=116
    Y=lambda v:bottom+(v-.45)/.6*height
    for v in [.5,.6,.7,.8,.9,1.0]:
        y=Y(v);d.add(Line(left,y,left+width,y,strokeColor=colors.HexColor('#DCE4EB'),strokeWidth=.5));label(d,left-8,y-3,f'{v:.1f}',8,GRAY,'end')
    for i,row in enumerate(cats):
        x=left+70+i*140
        for j,(a,c) in enumerate(zip(ALG,COL)):
            r=row['algorithms'][a]; xx=x+(j-.5)*24
            d.add(Line(xx,Y(r['minimum']),xx,Y(r['mean']),strokeColor=c,strokeWidth=1.5));d.add(Circle(xx,Y(r['mean']),3.4,fillColor=c,strokeColor=c));d.add(Line(xx-4,Y(r['minimum']),xx+4,Y(r['minimum']),strokeColor=c,strokeWidth=1.5))
        label(d,x,18,row['distribution'],9,INK,'middle')
    label(d,48,1,'Dots: mean weight / OPT. Lower caps: minimum. 45 graphs per distribution.',8,GRAY)
    return d

def family_plot(s):
    d=Drawing(510,168);label(d,0,157,'Structured graphs: mean weight / OPT',11)
    left=45;bottom=32;width=430;height=99;Y=lambda v:bottom+(v-.45)/.6*height
    for v in [.5,.75,1.]:
        d.add(Line(left,Y(v),left+width,Y(v),strokeColor=colors.HexColor('#DCE4EB'),strokeWidth=.5));label(d,left-8,Y(v)-3,f'{v:g}',8,GRAY,'end')
    for i,row in enumerate(s['families']):
        x=left+43+i*86
        for j,(a,c) in enumerate(zip(ALG,COL)):
            d.add(Circle(x+(j-.5)*16,Y(row['algorithms'][a]['mean']),3.6,fillColor=c,strokeColor=c))
        name='disconn.' if row['family']=='disconnected' else row['family'];label(d,x,17,name,8,INK,'middle')
    label(d,45,1,'15 graphs per family. Blue: Greedy. Green: Path Growing.',8,GRAY)
    return d

def report(data,s,figs,path):
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Body',fontName='Helvetica',fontSize=9.4,leading=12,spaceAfter=6,textColor=INK))
    styles.add(ParagraphStyle(name='H',fontName='Helvetica-Bold',fontSize=14,leading=18,spaceAfter=10,spaceBefore=5,textColor=INK))
    styles.add(ParagraphStyle(name='SmallBody',parent=styles['Body'],fontSize=8,leading=10.4,spaceAfter=5))
    styles.add(ParagraphStyle(name='CodeSmall',fontName='Courier',fontSize=8,leading=10,spaceAfter=8))
    story=[]
    def p(t,small=False): story.append(Paragraph(t,styles['SmallBody' if small else 'Body']))
    def h(t): story.append(Paragraph(t,styles['H']))
    def table(rows,widths=None):
        wrapped=[[Paragraph(str(v),styles['SmallBody']) for v in row] for row in rows]
        t=Table(wrapped,colWidths=widths,repeatRows=1,hAlign='LEFT'); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#EAF0F5')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,-1),.4,colors.HexColor('#D7E0E7')),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]));story.append(t);story.append(Spacer(1,8))
    h('General Weighted Matching: Greedy versus Path Growing')
    p('<b>GALe, Topic 10</b> | João Cruz (xcruzjo00), Tiago Santos (xsanto00)<br/>Experimental report, 1 December 2026')
    p('<b>Abstract.</b> We compare two deterministic approximation algorithms for maximum-weight matching in general undirected graphs. Both guarantee at least half the optimal weight. Greedy sorts edges, whereas Path Growing scans adjacency lists along vertex-disjoint paths. We run a paired study on 310 seeded input instances, including 100 scaling instances and 210 small instances with exact reference weights. The measurements expose a workload-dependent trade-off: sorting can cost more on dense inputs, while avoiding sorting does not guarantee better solution weight. Every reported result comes from a validated execution of the supplied C++17 implementation.')
    h('1. Problem and algorithm selection')
    p('For an undirected graph G=(V,E), with n vertices, m edges and positive integer weights w(e), a matching M is a subset of edges with no shared endpoints. We maximise w(M), the sum of its edge weights. We allow unmatched vertices, disconnected graphs and odd cycles. This is maximum weight, rather than maximum cardinality or perfect matching. The experiments use simple graphs. The reader also accepts parallel edges and rejects self-loops.')
    p('Greedy and Path Growing provide a controlled comparison: the same problem variant, the same worst-case factor 1/2, but different edge-selection mechanisms and asymptotic costs. This isolates the practical cost of sorting and the effect of local path decisions. We keep the original two algorithms rather than expand the implementation scope during the experiment. Two algorithms satisfy the topic requirement. This choice is our technical decision; lecturer approval is not asserted.')
    table([['Approach','Scope and reason for inclusion/exclusion'],['Greedy','Implemented. A simple sorted baseline, O(n + m log m).'],['Path Growing [1]','Implemented. A linear-time 1/2 approximation with a different traversal strategy.'],['Blossom / primal-dual [3]','An exact general-graph alternative. The documented NetworkX implementation is O(n cubed). We do not implement or time it.'],['Preis [2]','A linear-time locally heaviest-edge 1/2 approximation. It would add another method with the same bound.'],['Local improvement [4]','Can approach a 2/3 guarantee for fixed epsilon. More involved augmentation rules would broaden the study.']],[120,390])
    p('The subset dynamic program used as a small-graph reference is exact but exponential. It validates solution quality without serving as a scalable third competitor. In contrast, the general matching problem itself has polynomial-time exact algorithms [3,4].')
    p('<b>Worked example.</b> On the four-vertex path with weights 4,7,4, Greedy selects the middle edge and obtains 7. Path Growing starts at vertex 0, places the outer edges in one candidate and the middle edge in the other, and obtains 8, which is optimal. Neither method universally dominates the other.')
    p('<b>Input instances and repetitions.</b> A seed determines the generated input, including weights and edge order. Different seeds usually produce different random graphs. For the structured families, the topology stays fixed. With equal weights, the five seeds only change edge order, so those cases test tie-breaking sensitivity rather than independent topologies. The seven timing repetitions reuse the same input. Both C++ algorithms are deterministic: repeated runs should keep the matching and its weight, while elapsed times can vary with system load and execution conditions.')
    story.append(PageBreak())
    h('2. Algorithms, guarantees and implementation')
    p('<b>Greedy.</b> Sort edge IDs by decreasing weight, with increasing input ID as a deterministic tie-break. Scan this order and accept an edge only when both endpoints are unused. The used-vertex array maintains feasibility. Accepted edges form a maximal matching, but can miss a heavier combination.')
    story.append(Preformatted('order := edge IDs sorted by (-weight, ID)\nused := false for every vertex; M := empty\nfor e=(u,v) in order:\n    if not used[u] and not used[v]:\n        add e to M; used[u] := used[v] := true\nreturn M',styles['CodeSmall']))
    p('<b>Greedy guarantee.</b> Assign each edge of an optimal matching to the first accepted Greedy edge that blocks it, or to itself if selected. The assigned edge is no heavier than its blocker, since the blocker appears first in sorted order. Each Greedy edge receives at most two optimal edges, one per endpoint. Therefore OPT is at most twice the Greedy weight. The path k,k+1,k approaches the factor 1/2 as k grows.')
    p('<b>Path Growing.</b> Build adjacency lists of edge IDs. Start from the lowest-numbered unprocessed vertex. At each step select the heaviest edge to an unprocessed neighbour, alternate its assignment between candidates A and B, mark the current vertex processed and advance. Ties keep the first eligible input edge. The implementation resets the candidate index at each new path and returns the heavier global candidate, choosing A in a tie.')
    story.append(Preformatted('A := empty; B := empty; removed := false\nfor start := 0 .. n-1:\n    current := start; i := 0\n    while not removed[current]:\n        removed[current] := true\n        e := heaviest edge to an unremoved neighbour\n        if e does not exist: break\n        add e to candidate[i]; i := 1-i\n        current := the other endpoint of e\nreturn heavier(A,B)',styles['CodeSmall']))
    p('<b>Validity and bound.</b> Alternation separates incident path edges between the candidates. Removal prevents revisiting vertices, and different paths are vertex-disjoint. For the weight bound, assign each optimal edge to its first processed endpoint. Whenever such an edge remains available, the selected outgoing edge is at least as heavy. Distinct optimal edges charge distinct processing steps. Thus w(A)+w(B) is at least OPT, and the heavier candidate has weight at least OPT/2 [1,2]. Resetting the index per disjoint path preserves this argument.')
    table([['Implementation','Time','Auxiliary space'],['Greedy','O(n + m log m)','O(n+m)'],['Path Growing','O(n+m)','O(n+m)'],['Exact subset reference (simple graphs)','O(n times 2^n)','O(2^n + n+m)']],[175,170,165])
    p('Each adjacency list is scanned once, so nested loops in Path Growing total O(n+m). The exact reference chooses the first remaining vertex u, compares leaving u unmatched against pairing it with each available neighbour, and caches the best value for each remaining-vertex bitmask. Matching totals use 64-bit integers. Input weights use 32-bit int on the measured platform.')
    p('<b>Implementation limitation.</b> Global candidate selection can discard a useful edge in another component. For edges (0,1,1), (2,3,1), (3,4,100), Path Growing returns 100 while Greedy and OPT give 101. This Path Growing result is not maximal, yet satisfies its stated bound. Selecting the best candidate per path is a possible future variant, not part of our measured implementation.',True)
    story.append(PageBreak())
    h('3. Experimental method and runtime results')
    e=s['environment'];p(f"Measurements used {escape(e['cpu'])}, {escape(e['memory'])}, {escape(e['os'])}, Apple clang 21.0.0, C++17 with -O2 -Wall -Wextra -Wpedantic, Python {e['python']} and MacOSX26.5.sdk. We do not claim measurements on Merlin. The local default SDK 27.0 produced linker errors, so the build explicitly selected the installed 26.5 SDK.")
    p('The master seed is 20261201. Scaling uses n=128,256,512,1024,2048, five instances per configuration, two fixed densities (0.02 and 0.15) and two sparse regimes (m=2n and m=8n). These 100 graphs use uniform integer weights 1..100. Small random graphs use n=10,14,18, densities 0.15,0.5,0.9 and three weight laws, with five seeds per configuration (135 graphs). Another 75 graphs cover paths, cycles, stars, disjoint triangles and two-hub graphs, all with n=18.')
    p('Weights are uniform in 1..100, equal to 10, or skewed: weight 1000 with probability 0.1 and otherwise uniform in 1..10. Input order is seeded and shuffled. Graphs are sampled without replacement. Sparse generation avoids constructing a quadratic list of candidate pairs. Seeds and graph SHA-256 digests allow regeneration.')
    p('For each graph, both algorithms receive identical input. One untimed warm-up precedes seven measured runs per algorithm. Execution order alternates. The C++ steady clock covers the algorithm call, including sorting or adjacency construction, but excludes file input, process start-up and output. We aggregate each graph by the median of seven durations. Figure points are medians across five graph medians; vertical bars show the minimum and maximum of those five values. These bars describe input variation, not confidence intervals.')
    story.append(figs['runtime-density']);story.append(figs['runtime-sparse'])
    p('Figure 1. Runtime on fixed-density graphs (top) and sparse graphs (bottom). Both axes use logarithmic spacing. Fixed density makes m grow quadratically with n; linearity in n+m therefore does not imply linear growth against n.',True)
    r=[r for r in s['scaling'] if r['model']=='random' and r['parameter']==.15 and r['n']==2048][0]
    g=r['algorithms']['greedy']['median_ms'];pg=r['algorithms']['path-growing']['median_ms']
    p(f'At n=2048 and density 0.15, Greedy takes {g:.3f} ms and Path Growing {pg:.3f} ms, a {g/pg:.2f}x ratio. For sparse m=2n at n=2048, Greedy is faster. Adjacency allocation and scanning can outweigh the saved sorting cost at smaller edge counts. These observations support a workload-dependent crossover, not a universal runtime ranking.',True)
    story.append(PageBreak())
    h('4. Solution quality and controlled counterexamples')
    p('All 210 small graphs have independently computed exact reference weights. The reported quality is returned weight divided by OPT. We also compare paired weights directly, including large graphs where OPT is unknown. Every run checks edge IDs, disjoint endpoints and the claimed weight sum. Where an exact value exists, we assert weight <= OPT and 2 times weight >= OPT.')
    story.append(figs['quality-distributions']);story.append(figs['quality-families'])
    table([['Small random graphs (45 per law)','Greedy mean / min','Path Growing mean / min']]+[[r['distribution'],f"{r['algorithms']['greedy']['mean']:.3f} / {r['algorithms']['greedy']['minimum']:.3f}",f"{r['algorithms']['path-growing']['mean']:.3f} / {r['algorithms']['path-growing']['minimum']:.3f}"] for r in s['quality']],[230,140,140])
    c=s['counts']['quality']; cs=s['counts']['structured'];sc=s['counts']['scaling']
    p(f"On the 135 small random graphs, Greedy wins {c['greedy_wins']} paired weight comparisons, Path Growing wins {c['path_wins']}, and {c['ties']} tie. On the 75 structured graphs these counts are {cs['greedy_wins']}, {cs['path_wins']} and {cs['ties']}. On the 100 scaling graphs they are {sc['greedy_wins']}, {sc['path_wins']} and {sc['ties']}. The large-graph comparisons only rank these two outputs, because the exact optimum is unavailable there.")
    p('Equal weights change the objective into cardinality up to a constant multiplier. Path Growing has a slightly higher average ratio in that small random subset. With skewed weights, low-weight early choices and path parity can affect which heavy edges land in the returned candidate. Means depend on the chosen families and weight laws; pooling all instances does not establish a general quality guarantee beyond 1/2.')
    table([['Input edges / path weights','Greedy','Path Growing','OPT'],['Path weights 4,7,4','7','8','8'],['Path weights 100,101,100','101','200','200'],['(0,1,1), (2,3,1), (3,4,100)','101','100','101']],[290,70,80,70])
    p('The controlled examples demonstrate both directions of the quality comparison. The second example gives Greedy 101/200 = 0.505, close to its worst-case bound. Random average ratios should never be substituted for a worst-case theorem.',True)
    story.append(PageBreak())
    h('5. Reproduction, validation and conclusions')
    p('<b>Build and execute.</b> A C++17 compiler and Make suffice for the executable. Python 3 runs tests and experiments using only the standard library. The report/figure builder additionally requires ReportLab. The submission archive contains the implementation, tests, experiment runner, measured JSON and this PDF. The full repository also provides optional tools for regenerating figures and this report. The authors are João Cruz and Tiago Santos.')
    story.append(Preformatted('make\nmake test\n./build/matching greedy examples/weighted-path.txt\n./build/matching path-growing examples/weighted-path.txt\npython3 scripts/run_experiments.py',styles['CodeSmall']))
    p('On this Mac, append CPPFLAGS="-isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk" and LDFLAGS with the same value to make. On Merlin, start with make using the available C++17 compiler (for example make CXX=g++). Merlin access was not used, so compatibility there remains to be checked. The normal executable input is n m followed by m lines u v weight, with vertices numbered from 0. The output JSON includes weight, elapsed_ns and zero-based input edge IDs.')
    p('<b>Validation.</b> The five starter integration tests pass. Added tests cover seed reproducibility and simple-graph constraints across all families, the experiment count, controlled counterexamples, odd cycles and parallel edges. An exhaustive enumeration of edge subsets independently checks the exact reference on 12 small inputs. Every measured execution validates feasibility and deterministic weight. All 210 exact-reference cases respect the half-optimum bound. Finite tests support implementation confidence; the mathematical argument supplies the general guarantee.')
    p('<b>Conclusions.</b> The two methods meet the chosen variant and permit a focused comparison. Path Growing removes the sorting term and gives a substantial runtime advantage in our largest dense regime. Greedy remains competitive on very sparse inputs and often returns a higher weight in our sampled graphs. Neither method dominates across all inputs. The strongest lesson is to evaluate runtime and weight separately on paired instances, using an exact baseline only where actually computed.')
    p('<b>Limitations and future work.</b> Timings come from one shared-use Mac without CPU pinning. We retain all seven durations but use only five independent graphs per configuration. Sizes stop at 2048, and exact comparison stops at 18. The study analyses auxiliary space theoretically; it does not measure peak memory. More seeds, different hardware and real data would improve external validity. A per-path candidate choice could improve the current Path Growing implementation. An exact Blossom implementation could extend quality validation, but would need separate correctness and performance evaluation.')
    p('<b>Generative AI assistance.</b> Codex assisted with the initial implementation scaffold and with drafting the graph-generation, experiment and validation scripts, figures, report and presentation. Python generated the 310 seeded input instances reproducibly; the measured timings and matching weights came from actual C++ executions. Verification included compilation, eight integration tests, independent edge-subset checks of the exact reference, regeneration checks of graph hashes, and feasibility and weight checks on measured outputs. These checks do not replace the authors’ review and understanding of the submitted material.')
    h('References')
    refs=[('[1]','D. E. Drake and S. Hougardy. A Simple Approximation Algorithm for the Weighted Matching Problem. Information Processing Letters 85 (2003), 211-213.','https://www.or.uni-bonn.de/~hougardy/paper/maxmatch.pdf'),('[2]','S. Hougardy. Linear Time Approximation Algorithms for Degree Constrained Subgraph Problems. Research Trends in Combinatorial Optimization (2008), 185-200, Section 2.2.','https://www.or.uni-bonn.de/~hougardy/paper/LinAlg.pdf'),('[3]','NetworkX developers. max_weight_matching documentation. Consulted 1 December 2026. Cited for a documented exact general-graph implementation, not used in experiments.','https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.matching.max_weight_matching.html'),('[4]','D. E. Drake and S. Hougardy. A Linear Time Approximation Algorithm for Weighted Matchings in Graphs. ACM Transactions on Algorithms 1(1) (2005), 107-122.','https://www.or.uni-bonn.de/~hougardy/paper/23matching.pdf')]
    for no,text,url in refs:p(f'{no} {escape(text)} <link href="{url}" color="#14628E">Source</link>.',True)
    def page(canvas,doc):
        canvas.saveState();canvas.setStrokeColor(colors.HexColor('#CCD7E1'));canvas.line(42,38,553,38);canvas.setFont('Helvetica',8);canvas.setFillColor(GRAY);canvas.drawString(42,25,'GALe Topic 10 | Cruz and Santos | 1 December 2026');canvas.drawRightString(553,25,str(doc.page));canvas.restoreState()
    doc=SimpleDocTemplate(str(path),pagesize=(595.276,841.89),leftMargin=42,rightMargin=42,topMargin=36,bottomMargin=48,title='General Weighted Matching: Greedy versus Path Growing',author='João Cruz; Tiago Santos')
    doc.build(story,onFirstPage=page,onLaterPages=page)


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--data',type=Path,default=ROOT/'experiments/data/experiments.json');args=ap.parse_args()
    data=json.loads(args.data.read_text());s=summary(data)
    figdir=ROOT/'experiments/figures';figdir.mkdir(parents=True,exist_ok=True)
    figs={'runtime-density':scaling_plot(s,'random',[.02,.15],'Runtime with fixed density'), 'runtime-sparse':scaling_plot(s,'sparse',[4,16],'Runtime with linear edge growth'), 'quality-distributions':quality_plot(s),'quality-families':family_plot(s)}
    for name,d in figs.items():
        renderPDF.drawToFile(d,str(figdir/(name+'.pdf')));renderSVG.drawToFile(d,str(figdir/(name+'.svg')))
    (ROOT/'experiments/data/summary.json').write_text(json.dumps(s,indent=2)+'\n')
    report(data,s,figs,ROOT/'docs/xcruzjo00.pdf')
    print('Built figures, summary and docs/xcruzjo00.pdf')

if __name__=='__main__': main()
