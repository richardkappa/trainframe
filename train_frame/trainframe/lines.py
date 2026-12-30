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
# drawing -> a line that the train runs on, for the train fact box. Many classes run on more than one line;
# this is one of them. Drawings that are not here already show a line or a railway. Work trains show no line.
TRAIN_LINES = {
    "acela": "Northeast Corridor, USA",
    "bernina-express": "Bernina line, Switzerland",
    "california-zephyr": "Chicago to California, USA",
    "canadian": "Toronto to Vancouver, Canada",
    "class139-west-midlands": "Stourbridge branch line",
    "class150-london-northwestern": "Marston Vale line",
    "class150-northern": "Calder Valley line",
    "class150-tfw": "South Wales Valley Lines",
    "class153-scotrail": "West Highland line",
    "class153-tfw": "Heart of Wales line",
    "class155-northern": "Calder Valley line",
    "class156-northern": "Cumbrian Coast line",
    "class156-scotrail": "West Highland line",
    "class158-emr": "Poacher Line to Skegness",
    "class158-northern": "Settle to Carlisle line",
    "class158-scotrail": "Far North Line",
    "class158-swr": "West of England line",
    "class158-tfw": "Cambrian Line",
    "class170-crosscountry": "Birmingham to Leicester line",
    "class170-emr": "Poacher Line to Skegness",
    "class170-northern": "Harrogate line",
    "class170-scotrail": "Fife Circle",
    "class171-southern": "Marshlink line",
    "class172-0-west-midlands": "Snow Hill lines",
    "class172-west-midlands": "Snow Hill lines",
    "class185-transpennine": "North TransPennine line",
    "class195-northern": "Calder Valley line",
    "class196-west-midlands": "Birmingham to Shrewsbury line",
    "class197-tfw": "North Wales Coast Line",
    "class220-crosscountry": "Cross Country Route",
    "class222-lumo": "West Coast Main Line",
    "class230-tfw": "Borderlands line",
    "class231-tfw": "Rhymney line",
    "class3000-ni-railways": "Belfast to Derry line",
    "class318-scotrail": "Argyle Line",
    "class320-scotrail": "Argyle Line",
    "class323-northern": "Manchester to Crewe line",
    "class331-northern": "Wharfedale line",
    "class333-northern": "Airedale line",
    "class334-scotrail": "North Clyde Line",
    "class350-lnr": "West Coast Main Line",
    "class375-southeastern": "Chatham Main Line",
    "class376-southeastern": "North Kent Line",
    "class377-southeastern": "South Eastern Main Line",
    "class377-southern": "Brighton Main Line",
    "class378-overground": "Windrush line",
    "class379-great-northern": "Cambridge Line",
    "class380-scotrail": "Ayrshire Coast Line",
    "class385-scotrail": "Edinburgh to Glasgow line",
    "class387-great-northern": "Cambridge Line",
    "class387-southern": "Brighton Main Line",
    "class395-southeastern": "High Speed 1",
    "class397-transpennine": "West Coast Main Line",
    "class398-tfw": "South Wales Valley Lines",
    "class4000-ni-railways": "Belfast to Bangor line",
    "class43-scotrail": "Glasgow to Aberdeen line",
    "class444-swr": "South West Main Line",
    "class450-swr": "Portsmouth Direct line",
    "class465-southeastern": "North Kent Line",
    "class67-tfw": "Welsh Marches line",
    "class707-southeastern": "North Kent Line",
    "class710-overground": "Suffragette line",
    "class717-great-northern": "Northern City Line",
    "class720-greater-anglia": "Great Eastern Main Line",
    "class73-caledonian-sleeper": "West Highland line",
    "class730-lnr": "West Coast Main Line",
    "class745-greater-anglia": "Great Eastern Main Line",
    "class755-greater-anglia": "Breckland line",
    "class756-tfw": "South Wales Valley Lines",
    "class769-northern": "Southport line",
    "class777-merseyrail": "Merseyrail Northern Line",
    "class802-transpennine": "East Coast Main Line",
    "class803-lumo": "East Coast Main Line",
    "class92-caledonian-sleeper": "West Coast Main Line",
    "darjeeling": "Darjeeling Himalayan Railway",
    "dlr-b23": "Docklands Light Railway",
    "doctor-yellow": "Tokaido Shinkansen, Japan",
    "enterprise-201": "Belfast to Dublin line",
    "frecciarossa-1000": "Milan to Naples line, Italy",
    "freight-class66": "Main lines across Britain",
    "freight-class68": "Main lines across Britain",
    "freight-class70": "Main lines across Britain",
    "freight-class88": "West Coast Main Line",
    "freight-class92": "West Coast Main Line",
    "freight-class99": "Main lines across Britain",
    "glacier-express": "Zermatt to St Moritz, Switzerland",
    "gornergrat-polaris": "Gornergrat Railway, Switzerland",
    "ice3": "Cologne to Frankfurt line, Germany",
    "jungfrau": "Jungfrau Railway, Switzerland",
    "rocky-mountaineer": "Vancouver to the Rockies, Canada",
    "shanghai-maglev": "Shanghai airport line, China",
    "shinkansen-0": "Tokaido Shinkansen, Japan",
    "shinkansen-e5": "Tohoku Shinkansen, Japan",
    "shinkansen-n700s": "Tokaido Shinkansen, Japan",
    "swr-class701": "Waterloo to Reading line",
    "tgv-sud-est": "Paris to Lyon line, France",
    "the-ghan": "Adelaide to Darwin, Australia",
    "tram-cr4000": "London Trams",
    "tram-variobahn": "London Trams",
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
