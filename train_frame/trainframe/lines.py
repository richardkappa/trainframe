"""The line of a train, for the text below the large picture.

No source of times gives the name of the line. These rules use the operator, the station and the destination.
If no rule fits, there is no line name (the picture then shows the operator only)."""
from __future__ import annotations

# operator code -> line, for operators that run on one main line (or have one name for all lines)
ONE = {
    "XR": "Elizabeth line", "TL": "Thameslink", "GX": "Gatwick Express", "HX": "Heathrow Express",
    "TRAM": "London Trams", "ES": "High Speed 1", "GR": "East Coast Main Line", "HT": "East Coast Main Line",
    "GC": "East Coast Main Line", "VT": "West Coast Main Line", "GW": "Great Western Main Line",
    "EM": "Midland Main Line", "CH": "Chiltern Main Line", "CC": "London, Tilbury and Southend line",
}
# stations on each line (National Rail codes), for operators with more than one line
STATIONS = {
    "Brighton Main Line": "NWD ANZ PNW SYD FOH HPA BCY NXG ECR PUR CDS MHM EPH SAF HOR GTW TBD HHE BUG PRP BTN CLJ",
    "Chatham Main Line": "BRX HNH WDU SYH PNE KTH BKJ SRT BMS BKL PET SMY SAY FNR LGF MEP SOR RTR CTM GLM RAI "
                         "NGT SIT TEY FAV",
    "South Eastern Main Line": "HGS CIT ELW GRP CSL ORP CHK KCK SEV HLB TON PDW MRN HCN PLC ASF",
}
WINDRUSH = {"highbury & islington", "west croydon", "crystal palace", "dalston junction", "new cross",
            "clapham junction"}


def line_for(operator: str, station: str, destination: str) -> str:
    end = destination.lower()
    if operator == "LO":
        return "Windrush line" if end in WINDRUSH else "London Overground"
    if operator in ("SE", "SN"):
        for line, codes in STATIONS.items():
            if station in codes.split() and (line == "Brighton Main Line") == (operator == "SN"):
                return line
        if operator == "SN" and station in STATIONS["Brighton Main Line"].split():
            return "Brighton Main Line"
        return ""
    if operator == "SW":
        south_west = ("southampton", "bournemouth", "weymouth", "poole", "winchester", "basingstoke")
        return "South West Main Line" if end.startswith(south_west) else ""
    if operator == "LE":
        return "Great Eastern Main Line" if end.startswith(("norwich", "ipswich", "colchester", "clacton")) else ""
    return ONE.get(operator, "")


def heading(operator_code: str, operator_name: str, station: str, destination: str) -> str:
    """"Line · Operator". One name only if both are the same."""
    line = line_for(operator_code, station, destination)
    name = operator_name.strip()
    if line and (not name or name.lower() == line.lower() or operator_code in ("TRAM", "XR")):
        return line
    return " · ".join(p for p in (line, name) if p)
