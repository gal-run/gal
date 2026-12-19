"""Read the pinned authors' deposition as data and audit the two published routines."""
import ast
import gzip
import hashlib
import io
import pickle
import urllib.request
from pathlib import Path

COMMIT = '83c2eb2e24fddad696424cf851fb130c67321ffa'
BASE = 'https://raw.githubusercontent.com/AndreasSchachner/kklt_de_sitter_vacua/' + COMMIT + '/'
HASHES = {
    'data/dS_examples/data.p': '2c1e8871bbcc6c2636599060b4ab11c1082b58a88d75db74633f1ea2c6632b84',
    'code/kahler_stabilisation.py': 'b0f9131ba619cb18f28f23d306a347a988496f5a9e2a29d98050cf19f4c11ab0',
}
GLOBALS = {'pandas.core.frame.DataFrame','pandas.core.internals.managers.BlockManager',
           'pandas._libs.internals._unpickle_block','numpy.core.numeric._frombuffer',
           'numpy.dtype','builtins.slice','numpy.core.multiarray._reconstruct','numpy.ndarray',
           'builtins.complex','pandas.core.indexes.base._new_Index','pandas.core.indexes.base.Index',
           'pandas.core.indexes.range.RangeIndex'}


def source(name, cache=None):
    if cache is None:
        cache = Path(__file__).resolve().parents[1]/'inputs'/'string-vacua'
    path = Path(cache)/Path(name).name
    packed = path.with_suffix(path.suffix+'.gz')
    if packed.is_file():
        data = gzip.decompress(packed.read_bytes())
    elif path.is_file():
        data = path.read_bytes()
    else:
        with urllib.request.urlopen(BASE+name,timeout=45) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != HASHES[name]:
        raise ValueError("Published input hash mismatch: "+name)
    if not path.exists() and not packed.exists():
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
    return data


class DataReader(pickle.Unpickler):
    def find_class(self, module, name):
        if module+'.'+name not in GLOBALS:
            raise ValueError("Unknown upstream data type: "+module+'.'+name)
        return super().find_class(module, name)


def read_examples(cache=None):
    raw = source('data/dS_examples/data.p',cache)
    frame = DataReader(io.BytesIO(gzip.decompress(raw))).load()
    for _, row in frame.iterrows():
        # Two volume columns share the same label; require equality before using them.
        for phase in ('AdS','dS'):
            values = row['corrected CY volume '+phase]
            if len(set(values)) != 1:
                raise ValueError("Conflicting duplicated volume column.")
        yield row[~row.index.duplicated()].to_dict()


def published_functions(globals_, cache=None):
    path = 'code/kahler_stabilisation.py'
    tree = ast.parse(source(path,cache),filename=path)
    names = {'potential_km','gradient_potential_km','compute_corrected_cy_volume','compute_corrected_divisor_volumes'}
    body = [node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in names]
    if {node.name for node in body} != names:
        raise ValueError("Missing pinned numerical routine.")
    module = ast.Module(body=body, type_ignores=[])
    scope = dict(globals_)
    exec(compile(module,path,'exec'),scope)
    return {name:scope[name] for name in names}
