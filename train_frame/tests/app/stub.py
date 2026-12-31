"""Sample data for the app tests: no network, and no trainframe.data."""
from datetime import datetime, timedelta

from trainframe.model import Departure, Snapshot, SpecialTrain, Station

NOW = datetime(2027, 2, 3, 15, 0)
STOP = 0.02         # seconds: how quickly a test server stops (usual: 0.5)
NAMES = {"LO": "London Overground", "SN": "Southern", "SE": "Southeastern", "TL": "Thameslink"}


def make_snapshot(rows=None, stations=None, **kw):
    stations = stations or [("KGX", "London King's Cross"), ("STP", "London St Pancras")]
    rows = rows if rows is not None else [
        ("KGX", "Highbury & Islington", "LO", "378", [12, 27]), ("KGX", "London Bridge", "SN", "377", [14, 44]),
        ("STP", "London Victoria", "SE", "465/466", [16, 31]), ("STP", "Bedford", "TL", "700", [9])]
    deps = [Departure(crs, dest, NOW + timedelta(minutes=m), NOW + timedelta(minutes=m), False, op, NAMES.get(op, op), 5, cls)
            for crs, dest, op, cls, mins in rows for m in mins]
    kw.setdefault("special", SpecialTrain("Steam British Pullman", datetime(2027, 2, 12, 10, 55),
                                          "London Victoria (check time)", "steam", None, "stub"))
    return Snapshot(NOW, [Station(c, n, 51.4, 0) for c, n in stations], deps, **kw)
