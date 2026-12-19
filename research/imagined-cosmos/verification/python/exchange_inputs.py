"""Extract numerical data from the authors' released TeX and hash the source bytes."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import argparse
import hashlib
import json
import re
import tarfile
from urllib.request import Request, urlopen

PAPERS = {
    'gaia': '2305.01307', 'bh3': '2404.10486', 'stream': '2404.11604',
    'driver': '1710.06628', 'hst': '1403.4295', 'jwst': '2403.03171',
    'farrah': '2302.07878', 'shell': '0707.1636', 'local': '2309.16444',
    'soltan': '2312.12344',
}
MARKS = {'gaia': 'table:my_label', 'driver': 'tab:sfr', 'hst': 'tab:sfrdens', 'jwst': 'tab:dpl_params'}
NUMBER = r'[-+]?\d+(?:\.\d+)?'

def read_paper(cache, key):
    path = cache / key
    url = 'https://arxiv.org/e-print/' + PAPERS[key]
    if not path.exists():
        data = urlopen(Request(url, headers={'User-Agent': 'Imagined Cosmos archive verifier'}), timeout=75).read()
        path.write_bytes(data)
    data = path.read_bytes()
    with tarfile.open(path) as ar:
        members = sorted((m for m in ar if m.name.endswith('.tex')), key=lambda m: -m.size)
        tex = '\n'.join(ar.extractfile(m).read().decode(errors='replace') for m in members)
    return tex, dict(url=url, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())

def table(tex, key):
    pos = tex.index(r'\label{' + MARKS[key] + '}')
    start = tex.rfind(r'\begin{', 0, pos)
    while not re.match(r'\\begin\{(?:deluxe)?table\*?\}', tex[start:]):
        start = tex.rfind(r'\begin{', 0, start)
        if start < 0:
            raise ValueError(key)
    end = re.search(r'\\end\{(?:deluxe)?table\*?\}', tex[pos:]).end() + pos
    return tex[start:end]

def nums(s):
    return list(map(float, re.findall(NUMBER, s)))

def prepare(cache, dest):
    cache.mkdir(parents=True, exist_ok=True)
    dest.mkdir(parents=True, exist_ok=True)
    texts, sources = {}, {}
    for key in PAPERS:
        texts[key], sources[key] = read_paper(cache, key)
    tables = {k: table(texts[k], k) for k in MARKS}
    data = {'sources': sources}
    driver = []
    for line in tables['driver'].splitlines():
        if re.match(r'^\s*\$\d+\.\d+\$\s*&', line):
            age, redshift, logsfr, bias, shot, cv, agn = line.split('&')
            z = nums(redshift.replace('---', ' '))
            driver.append(dict(z=z, log_sfr=nums(logsfr)[0], poisson=nums(shot)[0],
                               cosmic_variance=nums(cv)[0], agn=nums(agn)[0]))
    assert len(driver) == 19 and driver[-1]['z'] == [4.25, 5.0]
    data['driver'] = driver
    hst = []
    for line in tables['hst'].splitlines():
        if re.match(r'^\$[BVizYJ]\$\s*&', line):
            cols = line.split('&')
            vals = nums(cols[4])
            hst.append(dict(z=float(cols[1]), log_sfr=vals[0],
                            dex_low=abs(vals[1]), dex_high=abs(vals[-1])))
    assert len(hst) == 6 and hst[2]['log_sfr'] == -1.55
    data['hst'] = hst
    jwst = []
    for line in tables['jwst'].splitlines():
        if re.match(r'^\s*\d+(?:\.\d+)?\s*&', line):
            cols = line.split('&')
            val, hi, lo = nums(cols[-1])
            jwst.append(dict(z=float(cols[0]), log_uv=val, dex_low=abs(lo), dex_high=hi))
    assert len(jwst) == 5 and jwst[2]['z'] == 11
    data['jwst'] = jwst
    fractions = {}
    for line in tables['gaia'].splitlines():
        if line.lstrip().startswith('Gaia BH'):
            key, *values = line.split('&')
            fractions[key.strip()] = dict(zip(['0', '0.5', '1', '3'], [nums(q)[0] for q in values]))
    assert fractions['Gaia BH1']['3'] == .6996 and fractions['Gaia BH2']['3'] == .7692
    data['gaia_mass_below_2p2_published'] = fractions
    data['gaia'] = {}
    for name, mass, error, median, bounds in [
        ('Gaia BH1', 9.62, .18, 7.1, [[5.4, 9.1], [3.8, 11.4], [2.3, 12.8]]),
        ('Gaia BH2', 8.9, .3, 7.9, [[5.2, 11.1], [3.5, 12.8], [2.5, 13.5]])]:
        assert str(mass) + r'\pm ' + str(error) in texts['gaia']
        assert 'median age' in texts['gaia'] and str(median)+'~Gyr' in texts['gaia']
        for left, right in bounds:
            assert re.search(fr'{left} to {right}~Gyr', texts['gaia']), (name, left, right)
        data['gaia'][name] = dict(mass=mass, mass_sigma=error, companion_age_gyr=median,
                                    central_age_intervals_gyr=bounds)
    assert re.search(r'32\.70\\pm 0\.82',texts['bh3'])
    assert 'more than 13~Gyr ago' in texts['stream']
    data['gaia']['Gaia BH3'] = dict(mass=32.70, mass_sigma=.82, companion_mass=.76,
                                      period_years=11.6, stream_age_reference_gyr=13.)
    data['photometry'] = dict(salpeter_to_chabrier=1.8, jwst_KUV=1.15e-28)
    assert '1.15' in texts['jwst'] and '1.8 (0.25 dex)' in texts['hst']
    def dump(v): return (json.dumps(v, indent=2, sort_keys=True) + '\n').encode()
    (dest/'hole-observations.json').write_bytes(dump(data))
    # Archive the authors' numerical rows with their original notation. Captions and prose remain at the linked source.
    row_patterns={'driver':r'^\s*\$\d+\.\d+\$\s*&','gaia':r'^\s*Gaia BH','hst':r'^\$[BVizYJ]\$\s*&','jwst':r'^\s*\d+(?:\.\d+)?\s*&'}
    numeric_rows={k:'\n'.join(s.rstrip() for s in v.splitlines() if re.match(row_patterns[k],s))+'\n' for k,v in tables.items()}
    assert [len(numeric_rows[k].splitlines()) for k in ('driver','gaia','hst','jwst')]==[19,2,6,5]
    with ZipFile(dest/'hole-observations.zip', 'w') as z:
        for name, contents in sorted({**{k+'.tex':v.encode() for k,v in numeric_rows.items()},
                                      'source-hashes.json':dump(sources)}.items()):
            info=ZipInfo(name, (2000,1,1,0,0,0));info.compress_type=ZIP_DEFLATED
            z.writestr(info,contents)
    return data

if __name__ == '__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('cache',type=Path);cli.add_argument('destination',type=Path)
    args=cli.parse_args()
    data=prepare(args.cache,args.destination)
    print(json.dumps({'sources':len(data['sources']), 'driver':len(data['driver']),
                      'hst':len(data['hst']), 'jwst':len(data['jwst']), 'gaia':len(data['gaia'])}))
