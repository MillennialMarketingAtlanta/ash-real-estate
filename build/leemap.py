"""Flat map of Lee County for the homepage "Explore" section.

Geography is real: county lines are US Census boundaries (plotly/datasets), roads and the
Chattahoochee River are Natural Earth 1:10m data. 
"""
import json, math, pathlib

DATA = pathlib.Path(__file__).resolve().parent / "data"
GEO = json.loads((DATA / "counties.json").read_text())
NET = json.loads((DATA / "roads.json").read_text())

LONC, LATC = -85.36, 32.60          # centre of Lee County
COS = math.cos(math.radians(LATC))
K = 1250                             # units per degree of latitude
ANG = 0.0                            # no rotation
SQ = 1.0                             # flat, top-down
LIFT = 0                            # how high the county stands
W, H = 1000, 640
CX, CY = 500, 315                    # where the county centre lands in the frame


def proj(lon, lat, z=0):
    x = (lon - LONC) * COS * K
    y = (LATC - lat) * K
    xr = x * math.cos(ANG) - y * math.sin(ANG)
    yr = (x * math.sin(ANG) + y * math.cos(ANG)) * SQ
    return CX + xr, CY + yr - z


def rings(geom):
    return geom["coordinates"] if geom["type"] == "Polygon" else [r for poly in geom["coordinates"] for r in poly]


def d_poly(ring, z=0):
    return "M" + " L".join("%.1f,%.1f" % proj(*p, z) for p in ring) + "Z"


def d_line(pts, z=0):
    return "M" + " L".join("%.1f,%.1f" % proj(*p, z) for p in pts)


def road_class(r):
    if r["level"] == "Interstate":
        return "rd-i"
    if r["level"] == "Federal":
        return "rd-us"
    return "rd-st"


# (name, lon, lat, area, label side)
PLACES = [
    ("Auburn", -85.4808, 32.6099, "auburn", "l"),
    ("Opelika", -85.3783, 32.6454, "opelika", "r"),
    ("Loachapoka", -85.5994, 32.6054, "county", "b"),
    ("Beauregard", -85.3560, 32.5370, "county", "r"),
    ("Salem", -85.2300, 32.6000, "county", "r"),
    ("Smiths Station", -85.0985, 32.5401, "county", "r"),
]
NEIGHBORS = [("Chambers", -85.25, 32.84), ("Macon", -85.58, 32.40), ("Russell", -85.25, 32.40),
             ("Tallapoosa", -85.76, 32.70), ("Georgia", -84.95, 32.75)]
# road shields: (label, kind, road name, lon, lat near where to place it)
SHIELDS = [("85", "i", "85", -85.64, 32.53), ("85", "i", "85", -85.17, 32.76), ("280", "us", "280", -85.00, 32.47),
           ("29", "us", "29", -85.70, 32.43), ("431", "us", "431", -85.36, 32.86)]


def nearest_on(name, lon, lat):
    best = None
    for r in NET["roads"]:
        if r["name"] != name:
            continue
        for p in r["pts"]:
            dd = (p[0] - lon) ** 2 + (p[1] - lat) ** 2
            if best is None or dd < best[0]:
                best = (dd, p)
    return best[1]


def lee_map():
    lee = rings(GEO["Lee"])
    out = [f'<svg class="lee-map" viewBox="0 0 {W} {H}" role="img" aria-label="Map of Lee County, Alabama, showing Auburn, Opelika, Loachapoka, Beauregard, Salem and Smiths Station, with Interstate 85 and the main highways">']
    out.append(f'''<defs>
  <radialGradient id="fade" cx="50%" cy="50%" r="62%"><stop offset="55%" stop-color="#fff"/><stop offset="100%" stop-color="#000"/></radialGradient>
  <mask id="vignette"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
  <clipPath id="leetop"><path d="{' '.join(d_poly(r, LIFT) for r in lee)}"/></clipPath>
  <linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cfc8bb"/><stop offset="1" stop-color="#b9b1a2"/></linearGradient>
  <linearGradient id="top" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#f3f0e8"/></linearGradient>
  <filter id="soft" x="-10%" y="-10%" width="120%" height="140%"><feGaussianBlur stdDeviation="14"/></filter>
</defs>''')

    # ground: neighbouring counties, river and roads, fading out at the edges
    ground = "".join(f'<path class="nb" d="{d_poly(r)}"/>' for n, g in GEO.items() if n != "Lee" for r in rings(g))
    ground += "".join(f'<path class="rv" d="{d_line(l)}"/>' for l in NET["rivers"])
    ground += "".join(f'<path class="{road_class(r)}" d="{d_line(r["pts"])}"/>' for r in sorted(NET["roads"], key=lambda r: r["level"] == "Interstate"))
    labels = "".join('<text class="nbl" x="%.0f" y="%.0f" text-anchor="middle">%s</text>' % (*proj(lo, la), n) for n, lo, la in NEIGHBORS)
    out.append(f'<g class="ground" mask="url(#vignette)">{ground}{labels}</g>')

    # the county, with roads drawn again on top of it
    top = "".join(f'<path class="top" d="{d_poly(r, LIFT)}"/>' for r in lee)
    top_roads = "".join(f'<path class="{road_class(r)}" d="{d_line(r["pts"], LIFT)}"/>' for r in sorted(NET["roads"], key=lambda r: r["level"] == "Interstate"))
    cx, cy = proj(-85.24, 32.505, LIFT)
    out.append(f'<g class="slab">{top}<g clip-path="url(#leetop)">{top_roads}</g>'
               f'<text class="county" x="{cx:.0f}" y="{cy:.0f}" text-anchor="middle">Lee County</text></g>')

    # road shields
    sh = ""
    for label, kind, road, lo, la in SHIELDS:
        p = nearest_on(road, lo, la)
        x, y = proj(*p)
        w = 14 + 9 * len(label)
        if kind == "i":
            sh += f'<g class="shield i"><rect x="{x - w / 2:.1f}" y="{y - 11:.1f}" width="{w}" height="22" rx="11"/><text x="{x:.1f}" y="{y + 5:.1f}" text-anchor="middle">{label}</text></g>'
        else:
            sh += f'<g class="shield us"><rect x="{x - w / 2:.1f}" y="{y - 11:.1f}" width="{w}" height="22" rx="4"/><text x="{x:.1f}" y="{y + 5:.1f}" text-anchor="middle">{label}</text></g>'
    out.append(f'<g class="shields" mask="url(#vignette)">{sh}</g>')

    # town pins standing on the raised county
    pins = ""
    for name, lo, la, area, side in PLACES:
        x, y = proj(lo, la, LIFT)
        big = area in ("auburn", "opelika")
        tx, ty, anchor = {"r": (x + 18, y + 7, "start"), "l": (x - 18, y + 7, "end"), "b": (x, y + 30, "middle")}[side]
        pins += (f'<g class="pin{" big" if big else ""}" data-area="{area}">'
                 f'<circle class="halo" cx="{x:.1f}" cy="{y:.1f}" r="{24 if big else 15}"/>'
                 f'<circle class="dot" cx="{x:.1f}" cy="{y:.1f}" r="{7 if big else 5}"/>'
                 f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}">{name}</text></g>')
    out.append(f'<g class="pins">{pins}</g></svg>')
    return "".join(out)
