"""Plot the two correlated individual-source contrasts and the disallowed optical region."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.ticker import MultipleLocator
ROOT=Path(__file__).resolve().parents[1]
def draw():
    g=json.loads((ROOT/'results/optical-guard.json').read_text())
    B=json.loads((ROOT/'results/optical-boundary.json').read_text())
    f,ax=plt.subplots(figsize=(6.0,3.75),layout='constrained')
    mu=np.array(g['means_mag']);C=np.array(g['covariance_mag2']);cut=np.array(g['caps_at_one_pc_mag'])
    xx=np.linspace(0,2*np.pi,501);unit=np.stack([np.cos(xx),np.sin(xx)]);s=g['simultaneous_99_radius']
    xy=mu[:,None]+s*np.linalg.cholesky(C)@unit
    ax.set_xlim(-.055,.48);ax.set_ylim(-.075,.74)
    ax.axvspan(-.06,cut[0],color='#eecebe',alpha=.9,zorder=0)
    ax.fill_between([cut[0],.48],[-.075]*2,[cut[1]]*2,color='#eecebe',alpha=.9,zorder=0)
    ax.axvline(cut[0],color='#915b49',linewidth=.9);ax.axhline(cut[1],color='#915b49',linewidth=.9)
    ax.fill(xy[0],xy[1],color='#d5e7ed',edgecolor='#235469',linewidth=1.4)
    ax.scatter(*mu,color='#173b4f',s=27,zorder=3)
    ax.annotate('Pantheon',mu,xytext=(-10,13),textcoords='offset points',ha='center',fontsize=10,color='#173b4f')
    ax.annotate('99% joint region', xy=(.367,.615), xytext=(.462,.696),
                ha='right', fontsize=8, color='#235469',
                arrowprops=dict(arrowstyle='-', color='#235469', linewidth=.6))
    ax.text(.07,-.045,'First-excursion model',fontsize=8,color='#743f31')
    ax.set_xlabel('Low minus high distance shape  (mag)');ax.set_ylabel('Outer minus guard log distance  (mag)')
    ax.spines[['right','top']].set_visible(False);ax.tick_params(labelsize=8,colors='#364951')
    ax.set_axisbelow(True);ax.yaxis.set_major_locator(MultipleLocator(.2))
    assert min(g['nearest_halfspace_d2'])>g['critical_d2'] and B['all_cases_excluded_at_foreground_floor']
    plt.rcParams['svg.hashsalt']='IC-optical-guard-20261129'
    file=ROOT.parent/'whitepaper/figures/optical-horizon.png';file.parent.mkdir(parents=True,exist_ok=True)
    f.savefig(file,metadata={'Date':None});plt.close(f)
    file.write_text('\n'.join(l.rstrip() for l in file.read_text().splitlines())+'\n')
if __name__=='__main__':draw()
