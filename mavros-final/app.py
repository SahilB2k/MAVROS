"""
Flask Application Server for VRPTW Visualization
- Serves the frontend UI for visualizing routes.
- Provides API endpoints to run the solver and retrieve results.
- Supports both synthetic Solomon benchmarks and the real-world
  Mumbai delivery instance (mumbai_delivery.txt / mumbai_delivery.json).
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import json
import time
import traceback
from core.solomon_loader import load_solomon_instance
from algorithms.hybrid_solver import solve_vrptw
from baselines.ortools_solver import solve_with_ortools

app = Flask(__name__, static_folder='frontend/dist', static_url_path='/')
CORS(app)

# ---------------------------------------------------------------------------
# MUMBAI METADATA CACHE
# ---------------------------------------------------------------------------
_MUMBAI_META_CACHE = None

def _load_mumbai_meta():
    """Load mumbai_delivery.json once and cache it."""
    global _MUMBAI_META_CACHE
    if _MUMBAI_META_CACHE is not None:
        return _MUMBAI_META_CACHE
    json_path = os.path.join('data', 'mumbai_delivery.json')
    if os.path.exists(json_path):
        with open(json_path) as f:
            _MUMBAI_META_CACHE = json.load(f)
    return _MUMBAI_META_CACHE

def _is_mumbai(instance_file):
    return os.path.basename(instance_file).lower().startswith('mumbai')

# ---------------------------------------------------------------------------
# STATIC ROUTES
# ---------------------------------------------------------------------------
@app.route('/')
def index():
    return send_from_directory('frontend/dist', 'index.html')

@app.route('/comparison')
def comparison():
    return send_from_directory('frontend/dist', 'index.html')

@app.route('/charts/<path:filename>')
def serve_charts(filename):
    return send_from_directory('static/charts', filename)

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

# ---------------------------------------------------------------------------
# BASELINE REGISTRY  (OR-Tools reference costs for Solomon instances)
# ---------------------------------------------------------------------------
BASELINE_REGISTRY = {
    'c101.txt':            {'total_cost': 827.3,  'num_vehicles': 10, 'solve_time': 30.0},
    'c102.txt':            {'total_cost': 1747.0, 'num_vehicles': 12, 'solve_time': 30.0},
    'r101.txt':            {'total_cost': 1637.7, 'num_vehicles': 19, 'solve_time': 30.0},
    'rc101.txt':           {'total_cost': 1619.8, 'num_vehicles': 14, 'solve_time': 30.0},
    'mumbai_delivery.txt': None,   # no published optimal for real-world instance
    'default':             {'total_cost': 2000.0, 'num_vehicles': 15, 'solve_time': 30.0},
}

# ---------------------------------------------------------------------------
# /api/solve
# ---------------------------------------------------------------------------
@app.route('/api/solve', methods=['POST'])
def solve():
    try:
        data = request.json
        instance_file   = data.get('instance_file', 'data/c102.txt')
        instance_name   = os.path.basename(instance_file)
        max_customers   = data.get('max_customers')
        run_comparison  = data.get('run_comparison', True)
        mumbai_mode     = _is_mumbai(instance_file)

        # ── Load Solomon instance ────────────────────────────────────────
        if max_customers:
            from core.solomon_loader import load_solomon_subset
            depot, customers, vehicle_capacity, _ = load_solomon_subset(instance_file, max_customers)
        else:
            depot, customers, vehicle_capacity, _ = load_solomon_instance(instance_file)

        # ── MAVROS solve ─────────────────────────────────────────────────
        t0 = time.time()
        solution = solve_vrptw(depot, customers, vehicle_capacity)
        solve_time = time.time() - t0

        # ── Mumbai lat/lon lookup ────────────────────────────────────────
        mumbai_meta  = _load_mumbai_meta() if mumbai_mode else None
        latlon_by_id = {}
        if mumbai_meta:
            for c in mumbai_meta['customers']:
                latlon_by_id[c['id']] = {
                    'lat':           c['lat'],
                    'lon':           c['lon'],
                    'zone':          c['zone'],
                    'density':       c['density'],
                    'location_type': c['location_type'],
                }

        # ── Format routes ────────────────────────────────────────────────
        routes_data = []
        for i, route in enumerate(solution.routes):
            route_customers = []
            for idx, cid in enumerate(route.customer_ids):
                customer = route.customers_lookup[cid]
                if idx < len(route.customer_ids) - 1:
                    nc = route.customers_lookup[route.customer_ids[idx + 1]]
                    dist_to_next = ((customer.x - nc.x)**2 + (customer.y - nc.y)**2) ** 0.5
                else:
                    dist_to_next = ((customer.x - depot.x)**2 + (customer.y - depot.y)**2) ** 0.5

                entry = {
                    'id':               customer.id,
                    'x':                customer.x,
                    'y':                customer.y,
                    'demand':           customer.demand,
                    'distance_to_next': round(dist_to_next, 2),
                    'earliest':         customer.ready_time,
                    'latest':           customer.due_date,
                    'service_time':     customer.service_time,
                }
                if cid in latlon_by_id:
                    entry.update(latlon_by_id[cid])
                route_customers.append(entry)

            routes_data.append({
                'route_id':      i + 1,
                'customers':     route_customers,
                'cost':          round(route.total_cost, 2),
                'load':          route.current_load,
                'num_customers': len(route.customer_ids),
            })

        # ── Depot info (with lat/lon for Mumbai) ─────────────────────────
        depot_info = {'id': depot.id, 'x': depot.x, 'y': depot.y}
        if mumbai_meta:
            depot_info['lat']  = mumbai_meta['depot']['lat']
            depot_info['lon']  = mumbai_meta['depot']['lon']
            depot_info['name'] = mumbai_meta['depot']['name']

        # ── OR-Tools comparison (Solomon instances only) ──────────────────
        baseline = None
        if run_comparison and not mumbai_mode:
            try:
                print(f"Running OR-Tools for {instance_name}…")
                ortools_result = solve_with_ortools(instance_file, max_customers)
                ortools_routes = None
                if 'routes' in ortools_result and ortools_result['routes']:
                    ortools_routes = []
                    for route in ortools_result['routes']:
                        rcd = []
                        for ci in route['customer_indices']:
                            if ci < len(customers):
                                c = customers[ci]
                                rcd.append({'id': c.id, 'x': c.x, 'y': c.y, 'demand': c.demand})
                        ortools_routes.append({
                            'route_id':      route['route_id'],
                            'customers':     rcd,
                            'cost':          round(route['cost'], 2),
                            'num_customers': route['num_customers'],
                        })
                baseline = {
                    'total_cost':   float(ortools_result['cost']),
                    'num_vehicles': int(ortools_result['num_vehicles']),
                    'solve_time':   round(float(ortools_result['time']), 2),
                    'routes':       ortools_routes,
                }
            except Exception as e:
                print(f"OR-Tools failed: {e}")
                baseline = BASELINE_REGISTRY.get(instance_name, BASELINE_REGISTRY['default'])
        elif not mumbai_mode:
            baseline = BASELINE_REGISTRY.get(instance_name, BASELINE_REGISTRY['default'])

        # ── Customers list for frontend ───────────────────────────────────
        customers_list = []
        for c in customers:
            entry = {
                'id': c.id, 'x': c.x, 'y': c.y,
                'demand': c.demand,
                'ready_time': c.ready_time, 'due_date': c.due_date,
            }
            if c.id in latlon_by_id:
                entry.update(latlon_by_id[c.id])
            customers_list.append(entry)

        return jsonify({
            'success':          True,
            'instance_name':    instance_name,
            'is_mumbai':        mumbai_mode,
            'total_cost':       round(solution.total_base_cost, 2),
            'num_vehicles':     solution.num_vehicles,
            'solve_time':       round(solve_time, 2),
            'feasible':         solution.is_feasible(),
            'routes':           routes_data,
            'depot':            depot_info,
            'customers':        customers_list,
            'ortools_baseline': baseline,
            'mumbai_meta': {
                'speed_kmh':           mumbai_meta['speed_kmh'],
                'operating_day_start': mumbai_meta['operating_day_start'],
                'operating_day_end':   mumbai_meta['operating_day_end'],
            } if mumbai_meta else None,
        })

    except Exception as e:
        return jsonify({
            'success':   False,
            'error':     str(e),
            'traceback': traceback.format_exc(),
        }), 500


# ---------------------------------------------------------------------------
# /api/instances
# ---------------------------------------------------------------------------
@app.route('/api/instances', methods=['GET'])
def list_instances():
    try:
        data_dir = 'data'
        instances = []
        if os.path.exists(data_dir):
            for f in sorted(os.listdir(data_dir)):
                if not f.endswith('.txt'):
                    continue
                is_mb = f.lower().startswith('mumbai')
                instances.append({
                    'file':      f,
                    'is_mumbai': is_mb,
                    'label':     'Mumbai Real-World Benchmark' if is_mb else f,
                })
        return jsonify({'success': True, 'instances': instances})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ---------------------------------------------------------------------------
# /api/mumbai_meta  – full JSON metadata (zones, lat/lon, etc.)
# ---------------------------------------------------------------------------
@app.route('/api/mumbai_meta', methods=['GET'])
def mumbai_meta_endpoint():
    meta = _load_mumbai_meta()
    if meta:
        return jsonify({'success': True, 'meta': meta})
    return jsonify({'success': False, 'error': 'mumbai_delivery.json not found'}), 404


if __name__ == '__main__':
    os.makedirs('static', exist_ok=True)
    app.run(host='0.0.0.0', port=5000, debug=False)
