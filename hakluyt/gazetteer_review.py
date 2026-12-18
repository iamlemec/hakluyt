"""Decisions for historical name research followed by geographic record selection."""
import re

from . import geography as geo


def point_allowed(record):
    """Administrative and regional records can support a name only."""
    if record.get("place_id") and "place_type" in record:
        return record["place_type"] == "point"
    kind = (record.get("feature") or "").strip().upper()
    return bool(kind) and not (
        kind.startswith(("ADM", "PCL", "RGN", "TERR", "POLITICAL ", "ADMINISTRATIVE "))
        or kind in {"AREA", "CONT", "ZN", "ZONE", "COUNTRY", "REGION", "CONTINENT",
                    "PROVINCE", "STATE", "MUNICIPALITY", "COUNTY", "DISTRICT"}
    )


def selection_input(items):
    groups = []
    for item in items:
        p = item["proposal"]
        records = [[n, r["name"], r["country"], r["feature"], r["latitude"], r["longitude"],
                    r["matched"], point_allowed(r) and bool(geo.coords(r)), r.get("population") or None,
                    r.get("coast_km"), r.get("neighbour_km"), r.get("place_id")]
                   for n, r in enumerate(item["records"], 1)]
        groups.append(dict(group=item["group"], label=item["label"], name=p["name"],
                           country=p["country"], feature=p["feature"], evidence=p["evidence"],
                           source=item["source"], candidates=records))
    return {"groups": groups}


def selections(items, reply):
    """Retain supported identities even if the selector cannot supply a usable point."""
    choices = {}
    groups = {item["group"]: item for item in items}
    for pick in reply["choices"]:
        j, n = pick["group"], pick["record"]
        if type(j) is not int or j not in groups or j in choices:
            raise ValueError(f"invalid group {j}")
        item = groups[j]
        if type(n) is not int or not 0 <= n <= len(item["records"]):
            raise ValueError(f"invalid record {n} for group {j}")
        if type(pick["supported"]) is not bool or type(pick["point"]) is not bool or not pick["why"].strip():
            raise ValueError(f"incomplete decision for group {j}")
        keep = pick["supported"] and bool(item["proposal"]["name"].strip())
        record = item["records"][n-1] if keep and n else {}
        point = pick["point"] and point_allowed(record) and bool(geo.coords(record))
        role = geo.intent(item["proposal"]["feature"])
        kind = record.get("feature", "").upper()
        land = kind in {"ISL", "PEN", "ISLAND", "PENINSULA"}
        if record.get("place_id") and geo.intent(kind) == "island":
            land = True
        if (item["proposal"].get("place_type") == "area" or role in {"region", "islands"}
                or kind in {"ISLS", "ARCHIPELAGO", "ISLAND GROUP"}
                or (role == "anchorage" and land)):
            point = False
        if record.get("place_id") and bool(geo.coords(record)) != point:
            # Linking a mapped ID would silently put its point back on this call.
            record = {}
        choices[j] = dict(named=keep, record=record, point=point, blocked=pick["point"] and not point,
                          reason=pick["why"])
    if len(choices) != len(items):
        raise ValueError("missing geographic decision")
    return choices


def decisions(packet, items, choices):
    """Build a review draft from numbered calls. Keep each group's evidence on its own calls."""
    places, citations, aliases = {}, {}, []
    for item in items:
        p = item["proposal"]
        pick = choices[item["group"]]
        target = packet["targets"][p["target"] - 1]
        if target["label"] != item["label"]:
            raise ValueError("group does not match the original label")
        keys = [c["call"] for c in target["calls"] if not p["rows"] or c["row"] in p["rows"]]
        if not keys:
            raise ValueError("empty group")
        notes = p["evidence"] + " " + pick["reason"]
        pid = pick["record"].get("place_id")
        if pick["named"] and not pid:
            source = pick["record"].get("url") or item["source"]
            location = source or "voyage " + keys[0]
            # Earlier research packets predate the atlas distinction.
            kind = p.get("place_type") or ("area" if geo.intent(p["feature"]) in {"region", "islands"} else "point")
            identity = (location, p["country"], p["feature"], p["name"], kind, pick["point"])
            if identity not in places:
                pid = f"group-{item['group']}"
                if not source:
                    citations[pid] = location
                    notes += " Name from the voyage account only. Geographic record unconfirmed."
                places[identity] = dict(place_id=pid, place_name=p["name"], country=p["country"],
                                        feature=p["feature"], place_type=kind, point=pick["point"],
                                        location_source=location, notes=notes)
            pid = places[identity]["place_id"]
        for key in keys:
            source = ("voyage " + key + " " + item["source"]).strip()
            aliases.append(dict(calls=[key], place_id=pid, identification_source=source, notes=notes))
    return dict(places=list(places.values()), decisions=aliases), citations


def warnings(item, choice):
    """Screen geography only. These tests never establish a historical identification."""
    p, r = item["proposal"], choice["record"]
    role = geo.intent(p["feature"])
    issues = []
    if choice["blocked"]:
        issues.append("point outside mapping rules")
    if not choice["point"]:
        return issues
    if role in {"port", "anchorage", "cape"} and (r.get("coast_km") or 0) > 25:
        issues.append("over 25 km from modern coast")
    if (r.get("neighbour_km") or 0) > 3000:
        issues.append("over 3000 km from nearest mapped adjacent call")
    if role == "anchorage" and r["feature"] not in geo.WATER and not r.get("place_id"):
        issues.append("substitute for anchorage")
    if re.search(r"\b(wreck|unnamed|unidentified|lost|relocated|unspecified)\b",
                 item["label"] + " " + p["feature"], re.I):
        issues.append("uncertain site")
    if any(geo.coords(other) and geo.distance(geo.coords(other),geo.coords(r)) > 25
           and (other.get("place_id") or other.get("score",0) >= r.get("score",10)-2)
           and point_allowed(other) for other in item["records"]):
        issues.append("competing points over 25 km apart")
    return issues


def quality(groups):
    """Use all batches so that aliases and homonyms are checked across packets."""
    flags, by_name, by_point = {}, {}, {}
    for key, (item, pick) in groups.items():
        p, r = item["proposal"], pick["record"]
        flags[key] = warnings(item, pick)
        if not pick["named"]:
            continue
        name = (geo.fold(p["name"]), p["country"])
        by_name.setdefault(name, []).append(key)
        if pick["point"]:
            by_point.setdefault(geo.coords(r), []).append(key)
    for keys in by_name.values():
        if len({geo.coords(groups[k][1]["record"]) if groups[k][1]["point"] else None
                for k in keys}) > 1:
            for k in keys:
                flags[k].append("different mappings for same name")
    for keys in by_point.values():
        if len({geo.fold(groups[k][0]["proposal"]["name"]) for k in keys}) > 1:
            for k in keys:
                flags[k].append("different names share a point")
    return flags


def recheck_reasons(target, item):
    """Use the extraction and the proposals only. Never consult reviewed identities."""
    reasons = []
    if any(c.get("ambiguous") for c in target["calls"]):
        reasons.append("ambiguous extraction")
    p = item["proposal"]
    if not p["name"] or (not item["records"] and not item["source"]):
        reasons.append("no identified record")
    if p["url"] and not item["source"]:
        reasons.append("unverified link")
    kinds = {r["feature"] for r in item["records"]}
    if any(k.startswith("PCL") for k in kinds) and kinds & {"ESTY", "INLT", "BAY", "CAPE"}:
        reasons.append("country or coastal feature")
    if re.search(r"\b(uncertain|tentative|plausible|possibly|probabl\w*|suggests?|"
                 r"disputed|conflict\w*|alternative\w*|unidentified|unresolved|"
                 r"competing|unclear|doubtful|unknown|inferred|conjectur\w*)\b", p["evidence"], re.I):
        reasons.append("uncertainty in account")
    if re.search(r"\b(isles|islands)\b", target["label"], re.I) and p["feature"].lower() == "island":
        reasons.append("singular and plural differ")
    if reasons == ["uncertainty in account"] and p["feature"].lower() == "region":
        return []
    return reasons
