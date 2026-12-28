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


# Facts about a line (or, with no line name, about the operator). The large train uses them when its type is
# not known: a fact about a type would then possibly not be true. They are true for all the trains there.
# A fact that names a place is a pair: the words, and the destinations of the trains that go there. A train
# that stops before that place does not get the fact. Each line also has a fact that is true for all its trains.
_RAIL = "Its trains get electricity from a third rail next to the track."
_WIRES = "Its trains get electricity from wires above the track."
_EAST_KENT = ("Gillingham", "Rainham", "Sittingbourne", "Faversham", "Sheerness", "Canterbury", "Ramsgate", "Margate",
              "Broadstairs", "Dover")
_PAST_SEVENOAKS = ("Tonbridge", "Tunbridge Wells", "Hastings", "Ashford", "Folkestone", "Dover", "Ramsgate", "Margate",
                   "Canterbury")
_PAST_BALCOMBE = ("Haywards Heath", "Brighton", "Hove", "Lewes", "Eastbourne", "Seaford", "Ore")
FACTS = {
    "Chatham Main Line": [("It goes from London to Dover, through Chatham.", ("Dover",)),
                          ("Its trains cross the River Medway at Rochester.", _EAST_KENT), _RAIL],
    "Brighton Main Line": [("It goes from London to the seaside at Brighton.", ("Brighton",)),
                           ("It goes over a bridge with 37 arches at Balcombe.", _PAST_BALCOMBE), _RAIL],
    "South Eastern Main Line": [("It goes from London to Dover, through Ashford.", ("Dover",)),
                                ("Its tunnel at Sevenoaks is more than 3 kilometres long.", _PAST_SEVENOAKS), _RAIL],
    "Windrush line": ["Its name remembers a ship, the Empire Windrush.",
                      ("This train goes under the River Thames.", ("Highbury", "Dalston"))],
    "London Overground": ["Its trains go around many parts of London."],
    "Elizabeth line": ["Its name is for Queen Elizabeth the Second.",
                       ("It goes in big tunnels under the middle of London.", ("Abbey Wood", "Heathrow", "Reading", "Maidenhead"))],
    "Thameslink": [("This train goes across London.", ("Bedford", "Luton", "St Albans", "Cambridge", "Peterborough",
                    "Brighton", "Sutton", "Sevenoaks", "Rainham", "Horsham", "Gatwick", "Three Bridges")),
                   "Some of its trains have 12 carriages."],
    "Gatwick Express": ["It takes people between London and Gatwick Airport."],
    "Heathrow Express": ["It takes people between Paddington and Heathrow Airport."],
    "London Trams": ["Its trams go on streets and on their own tracks."],
    "High Speed 1": [("This train goes under the sea.", ("Paris", "Brussels", "Lille", "Amsterdam")),
                     "Its trains can go very fast."],
    "East Coast Main Line": [("It goes from London King's Cross to Edinburgh.", ("Edinburgh",)),
                             "Flying Scotsman is a famous train from this line."],
    "West Coast Main Line": [("It goes from London Euston all the way to Glasgow.", ("Glasgow",)), _WIRES],
    "Great Western Main Line": [("Brunel built this line from London to Bristol.", ("Bristol",)),
                                "The engineer Brunel built this line."],
    "Midland Main Line": [("It goes from London St Pancras to Sheffield.", ("Sheffield",)),
                          "It goes through the middle of England."],
    "Chiltern Main Line": [("It goes from London Marylebone to Birmingham.", ("Birmingham",)),
                           "It goes through the green Chiltern Hills."],
    "London, Tilbury and Southend line": [("It goes from London to the seaside at Southend.", ("Southend", "Shoeburyness")), _WIRES],
    "South West Main Line": [("It goes from London Waterloo to Weymouth.", ("Weymouth",)), _RAIL],
    "Great Eastern Main Line": [("It goes from London Liverpool Street to Norwich.", ("Norwich",)), _WIRES],
    "SE": ["These trains take people around London and Kent."],
    "SN": [("This train goes to the south coast.", ("Brighton", "Hove", "Eastbourne", "Seaford", "Portsmouth",
            "Southampton", "Littlehampton", "Bognor", "Worthing", "Ore")), "These trains are green and white."],
    "SW": [("This train goes to the south west.", ("Exeter", "Weymouth", "Salisbury", "Yeovil", "Poole", "Bournemouth")),
           "Many of these trains start at London Waterloo."],
    "LE": ["These trains take people to the east of England."],
    "GN": [("This train goes to Cambridge.", ("Cambridge",)), "Many of these trains start at London King's Cross."],
    "NT": ["These trains take people around the north of England."],
    "SR": ["These trains take people all around Scotland."],
    "AW": ["These trains take people around Wales."],
    "XC": [("This train goes a very long way.", ("Aberdeen", "Edinburgh", "Glasgow", "Plymouth", "Penzance")),
           "These trains join many big cities."],
    "ME": ["Some of these trains go under the River Mersey."],
}


# A fact about the station where the train ends. The names are as the train data gives them.
ENDS = {
    "London Victoria": "This train goes to Victoria. The station has its name from Queen Victoria.",
    "London Bridge": "This train goes to London Bridge, near a very tall building called the Shard.",
    "London Blackfriars": "This train goes to Blackfriars, a station on a bridge over the River Thames.",
    "London Cannon Street": "This train goes to Cannon Street, next to the River Thames.",
    "London Charing Cross": "This train goes to Charing Cross, near Trafalgar Square and its big lions.",
    "London Waterloo": "This train goes to Waterloo, a very big station with many platforms.",
    "London Paddington": "This train goes to Paddington, where Paddington Bear was found.",
    "London Kings Cross": "This train goes to King's Cross, where Harry Potter gets his train.",
    "London St Pancras": "This train goes to St Pancras, where you can get a train to France.",
    "Sevenoaks": "This train goes to Sevenoaks, near a big park with deer.",
    "Brighton": "This train goes to Brighton, a town by the sea with a long pier.",
    "Crystal Palace": "This train goes to Crystal Palace, near a park with dinosaur statues.",
    "Beckenham Junction": "This train goes to Beckenham Junction, where you can also get a tram.",
}


def facts(place, destination):
    """The facts of a line or an operator that are right for a train that goes to `destination`."""
    to = (destination or "").lower()
    out = []
    for entry in FACTS.get(place, []):
        text, ends = entry if isinstance(entry, tuple) else (entry, ())
        if not ends or any(end.lower() in to for end in ends):
            out.append(text)
    end = to.replace("'", "")
    out += [text for name, text in ENDS.items() if name.lower() in end]
    return out
