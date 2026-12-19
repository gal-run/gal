"""Source membership and sky overlap. This module reads no distance moduli."""
import csv
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
from astropy.io import fits
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "inputs/curved-surveys"
BINS = ((.25,.45),(.65,.77),(.82,.90),(.97,1.10))


def check_input_hashes():
    manifest=json.loads((ROOT/"inputs/curved-survey-sources.json").read_text())
    for name,record in manifest["data"].items():
        p=DATA/name
        assert p.stat().st_size==record["bytes"] and hashlib.sha256(p.read_bytes()).hexdigest()==record["sha256"],name


def norm(name):
    name=str(name).strip().lower().replace(" ","")
    return name[2:] if name.startswith("sn") else name


def unit(ra,dec):
    assert np.all((0<=ra)&(ra<360)&(-90<=dec)&(dec<=90))
    return np.stack([np.cos(np.deg2rad(dec))*np.cos(np.deg2rad(ra)),
                     np.cos(np.deg2rad(dec))*np.sin(np.deg2rad(ra)),np.sin(np.deg2rad(dec))],axis=1)


def check():
    check_input_hashes()
    with (DATA/"pantheon-positions.tsv").open() as stream:
        ast=list(csv.DictReader(stream,delimiter="\t"))
    with gzip.open(ROOT/"inputs/optical-catalog/lcparam_full_long.txt.gz","rt") as stream:
        names=[line.split()[0] for line in stream if line.strip() and not line.lstrip().startswith("#")]
    original={norm(n) for n in names}
    positions={norm(r['name']) for r in ast}
    assert len(original)==len(positions)==1048
    # An original supernova can have a different release name in CDS. Positions of
    # all 1048 rows must represent the same identified release before crossmatching.
    differing=[sorted(original-positions),sorted(positions-original)]
    assert differing==[["vespesian"],["vespasian"]],differing
    alias=next(r for r in ast if r["name"].lower()=="vespasian")
    # Riess et al. 2018, Tables 1 and 2: CLF11Ves, RA 21:29:42.60, Dec -07:41:47.7.
    rra=15*(21+29/60+42.60/3600);rdec=-(7+41/60+47.7/3600)
    p0=unit(np.array([rra]),np.array([rdec]))[0]
    p1=unit(np.array([float(alias["ra_deg"])]),np.array([float(alias["dec_deg"])]))[0]
    alias_sep=float(np.degrees(2*np.arcsin(np.linalg.norm(p0-p1)/2))*3600)
    assert alias_sep<1
    extra=[];raw_legacy=gzip.decompress((DATA/"Ancillary_G10.FITRES.gz").read_bytes())
    meta_sha=json.loads((ROOT/"inputs/curved-survey-sources.json").read_text())["data"]["Ancillary_G10.FITRES.gz"]["uncompressed_sha256"]
    assert hashlib.sha256(raw_legacy).hexdigest()==meta_sha
    for line in raw_legacy.decode().splitlines():
        if line.startswith("VARNAMES:"):
            columns=line.split()[1:]
        if line.startswith("SN:"):
            row=dict(zip(columns,line.split()[1:]))
            extra.append((norm(row["CID"]),float(row["RA"]),float(row["DECL"]),float(row["zHD"])))
    assert {r[0] for r in extra}==original
    assert any(n=="vespesian" and abs(z-1.206)<1e-7 for n,_,_,z in extra)
    # Supplement the catalogue-quality astrometry with every valid original file
    # position. The union conservatively covers astrometric release discrepancies.
    extra=[(n,ra,de) for n,ra,de,_ in extra if 0<=ra<360 and -90<=de<=90 and (ra,de)!=(0.,0.)]
    with (DATA/"DES-SN5YR_HD.csv").open() as f:
        # Restrict the identity audit to CID, survey, and redshift.
        catalog=[(r["CID"].strip(),int(r["IDSURVEY"]),float(r["zHD"])) for r in csv.DictReader(f)]
    with (DATA/"DES-SN5YR_HD+MetaData.csv").open() as f:
        meta={(r["CID"].strip(),int(r["IDSURVEY"])) for r in csv.DictReader(f)}
    assert len(catalog)==1829 and len(meta)==len(catalog)
    assert {(n,s) for n,s,_ in catalog}==meta
    des=[(i,n,z) for i,(n,s,z) in enumerate(catalog) if s==10]
    with fits.open(DATA/"DES-SN5YR_DES_HEAD.FITS.gz",memmap=False) as hdul:
        record=hdul[1].data
        c={n.upper():n for n in record.names}
        id_col=c['SNID']
        idmap={str(n).strip():i for i,n in enumerate(record[id_col])}
        assert len(idmap)==len(record), "FITS header contains repeated transient IDs"
        ra_col=c['RA'];dec_col=c.get('DEC',c.get('DECL'))
        ids=[idmap[n] for _,n,_ in des]
        des_vec=unit(np.asarray(record[ra_col][ids],dtype=float),np.asarray(record[dec_col][ids],dtype=float))
    pantheon_vec=unit(np.array([float(x['ra_deg']) for x in ast]),np.array([float(x['dec_deg']) for x in ast]))
    canonical_dist,_=cKDTree(pantheon_vec).query(des_vec)
    all_names=[r["name"] for r in ast]+[n for n,_,_ in extra]
    alternate=unit(np.array([r for _,r,_ in extra]),np.array([d for _,_,d in extra]))
    pantheon_vec=np.vstack((pantheon_vec,alternate))
    dist,nearest=cKDTree(pantheon_vec).query(des_vec)
    arcsec=np.degrees(2*np.arcsin(np.minimum(1,dist/2)))*3600
    # A second algorithm computes every angular separation by the atan2 formula.
    dots=np.clip(des_vec@pantheon_vec.T,-1,1)
    nearest_dot=np.argmax(dots,axis=1)
    cross=np.cross(des_vec,pantheon_vec[nearest_dot])
    reference=np.degrees(np.arctan2(np.linalg.norm(cross,axis=1),dots[np.arange(len(des)),nearest_dot]))*3600
    assert np.max(abs(reference-arcsec))<1e-5
    membership=[];excluded=[]
    for j,(i,n,z) in enumerate(des):
        exact=norm(n) in original
        angular=bool(arcsec[j]<=30.)
        if exact or angular:
            excluded.append(dict(des=n,nearest=all_names[int(nearest[j])],separation_arcsec=float(arcsec[j]),name_match=exact,angular_match=angular))
        else:
            membership.append((i,n,z))
    keep_z=np.array([v[2] for v in membership])
    counts=[int(np.sum((lo<=keep_z)&(keep_z<=hi))) for lo,hi in BINS]
    result=dict(pantheon_catalogue_ids=len(original),pantheon_positions=len(ast),des_hubble_rows=len(catalog),
                des_only=len(des),des_positions=len(ids),des_photometry_headers=len(idmap),
                retained_des_only=len(membership),nearest_arcsec=float(min(arcsec)),drops=excluded,
                normalized_alias_differences=differing,verified_alias_primary_separation_arcsec=alias_sep,alias_source="https://doi.org/10.3847/1538-4357/aaa5a9",original_valid_alternates=len(extra),minimum_canonical_arcsec=float(np.degrees(2*np.arcsin(min(canonical_dist)/2))*3600),groups=[list(g) for g in BINS],group_counts=counts,
                selected_ids_sha256=hashlib.sha256(('\n'.join(n for _,n,_ in membership)+'\n').encode()).hexdigest(),
                identity_rule="30 arcseconds from the published transient coordinates of any of 1048 Pantheon objects, or a normalized exact name. The DES FITS transient positions are joined by SNID, independently of the distance-table order.",
                dependence="DES-only removal separates object identities from Pantheon within this audit. Photometric calibration, flux standards, models of Type Ia supernova populations and dust, and aspects of reduction can be shared. The DES survey was examined previously in this programme. No cross-survey posterior is constructed.")
    return result, membership


if __name__=="__main__":
    result,_=check()
    (ROOT/"results/curved-survey-identity.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:result[k] for k in ['pantheon_positions','des_only','retained_des_only','nearest_arcsec','group_counts','drops']}))
