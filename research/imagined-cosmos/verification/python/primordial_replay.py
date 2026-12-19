"""Replay actions, primordial histories, angular data and a native Boltzmann source grid."""
from contextlib import redirect_stdout
from hashlib import sha256
from pathlib import Path
import argparse,io,json,tempfile
import numpy as np
import primordial_archive as archive
import primordial_current as currents
import primordial_micro as micro
import primordial_project as prj
import primordial_fit as fits
import primordial_grid as grid
import primordial_controls as controls
import primordial_native as native
V=Path(__file__).resolve().parents[1]
def digest(p):return sha256(p.read_bytes()).hexdigest()
def main(vendor):
    with tempfile.TemporaryDirectory() as name:
        w=Path(name);out=w/'results';out.mkdir();(w/'inputs').symlink_to(V/'inputs');modes=w/'modes'
        generated=['primordial-current.json','primordial-micro.json','primordial-projection-gr-4096.json','primordial-fit.json','primordial-controls.json','primordial-native-check.json']
        for f in (V/'results').glob('primordial-*.json'):
            if f.name not in generated:(out/f.name).symlink_to(f)
        for mod in [currents,micro,prj,fits,controls,native]:mod.V=w
        fits.OUT=out;controls.OUT=out;native.OUT=out
        archive.expand(modes)
        with redirect_stdout(io.StringIO()):
            currents.main(modes);micro.main()
            projection=prj.project('gr',4096)
            p=out/generated[2];p.write_text(json.dumps(projection,separators=(',',':'),allow_nan=False)+'\n')
            fits.main();controls.main();native.main()
            grid.generate(vendor,w/'grid','regular-early')
        repeated={k:digest(out/k) for k in generated}
        for k,h in repeated.items():
            if h!=digest(V/'results'/k):raise AssertionError('Numerical replay mismatch: '+k)
        actual=np.load(w/'grid/regular-early.npz');saved=np.load(V/'inputs/primordial-grids/regular-early.npz')
        grid_error={k:float(np.max(abs(actual[k]-saved[k]))) for k in ['k','chi','z','transmission','weyl','dweyl_dchi','delta_m']}
        assert max(grid_error.values())==0,grid_error
        rel=['inputs/finite-solver.json','python/finite_hiclass.py','python/wave_boltzmann.py',
             'inputs/primordial-isw-bands.json','inputs/primordial-isw-native.npz']
        rel+=sorted(str(p.relative_to(V)) for folder in ('inputs/primordial-native','inputs/primordial-grids') for p in (V/folder).glob('*.npz'))
        inputs={k:digest(V/k) for k in rel}
        report=dict(inputs=inputs,replayed=repeated,exact_native_grid_errors=grid_error,mode_histories=36)
        (V/'results/primordial-replay.json').write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n')
        print('REPLAY',len(inputs),len(repeated),grid_error)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('vendor',type=Path);main(a.parse_args().vendor)
