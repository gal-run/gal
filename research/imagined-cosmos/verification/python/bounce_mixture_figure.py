"""Plot the independently integrated matched-bounce trajectories and the exact decic family."""
import argparse
import json
from fractions import Fraction
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from bounce_mixture import trajectories


def draw(results, output):
    j=json.loads(results.read_text())
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,
                         'axes.spines.right':False,'svg.hashsalt':'imagined-cosmos-bounce-mixtures'})
    fig,axes=plt.subplots(1,2,figsize=(8.2,3.25),layout='constrained')
    blue='#234A68'
    gold='#A94D2D'
    times=np.linspace(.002,.06,80)
    curves=[]
    for name in ('pure_sextic','positive_octic'):
        row=j[name]
        sim=trajectories([1,2],[1,2],Fraction(row['sextic']),Fraction(row['octic']),1,1,times)
        curves.append(np.asarray(sim['volume_scalar_clock']))
    axes[0].plot(times,(curves[1]-curves[0])*1e6,color=blue,lw=2.5,label='Integrated radial equations')
    end=times<=.035
    diff=float(Fraction(j['curvature_fourth_difference']))/2
    axes[0].plot(times[end],1e6*diff*times[end]**6/720,'--',color=gold,label='Sixth-order prediction')
    axes[0].axhline(0,color='0.6',linewidth=.6)
    axes[0].set(title='Matched bounce curvatures',xlabel='Proper time (model units)',
                ylabel='Octic minus sextic volume (ppm of initial volume)')
    axes[0].legend(frameon=False,fontsize=8,loc='lower left')
    x=np.linspace(1,2,120)
    for row in j['decic_family']['cases']:
        e=float(Fraction(row['decic']))
        axes[1].plot(x,-e*(x-1)**3*(6*x*x+3*x+1)/(6*x**3),lw=1.7,
                     color=plt.cm.viridis(.08+.78*e/.04),label=f'{e:.2f}')
    axes[1].set(title='A continuous family of interactions',xlabel='Volume divided by bounce volume',
                ylabel='Change in squared expansion rate (model units)')
    axes[1].legend(title='Decic coefficient',ncol=2,frameon=False,fontsize=8,title_fontsize=8)
    for axis in axes:axis.tick_params(direction='out',length=3,color='#66717A')
    fig.savefig(output,metadata={'Date':None})
    # SVG path continuations use a newline as whitespace.
    output.write_text('\n'.join(line.rstrip() for line in output.read_text().splitlines())+'\n')
    plt.close(fig)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('results',type=Path)
    ap.add_argument('output',type=Path)
    args=ap.parse_args()
    draw(args.results,args.output)
