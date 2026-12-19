"""Generate the three manuscript figures from archived calculations."""
import argparse,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'svg.hashsalt':'massive-de-sitter-v1','font.family':'DejaVu Sans','font.size':9,
                     'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#223544'})
navy,teal,rust='#23384b','#15746d','#aa483d'
def fig():return plt.subplots(figsize=(6.25,2.50),layout='constrained')
def save(f,p,title):
    f.savefig(p,format='svg',metadata={'Date':None,'Title':title},bbox_inches='tight');plt.close(f)
    p.write_text('\n'.join(line.rstrip() for line in p.read_text().splitlines())+'\n')
def render(out):
    root=Path(__file__).resolve().parents[1]/'results'
    def get(key):return json.loads((root/('massive-'+key+'.json')).read_text())
    f,ax=fig();data=get('ratio')['values'];x=np.array([float(k['t']) for k in data]);y=[k['t_stress'] for k in data]
    ax.plot(x,y,'o-',ms=3,color=navy,lw=1.5,label='Exact digamma evaluation')
    ax.axhline(74/63,c=teal,ls='--',lw=1.2,label='Heavy-field limit, 74/63')
    ax.axvline(14691200000002.25,c=rust,lw=1.2)
    ax.annotate('published candidate',(14691200000002.25,.55),xytext=(2,.1),textcoords='offset points',color=rust,fontsize=8,rotation=90,va='center')
    ax.set(xscale='log',xlabel='Squared mass divided by squared expansion rate,  t',ylabel='Scaled stress,  t S',ylim=(-.04,1.7))
    ax.grid(axis='y',alpha=.16);ax.legend(loc='upper right',frameon=False,fontsize=7.5)
    save(f,out/'massive-residual.svg','A vanishing residual can hide a finite stress')
    f,ax=fig();d=get('pole')['grid'][2];ws=[];v=[];u=[]
    for a in d['shifts']:
        for k in a['roots']:
            w=float(a['w']);H=float(k['H_over_Hcritical'])
            (ws if 'width_over_zero_mode' in k else u).append(w if 'width_over_zero_mode' in k else (w,H))
            if 'width_over_zero_mode' in k:v.append(H)
    ax.plot(ws,v,'o',color=teal,ms=5,label='Near the infrared pole')
    ax.plot([a[0] for a in u],[a[1] for a in u],'s',color=navy,ms=5,label='Second solution')
    ax.axvline(1,color=rust,ls='--',lw=1);ax.axhline(1,color=teal,alpha=.28,lw=1)
    ax.text(1.04,.58,'near-pole branch ends',fontsize=7.5,color=rust,rotation=90)
    ax.set(xscale='symlog',xlim=(-11,2),ylim=(.48,1.08),xlabel='Added vacuum density in critical-density units,  w',ylabel='H / H critical')
    ax.set_xticks([-9,-1,0,.5,1,2],['−9','−1','0','0.5','1','2'])
    ax.legend(loc='lower left',fontsize=7.5,frameon=False)
    save(f,out/'massive-infrared.svg','One added source can admit two stationary curvatures')
    f,ax=fig();rows=get('stability')['tests'];order=[3,2,5,0,4,1]
    labels=['Exact compensation','Single unstable field','Two mixed, unstable','Uncoupled field','Three mixed, stable','Single stable field']
    vals=[rows[i]['relative_to_Einstein'] for i in order];ys=np.arange(len(vals))
    ax.hlines(ys,0,vals,colors=[rust]*3+[navy]+[teal]*2,lw=2.5)
    ax.scatter(vals,ys,c=[rust]*3+[navy]+[teal]*2,zorder=3,s=22);ax.axvline(1,c=navy,ls='--',lw=1)
    ax.set_yticks(ys,labels);ax.set(xlim=(-.05,1.66),xlabel='Curvature response relative to Einstein gravity at the same tensor Planck mass')
    ax.grid(axis='x',alpha=.12);ax.tick_params(axis='y',length=0)
    save(f,out/'massive-response.svg','Stable stationary fields amplify the curvature response')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory',type=Path);a=p.parse_args();render(a.directory)
