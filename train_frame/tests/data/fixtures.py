"""Invented answers in the shape of the official specifications.

LDBWS: realtime.nationalrail.co.uk/LDBWS/static/ldbws.json
RTT:   github.com/realtimetrains/api-specification
OSRM durations: invented.
"""
HOME = (51.5309, -0.1233)
POSTCODE = {"status": 200, "result": {"postcode": "N1 9AL", "latitude": HOME[0], "longitude": HOME[1]}}
SECONDS = {"STP": 390, "KGX": 240, "EUS": 1080}


def service(std, etd, name, crs, code="GR", operator="LNER", **more):
    return {"std": std, "etd": etd, "operator": operator, "operatorCode": code,
            "destination": [{"locationName": name, "crs": crs, "assocIsCancelled": False}],
            "origin": [], "isCancelled": False, "serviceType": "train", "length": 0, **more}


BOARD = {
    "generatedAt": "2026-12-28T08:00:00.1234567+00:00", "locationName": "York", "crs": "YRK",
    "trainServices": [
        service("08:05", "On time", "London Kings Cross", "KGX", length=5),
        service("08:10", "08:17", "London Kings Cross", "KGX", length=8),
        service("08:12", "Cancelled", "Edinburgh", "EDB", isCancelled=True, cancelReason="crew"),
        service("08:14", "Delayed", "Newcastle", "NCL",
                formation={"coaches": [{"number": str(n)} for n in range(5)]}),
        service("08:55", "On time", "London Kings Cross", "KGX", length=10),
        {"sta": "08:20", "eta": "On time", "destination": [{"locationName": "York", "crs": "YRK"}]},
        None,
    ],
    "busServices": [service("08:06", "On time", "Leeds", "LDS", serviceType="bus")],
}

TOKEN = {"token": "short", "entitlements": [], "validUntil": "2099-01-01T00:00:00Z"}


def rtt_service(code, name, identity, temporal, brand=None, passenger=True):
    pair = lambda n: [{"location": {"description": n, "shortCodes": []}}]  # noqa: E731
    return {"temporalData": temporal, "locationMetadata": {"stockBranding": brand} if brand else {},
            "origin": pair("London Victoria"), "destination": pair("York"),
            "scheduleMetadata": {"uniqueIdentity": identity, "operator": {"code": code, "name": name},
                                 "modeType": "TRAIN", "inPassengerService": passenger}}


def departs(when, **more):
    return {"departure": {"scheduleAdvertised": when, "isCancelled": False}, "displayAs": "CALL", **more}


VICTORIA = {"services": [
    rtt_service("SE", "Southeastern", "gb-nr:A1:2026-12-28", departs("2026-12-28T10:00:00")),
    rtt_service("ZZ", "Belmond British Pullman", "gb-nr:B2:2026-12-28", departs("2026-12-28T10:59:00")),
    rtt_service("WR", "West Coast Railways", "gb-nr:C3:2026-12-28", departs("2026-12-28T09:00:00"), passenger=False),
    rtt_service("WR", "West Coast Railways", "gb-nr:D4:2026-12-28",
                departs("2026-12-28T09:30:00") | {"displayAs": "CANCELLED"}),
]}
ROUTE = {"service": {"locations": [
    {"location": {"description": "London Victoria", "shortCodes": ["VIC"]},
     "temporalData": departs("2026-12-28T10:59:00")},
    {"location": {"description": "London King's Cross", "shortCodes": ["KGX"]},
     "temporalData": {"pass": {"scheduleInternal": "2026-12-28T11:14:30Z"}, "displayAs": None}},
]}}
