"""Read the native temperature/counts harmonic solver with the surveyed transfer normalization."""
from pathlib import Path
import numpy as np,json
from primordial_fit import read,V,OUT,bandmodel
def main():
    score=read(OUT/'primordial-controls.json')['physical_scores'];meta=read(V/'inputs/primordial-isw-bands.json')['bins']
    C=np.load(V/'inputs/primordial-native/angular.npz');results={}
    for key in C:
        tag=key.split('__')[0];*model,loc,mesh=tag.split('-');model='-'.join(model)
        base={'regular':'regular-early','cold':'cold-early'}.get(model,model)
        sp=read(OUT/('primordial-projection-'+model+'-4096.json'))
        arr=C[key];ell=arr[:,0].astype(int);idx=(ell>=2)&(ell<=100);e=ell[idx]
        bins={}
        for i in range(3):
            name=loc+str(i);cl=meta[name]
            bias=score[base]['all']['bins'][name]['auto_bias']
            bins[name]={}
            for typ,col in [('auto',2+i),('cross',5+i)]:
                values=np.zeros(101);values[e]=2*np.pi*arr[idx,col]/(e*(e+1));g=cl['groups'][typ]
                b=bandmodel(values,g);target=bandmodel(sp['spectra'][name][typ],g)
                coeff=bias**(2 if typ=='auto' else 1)
                noise=abs(b-target)*coeff/np.sqrt(np.diag(g['covariance']))
                bins[name][typ]=dict(native=b.tolist(),projected=target.tolist(),fraction=((b-target)/np.maximum(abs(target),1e-35)).tolist(),
                    residual_over_observed_error=noise.tolist())
        results[tag]=bins
        print(tag,[(typ,round(max(max(r[typ]['residual_over_observed_error']) for r in bins.values()),5)) for typ in ('cross','auto')])
    (OUT/'primordial-native-check.json').write_text(json.dumps(results,allow_nan=False,separators=(',',':'))+'\n')
if __name__=='__main__':main()
