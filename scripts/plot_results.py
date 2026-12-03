#!/usr/bin/env python3
# Authors: João Cruz and Tiago Santos.
"""Draw the four experiment plots from recorded results."""
import argparse, json, math, statistics
from pathlib import Path
from reportlab.graphics.shapes import Drawing, Line, Circle, String, PolyLine
from reportlab.graphics import renderPDF, renderSVG
from reportlab.lib import colors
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

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--data',type=Path,default=ROOT/'experiments/data/experiments.json');args=ap.parse_args()
    data=json.loads(args.data.read_text());s=summary(data)
    figdir=ROOT/'experiments/figures';figdir.mkdir(parents=True,exist_ok=True)
    figs={'runtime-density':scaling_plot(s,'random',[.02,.15],'Runtime with fixed density'), 'runtime-sparse':scaling_plot(s,'sparse',[4,16],'Runtime with linear edge growth'), 'quality-distributions':quality_plot(s),'quality-families':family_plot(s)}
    for name,d in figs.items():
        renderPDF.drawToFile(d,str(figdir/(name+'.pdf')));renderSVG.drawToFile(d,str(figdir/(name+'.svg')))
    print('Saved four plots as PDF and SVG in',figdir)

if __name__=='__main__': main()
