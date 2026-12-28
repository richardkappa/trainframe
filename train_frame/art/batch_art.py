"""Find the drawings of all the batches: art/batches/<batch>/drawings.py. See art/README.md."""
import importlib.util, os
from types import SimpleNamespace
from trainart import artdata

HERE = os.path.dirname(os.path.abspath(__file__))

def load(batch=None):
    """TRAINS, TOYS, STRIPS and BATCH (folder: batch) of one batch, or of all the batches."""
    out = SimpleNamespace(TRAINS={}, TOYS={}, STRIPS=[], BATCH={})
    for b in [batch] if batch else artdata.batches():
        path = f"{HERE}/batches/{b}/drawings.py"
        if not os.path.exists(path):
            if batch: raise SystemExit(f"{path} does not exist")
            continue
        spec = importlib.util.spec_from_file_location("drawings_"+b.replace("-", "_"), path)
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        two = set(out.TRAINS) & set(m.TRAINS)
        assert not two, f"these folders are in two batches: {two}"
        out.TRAINS.update(m.TRAINS); out.TOYS.update(m.TOYS); out.STRIPS += getattr(m, "STRIPS", ()); out.BATCH.update(dict.fromkeys(m.TRAINS, b))
    return out
