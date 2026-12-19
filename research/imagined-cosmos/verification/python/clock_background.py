"""Independently refine the CLASS time grid used in its interpolated kinetic coefficients."""
from pathlib import Path
import argparse,tempfile
import numpy as np
from clock_native import generate,V
from clock_lapse import PAIRS
def main(vendor):
    dst=V/'inputs/clock-background';dst.mkdir(exist_ok=True)
    for model in PAIRS:
        with tempfile.TemporaryDirectory() as t:
            d=Path(t);generate(vendor,model,'usual',{'background_Nloga':65000},d);row=np.load(d/(model+'-usual.npz'))
            np.savez_compressed(dst/(model+'.npz'),**{k:row[k] for k in ('z','bg_names','background','stats','ini')})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('vendor',type=Path);main(p.parse_args().vendor)
