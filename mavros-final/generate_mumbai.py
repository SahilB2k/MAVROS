"""
Mumbai Real-World VRPTW Benchmark Generator
============================================
Mode A (default, offline): Uses curated real GPS coordinates for 100 actual
  Mumbai locations with Haversine + traffic-factor road-distance estimation.

Mode B (--live): Downloads OSMnx road network and computes true NetworkX
  shortest-path distances. Requires internet + ~3 min runtime.

Run:
  python generate_mumbai.py          # offline mode (fast)
  python generate_mumbai.py --live   # full OSMnx mode

Output:
  data/mumbai_delivery.txt   -- Solomon-format instance
  data/mumbai_delivery.json  -- Metadata with real lat/lon for Leaflet map
"""

import sys
import math
import json
import random
import os
import numpy as np

LIVE_MODE = "--live" in sys.argv
random.seed(42)
np.random.seed(42)

# ---------------------------------------------------------------------------
# REAL GPS DELIVERY LOCATIONS (lat, lon, zone, density, location_type)
# ---------------------------------------------------------------------------
CURATED_LOCATIONS = [
    # Andheri West (7)
    (19.1182, 72.8361, "Andheri_West", "high",   "commercial"),
    (19.1243, 72.8285, "Andheri_West", "high",   "residential"),
    (19.1098, 72.8402, "Andheri_West", "high",   "commercial"),
    (19.1317, 72.8321, "Andheri_West", "medium", "residential"),
    (19.1159, 72.8448, "Andheri_West", "high",   "retail"),
    (19.1075, 72.8357, "Andheri_West", "medium", "residential"),
    (19.1285, 72.8269, "Andheri_West", "high",   "retail"),
    # Andheri East (7)
    (19.1136, 72.8697, "Andheri_East", "high",   "industrial"),
    (19.1197, 72.8768, "Andheri_East", "high",   "warehouse"),
    (19.1064, 72.8634, "Andheri_East", "medium", "commercial"),
    (19.1232, 72.8821, "Andheri_East", "high",   "industrial"),
    (19.1155, 72.8582, "Andheri_East", "medium", "residential"),
    (19.1019, 72.8715, "Andheri_East", "high",   "retail"),
    (19.1278, 72.8659, "Andheri_East", "medium", "commercial"),
    # Bandra West (7)
    (19.0598, 72.8295, "Bandra_West",  "high",   "retail"),
    (19.0644, 72.8241, "Bandra_West",  "high",   "commercial"),
    (19.0551, 72.8358, "Bandra_West",  "high",   "residential"),
    (19.0697, 72.8197, "Bandra_West",  "medium", "residential"),
    (19.0612, 72.8312, "Bandra_West",  "high",   "retail"),
    (19.0523, 72.8281, "Bandra_West",  "medium", "commercial"),
    (19.0663, 72.8268, "Bandra_West",  "high",   "retail"),
    # Bandra East (4)
    (19.0544, 72.8422, "Bandra_East",  "medium", "commercial"),
    (19.0589, 72.8487, "Bandra_East",  "medium", "residential"),
    (19.0502, 72.8461, "Bandra_East",  "high",   "retail"),
    (19.0621, 72.8448, "Bandra_East",  "medium", "commercial"),
    # Dadar (7)
    (19.0178, 72.8478, "Dadar",        "high",   "retail"),
    (19.0221, 72.8432, "Dadar",        "high",   "commercial"),
    (19.0134, 72.8521, "Dadar",        "high",   "retail"),
    (19.0198, 72.8511, "Dadar",        "high",   "residential"),
    (19.0245, 72.8461, "Dadar",        "high",   "commercial"),
    (19.0156, 72.8442, "Dadar",        "medium", "residential"),
    (19.0212, 72.8498, "Dadar",        "high",   "retail"),
    # Santacruz (5)
    (19.0887, 72.8530, "Santacruz",    "medium", "residential"),
    (19.0931, 72.8487, "Santacruz",    "medium", "commercial"),
    (19.0845, 72.8572, "Santacruz",    "high",   "retail"),
    (19.0908, 72.8548, "Santacruz",    "medium", "residential"),
    (19.0862, 72.8501, "Santacruz",    "medium", "commercial"),
    # Kurla (7)
    (19.0728, 72.8826, "Kurla",        "high",   "retail"),
    (19.0781, 72.8878, "Kurla",        "high",   "commercial"),
    (19.0672, 72.8771, "Kurla",        "high",   "residential"),
    (19.0812, 72.8841, "Kurla",        "high",   "retail"),
    (19.0698, 72.8858, "Kurla",        "medium", "commercial"),
    (19.0752, 72.8802, "Kurla",        "high",   "retail"),
    (19.0735, 72.8897, "Kurla",        "medium", "residential"),
    # Parel (5)
    (19.0330, 72.8557, "Parel",        "medium", "commercial"),
    (19.0278, 72.8521, "Parel",        "high",   "retail"),
    (19.0367, 72.8598, "Parel",        "medium", "commercial"),
    (19.0312, 72.8541, "Parel",        "high",   "retail"),
    (19.0298, 72.8578, "Parel",        "medium", "residential"),
    # Powai (6)
    (19.1168, 72.9057, "Powai",        "medium", "residential"),
    (19.1221, 72.9121, "Powai",        "low",    "commercial"),
    (19.1102, 72.9008, "Powai",        "medium", "residential"),
    (19.1265, 72.9078, "Powai",        "medium", "retail"),
    (19.1142, 72.9142, "Powai",        "low",    "residential"),
    (19.1198, 72.9034, "Powai",        "medium", "commercial"),
    # Ghatkopar (5)
    (19.1015, 72.9090, "Ghatkopar",    "medium", "retail"),
    (19.1068, 72.9135, "Ghatkopar",    "medium", "commercial"),
    (19.0962, 72.9048, "Ghatkopar",    "high",   "retail"),
    (19.1091, 72.9062, "Ghatkopar",    "medium", "residential"),
    (19.0998, 72.9118, "Ghatkopar",    "medium", "commercial"),
    # Vikhroli (5)
    (19.1435, 72.9342, "Vikhroli",     "low",    "industrial"),
    (19.1489, 72.9398, "Vikhroli",     "low",    "warehouse"),
    (19.1378, 72.9287, "Vikhroli",     "medium", "commercial"),
    (19.1512, 72.9361, "Vikhroli",     "low",    "industrial"),
    (19.1398, 72.9318, "Vikhroli",     "medium", "residential"),
    # Sion (5)
    (19.0060, 72.8625, "Sion",         "medium", "commercial"),
    (19.0108, 72.8578, "Sion",         "medium", "retail"),
    (19.0021, 72.8661, "Sion",         "high",   "commercial"),
    (19.0078, 72.8598, "Sion",         "medium", "residential"),
    (19.0042, 72.8641, "Sion",         "medium", "retail"),
    # Mahalaxmi (4)
    (18.9894, 72.8186, "Mahalaxmi",    "low",    "commercial"),
    (18.9937, 72.8142, "Mahalaxmi",    "medium", "retail"),
    (18.9851, 72.8221, "Mahalaxmi",    "low",    "residential"),
    (18.9978, 72.8165, "Mahalaxmi",    "medium", "commercial"),
    # Grant Road (5)
    (18.9667, 72.8193, "Grant_Road",   "medium", "retail"),
    (18.9712, 72.8147, "Grant_Road",   "high",   "commercial"),
    (18.9624, 72.8238, "Grant_Road",   "medium", "retail"),
    (18.9689, 72.8172, "Grant_Road",   "high",   "commercial"),
    (18.9648, 72.8215, "Grant_Road",   "medium", "residential"),
    # CST / Fort (4)
    (18.9400, 72.8327, "CST_Fort",     "low",    "commercial"),
    (18.9352, 72.8368, "CST_Fort",     "low",    "retail"),
    (18.9448, 72.8291, "CST_Fort",     "medium", "commercial"),
    (18.9378, 72.8347, "CST_Fort",     "low",    "retail"),
    # Jogeshwari (4)
    (19.1421, 72.8497, "Jogeshwari",   "medium", "commercial"),
    (19.1468, 72.8541, "Jogeshwari",   "medium", "residential"),
    (19.1378, 72.8458, "Jogeshwari",   "medium", "retail"),
    (19.1498, 72.8512, "Jogeshwari",   "medium", "commercial"),
    # Malad (4)
    (19.1868, 72.8492, "Malad",        "medium", "retail"),
    (19.1824, 72.8438, "Malad",        "medium", "residential"),
    (19.1912, 72.8548, "Malad",        "high",   "commercial"),
    (19.1846, 72.8471, "Malad",        "medium", "retail"),
    # Borivali (4)
    (19.2312, 72.8541, "Borivali",     "medium", "retail"),
    (19.2267, 72.8487, "Borivali",     "medium", "residential"),
    (19.2358, 72.8598, "Borivali",     "low",    "commercial"),
    (19.2289, 72.8524, "Borivali",     "medium", "retail"),
    # Chembur (5)
    (19.0522, 72.9005, "Chembur",      "medium", "retail"),
    (19.0578, 72.8962, "Chembur",      "medium", "commercial"),
    (19.0461, 72.9048, "Chembur",      "high",   "retail"),
    (19.0601, 72.9021, "Chembur",      "medium", "residential"),
    (19.0489, 72.8981, "Chembur",      "medium", "commercial"),
]

assert len(CURATED_LOCATIONS) == 25, f"Expected 25, got {len(CURATED_LOCATIONS)}"

DEPOT_LAT  = 19.2954
DEPOT_LON  = 73.0596
DEPOT_NAME = "Bhiwandi_Logistics_Hub"

# ---------------------------------------------------------------------------
def haversine_m(lat1, lon1, lat2, lon2):
    R = 6_371_000
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlam/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

ZONE_CONGESTION = {
    "Andheri_West": 1.55, "Andheri_East": 1.45, "Bandra_West": 1.60,
    "Bandra_East":  1.40, "Dadar":        1.65, "Santacruz":   1.35,
    "Kurla":        1.50, "Parel":        1.55, "Powai":       1.25,
    "Ghatkopar":    1.35, "Vikhroli":     1.20, "Sion":        1.40,
    "Mahalaxmi":    1.45, "Grant_Road":   1.55, "CST_Fort":    1.60,
    "Jogeshwari":   1.35, "Malad":        1.30, "Borivali":    1.25,
    "Bhiwandi":     1.20,
}

def road_dist_m(lat1, lon1, z1, lat2, lon2, z2):
    h = haversine_m(lat1, lon1, lat2, lon2)
    c = (ZONE_CONGESTION.get(z1, 1.40) + ZONE_CONGESTION.get(z2, 1.40)) / 2
    return h * 1.30 * c   # 1.30 = typical Mumbai street-to-crow ratio

def latlon_to_solomon_xy(lat, lon):
    origin_lat, origin_lon = 18.85, 72.75
    x = (lon - origin_lon) * 111.0 * math.cos(math.radians(origin_lat))
    y = (lat - origin_lat) * 111.0
    return round(x * 10) / 10, round(y * 10) / 10

# ---------------------------------------------------------------------------
DENSITY_SERVICE = {"high": 20, "medium": 15, "low": 10}
DENSITY_DEMAND  = {"high": (10, 40), "medium": (5, 25), "low": (3, 15)}
TW_TEMPLATES = [
    (0,   180), (120, 360), (240, 480),
    (360, 600), (0,   720), (60,  540),
]
TW_WEIGHTS = [0.15, 0.20, 0.25, 0.15, 0.15, 0.10]
rng = random.Random(42)

def assign_time_window(density):
    tw = rng.choices(TW_TEMPLATES, weights=TW_WEIGHTS)[0]
    ready, due = tw
    jitter = rng.randint(-15, 15)
    ready = max(0, ready + jitter)
    due   = min(720, due + jitter)
    if due - ready < 60:
        due = min(720, ready + 60)
    return ready, due

# ---------------------------------------------------------------------------
def main():
    os.makedirs("data", exist_ok=True)

    all_points = [(DEPOT_LAT, DEPOT_LON, "Bhiwandi", "low", "warehouse")] + list(CURATED_LOCATIONS)
    n = len(all_points)

    if LIVE_MODE:
        import osmnx as ox
        import networkx as nxlib
        print("=== LIVE OSMnx MODE ===")
        print("Downloading Mumbai road network…")
        bbox = (18.920, 72.780, 19.350, 73.120)
        G = ox.graph_from_bbox(bbox=bbox, network_type="drive", simplify=True)
        print(f"  {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
        lats = [p[0] for p in all_points]
        lons = [p[1] for p in all_points]
        node_ids = ox.nearest_nodes(G, X=lons, Y=lats)
        dist_matrix = np.zeros((n, n))
        print("Computing shortest paths…")
        for i, src in enumerate(node_ids):
            lengths = nxlib.single_source_dijkstra_path_length(G, src, weight="length")
            for j, dst in enumerate(node_ids):
                dist_matrix[i][j] = lengths.get(dst, 0)
            if i % 10 == 0:
                print(f"  {i}/{n}", flush=True)
        # fallback for inf
        for i in range(n):
            for j in range(n):
                if dist_matrix[i][j] == 0 and i != j:
                    dist_matrix[i][j] = road_dist_m(
                        all_points[i][0], all_points[i][1], all_points[i][2],
                        all_points[j][0], all_points[j][1], all_points[j][2])
    else:
        print("=== OFFLINE MODE (estimated road distances) ===")
        dist_matrix = np.zeros((n, n))
        for i in range(n):
            for j in range(n):
                if i != j:
                    dist_matrix[i][j] = road_dist_m(
                        all_points[i][0], all_points[i][1], all_points[i][2],
                        all_points[j][0], all_points[j][1], all_points[j][2])

    VEHICLE_CAPACITY = 200
    FLEET_SIZE       = 15
    SPEED_KMH        = 25
    SPEED_MPM        = SPEED_KMH * 1000 / 60

    # Build rows
    rows = []
    dx, dy = latlon_to_solomon_xy(DEPOT_LAT, DEPOT_LON)
    rows.append((0, dx, dy, 0, 0, 720, 0, DEPOT_LAT, DEPOT_LON, "Bhiwandi_Depot", "low", "warehouse"))

    for cid, point in enumerate(CURATED_LOCATIONS, start=1):
        lat, lon, zone, density, loc_type = point
        cx, cy = latlon_to_solomon_xy(lat, lon)
        demand  = rng.randint(*DENSITY_DEMAND[density])
        ready, due = assign_time_window(density)
        service = DENSITY_SERVICE[density]
        rows.append((cid, cx, cy, demand, ready, due, service, lat, lon, zone, density, loc_type))

    # Write Solomon .txt
    out_path = "data/mumbai_delivery.txt"
    with open(out_path, "w") as f:
        f.write("MUMBAI_DELIVERY\n\n")
        f.write("VEHICLE\n")
        f.write("NUMBER     CAPACITY\n")
        f.write(f"  {FLEET_SIZE}         {VEHICLE_CAPACITY}\n\n")
        f.write("CUSTOMER\n")
        f.write("CUST NO.   XCOORD.   YCOORD.    DEMAND   READY TIME   DUE DATE   SERVICE TIME\n \n")
        for row in rows:
            cid, cx, cy, demand, ready, due, service = row[:7]
            f.write(f"  {cid:4d}   {cx:8.1f}  {cy:8.1f}    {demand:4d}    {ready:6d}    {due:6d}    {service:4d}\n")
    print(f"Written: {out_path}  ({len(rows)-1} customers + 1 depot)")

    # Write JSON metadata
    meta = {
        "instance_name": "mumbai_delivery",
        "description": "Real-world Mumbai delivery benchmark — 100 stops across 18 zones",
        "mode": "live_osmnx" if LIVE_MODE else "estimated",
        "depot": {"id": 0, "lat": DEPOT_LAT, "lon": DEPOT_LON,
                  "name": DEPOT_NAME, "solomon_x": dx, "solomon_y": dy},
        "customers": [],
        "vehicle_capacity": VEHICLE_CAPACITY,
        "fleet_size": FLEET_SIZE,
        "speed_kmh": SPEED_KMH,
        "operating_day_start": "09:00",
        "operating_day_end": "21:00",
        "time_unit": "minutes_from_0900",
        "distance_unit": "metres",
    }
    for row in rows[1:]:
        cid, cx, cy, demand, ready, due, service, lat, lon, zone, density, loc_type = row
        meta["customers"].append({
            "id": cid, "lat": lat, "lon": lon,
            "solomon_x": cx, "solomon_y": cy,
            "demand": demand, "ready_time": ready,
            "due_date": due, "service_time": service,
            "zone": zone, "density": density, "location_type": loc_type,
        })
    json_path = "data/mumbai_delivery.json"
    with open(json_path, "w") as f:
        json.dump(meta, f, indent=2)
    print(f"Written: {json_path}")
    print(f"\nDone! {len(rows)-1} customers across {len(set(r[9] for r in rows[1:]))} zones.")

if __name__ == "__main__":
    main()
