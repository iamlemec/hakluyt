"""Local geographic candidates, modern shoreline screening and route checks."""
from collections import defaultdict
from functools import lru_cache
import json
from math import asin, cos, floor, hypot, log10, radians, sin, sqrt
import re
import unicodedata
import zipfile


def distance(a, b):
    """Great-circle distance in km. Coordinates are longitude, latitude."""
    x, y = map(radians, a)
    u, v = map(radians, b)
    h = sin((v-y)/2)**2 + cos(y)*cos(v)*sin((u-x)/2)**2
    return 12742 * asin(min(1, sqrt(h)))


def coords(record):
    if record and all(record.get(k) not in ("", None) for k in ("longitude", "latitude")):
        return float(record["longitude"]), float(record["latitude"])


class Shore:
    """Index coastline segments in one-degree cells. Only distances up to 50 km matter."""
    def __init__(self, file):
        self.grid = defaultdict(list)
        if not file.is_file():
            return
        for feature in json.loads(file.read_bytes())["features"]:
            line = feature["geometry"]["coordinates"]
            for a, b in zip(line, line[1:]):
                x, y = a[:2]
                u, v = b[:2]
                if abs(u-x) > 180:
                    u += 360 if u < x else -360
                for i in range(floor(min(x,u)), floor(max(x,u))+1):
                    for j in range(floor(min(y,v)), floor(max(y,v))+1):
                        self.grid[i % 360, j].append((x, y, u-x, v-y))

    @lru_cache(maxsize=20000)
    def km(self, pos):
        if not self.grid or not pos:
            return None
        x, y = pos
        scale = 111.2 * cos(radians(y))
        width = min(180, 1 + int(51 / max(.01, scale)))
        best = 51.0
        for i in range(floor(x)-width, floor(x)+width+1):
            for j in range(floor(y)-1, floor(y)+2):
                for a,b,dx,dy in self.grid.get((i % 360,j), ()):
                    ax, ay = ((a-x+180) % 360-180)*scale, (b-y)*111.2
                    vx, vy = dx*scale, dy*111.2
                    t = max(0, min(1, -(ax*vx+ay*vy)/(vx*vx+vy*vy or 1)))
                    best = min(best, hypot(ax+t*vx, ay+t*vy))
        return round(best, 1)


def fold(name):
    s = unicodedata.normalize("NFKD", name.casefold())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return " ".join(re.findall(r"[^\W_]+", s.replace("’", "").replace("'", "")))


PREFIX = re.compile(r"^(?:port[oa]?|puerto|havre|bahia|baia|bay|cape?|cabo|isla|ilha|isle|rio|river)"
                    r" (?:(?:de|da|do|del|di|of|du|des) )?")
SUFFIX = re.compile(r" (?:harbou?r|port|roads?|roadstead|islands?|bay|sound|inlet|river|peninsula)$")


def base(name):
    return SUFFIX.sub("", PREFIX.sub("", name))


def terms(proposal, label):
    """Retain original forms. Unqualified and spelling variants are weaker leads."""
    name = proposal["name"]
    if not name:
        return {}
    queries = [name, *proposal["queries"][:6], re.split(r"[,()]", name)[0],
               *re.findall(r"\(([^()]+)\)", name), re.split(r"[,;(]", label)[0]]
    result = {}
    for q in queries:
        word = fold(q)
        if not 2 <= len(word) <= 90:
            continue
        result[word] = 3
        stem = base(word)
        if len(stem) > 2:
            result.setdefault(stem, 2)
            for variant in (stem.replace("u","v"), stem.replace("v","u"), stem+"e", stem.rstrip("e")):
                if len(variant) > 2:
                    result.setdefault(variant, 1)
    return result


WATER = {"BAY","BAYS","HBR","HBRX","ESTY","EST","INLT","FJD","CHN","RDST","ANCH","PRT",
         "MTH","COVE","STRT","SND","SD","HBRN","LGN"}
COAST = WATER | {"CAPE", "PT", "PEN", "BCH", "ISL", "ISLS"}
SETTLEMENT = {"PPL","PPLC","PPLA","PPLA2","PPLA3","PPLA4","PPLH","PPLX","PPLQ"}
REGIONAL = {"AREA","RGN","CONT","TERR","ZN","ZONE"}


def intent(feature):
    """Classify the historical call, independently of the candidate feature."""
    f = feature.lower()
    if re.search(r"\b(river crossing|ford|ferry|river port|riverside|inland|lake|canal)\b", f):
        return "river"
    if re.search(r"roadstead|anchor|offshore|mooring|haven|estuar|inlet|mouth|\bbay\b|fjord|sound|strait", f):
        return "anchorage"
    if "archipelago" in f or "island group" in f or "islands" in f:
        return "islands"
    if "island" in f:
        return "island"
    if re.search(r"\b(cape|point|headland|peninsula)\b", f):
        return "cape"
    if re.search(r"\b(region|country|coast|province|kingdom|empire)\b", f):
        return "region"
    if "river" in f:
        return "river"
    if re.search(r"harbou?r|\bport\b|seaport|coastal", f):
        return "port"
    return "other"


def compatible(role, code):
    if role == "anchorage":
        return code in WATER
    if role == "port":
        return code in WATER | SETTLEMENT
    if role == "island":
        return code == "ISL"
    if role == "islands":
        return code == "ISLS"
    if role == "cape":
        return code in {"PT", "CAPE", "PEN"}
    if role == "river":
        return code in SETTLEMENT | {"STM","STMX","ESTY","FRT","FRY","LK","STMC"}
    return False


def entries(path):
    """Stream the tab-delimited GeoNames export, including alternate spellings."""
    with zipfile.ZipFile(path) as archive, archive.open(path.stem+".txt") as stream:
        for line in stream:
            fields = line.decode().split("\t")
            if len(fields) >= 9:
                yield fields


def record(fields):
    gid, name, _, _, lat, lon, _, kind, country = fields[:9]
    return dict(url=f"https://www.geonames.org/{int(gid)}/", name=name, country=country,
                feature=kind, latitude=float(lat), longitude=float(lon),
                population=int(fields[14].strip() or 0) if len(fields)>14 else 0)


def scan(reference, tasks):
    """Scan each required ZIP once. Keys map to (ISO code, search terms)."""
    files = defaultdict(set)
    for country, words in tasks.values():
        path = reference / (country+".zip")
        if not country or not path.is_file():
            path = reference / "cities5000.zip"
        for word in words:
            files[path].add((country, word))
    hits = defaultdict(list)
    for path, requests in files.items():
        if not path.is_file():
            continue
        wanted = {word for _,word in requests}
        for f in entries(path):
            _, name, ascii_name, aliases, _, _, _, kind, cc = f[:9]
            # ASCII names already remove diacritics. Fold alternate spellings on demand.
            forms = {name.casefold(),ascii_name.casefold(),*aliases.casefold().split(",")}
            matched = forms & wanted
            if kind in COAST or kind == "STM":
                for word in forms:
                    simple = fold(word)
                    matched.update({simple, base(simple)} & wanted)
            elif not matched and (aliases or "-" in name or "'" in name):
                matched.update(fold(word) for word in forms if fold_fast(word) in wanted)
            if not matched:
                continue
            candidate = record(f)
            for word in matched:
                for code in (cc, "") if cc else ("",):
                    if (code, word) in requests:
                        hits[code,word].append(candidate)
    return hits


def fold_fast(word):
    return " ".join(word.replace("’", "").replace("'", "").replace("-", " ").split())


def rank(records, words, role, shore=None, anchors=(), limit=12):
    """Rank every match before truncating. Route and coastline are hints, never proof."""
    ranked = {}
    for word, weight in words.items():
        for r in records.get(word, []):
            pos, code = coords(r), r["feature"]
            km = shore.km(pos) if shore else None
            nearby = min((distance(pos, a) for a in anchors), default=None)
            score = weight + (fold(r["name"]) == word)
            if compatible(role, code):
                score += 6
            elif role in {"port", "anchorage"} and code in SETTLEMENT:
                score += 1
            if code in SETTLEMENT:
                score += min(3, log10(1+r["population"])/2)
            if role in {"port", "anchorage", "cape"} and km is not None:
                score += 2 if km <= 5 else -5 if km > 25 else 0
            if nearby is not None:
                score += 1.5 if nearby < 200 else -2 if nearby > 3000 else 0
            if code.startswith(("PCL","ADM")) or code in REGIONAL:
                score += 4 if role == "region" else -6
            old = ranked.get(r["url"])
            if not old or score > old["score"]:
                ranked[r["url"]] = dict(r, matched=word, score=round(score, 2), coast_km=km,
                                        neighbour_km=round(nearby) if nearby is not None else None)
    return sorted(ranked.values(), key=lambda r: (-r["score"], r["url"]))[:limit]


def lookup(reference, items, shore=None):
    tasks = {}
    for k,item in items.items():
        p = item["proposal"]
        cc = p["country"].upper().strip()
        if cc == "UK":
            cc = "GB"
        if not re.fullmatch("[A-Z]{2}", cc):
            cc = ""
        tasks[k] = cc, terms(p, item["label"])
    hits = scan(reference, tasks)
    return {k: rank({w:hits[cc,w] for w in words}, words, intent(items[k]["proposal"]["feature"]),
                    shore, items[k].get("anchors", ())) for k,(cc,words) in tasks.items()}
