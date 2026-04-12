# """
# OR-Tools baseline solver for comparison
# Runs in separate process to avoid memory conflicts
# """

# import time
# import math
# from typing import Optional, Dict


# def solve_with_ortools(instance_file: str, max_customers: Optional[int] = None,
#                        time_limit_seconds: int = 90) -> Dict:
#     """
#     Solve VRPTW using OR-Tools.
#     time_limit_seconds should match your solver's runtime for a fair comparison.
#     """
#     try:
#         from ortools.constraint_solver import routing_enums_pb2
#         from ortools.constraint_solver import pywrapcp
#         from core.solomon_loader import load_solomon_instance, load_solomon_subset
#     except ImportError:
#         raise ImportError("OR-Tools not installed. Install with: pip install ortools")

#     # Load instance
#     if max_customers:
#         depot, customers, vehicle_capacity, fleet_size = load_solomon_subset(
#             instance_file, max_customers
#         )
#     else:
#         depot, customers, vehicle_capacity, fleet_size = load_solomon_instance(instance_file)

#     num_customers = len(customers)
#     num_vehicles  = fleet_size if fleet_size else num_customers

#     # Scale factor for arc COSTS only so OR-Tools gets integer precision.
#     # Time window constraints use original unscaled values — do NOT scale them.
#     SCALE = 100

#     def _node(idx):
#         return depot if idx == 0 else customers[idx - 1]

#     def distance_callback(from_index, to_index):
#         """Scaled integer distance — used for arc cost optimisation."""
#         a = _node(manager.IndexToNode(from_index))
#         b = _node(manager.IndexToNode(to_index))
#         return int(math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2) * SCALE)

#     def time_callback(from_index, to_index):
#         """Unscaled integer travel time — must match time window units."""
#         a = _node(manager.IndexToNode(from_index))
#         b = _node(manager.IndexToNode(to_index))
#         return int(math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2))

#     def demand_callback(from_index):
#         node = manager.IndexToNode(from_index)
#         return 0 if node == 0 else customers[node - 1].demand

#     # Routing setup
#     manager = pywrapcp.RoutingIndexManager(num_customers + 1, num_vehicles, 0)
#     routing = pywrapcp.RoutingModel(manager)

#     # Arc cost: scaled distances
#     transit_idx = routing.RegisterTransitCallback(distance_callback)
#     routing.SetArcCostEvaluatorOfAllVehicles(transit_idx)

#     # Time dimension: unscaled so time windows stay valid
#     time_idx = routing.RegisterTransitCallback(time_callback)
#     routing.AddDimension(
#         time_idx,
#         100,    # waiting time slack
#         99999,  # max time per vehicle
#         False,
#         "Time"
#     )
#     time_dim = routing.GetDimensionOrDie("Time")

#     # Time window constraints — original ready_time / due_date, no scaling
#     for i, customer in enumerate(customers):
#         idx = manager.NodeToIndex(i + 1)
#         time_dim.CumulVar(idx).SetRange(
#             int(customer.ready_time),
#             int(customer.due_date)
#         )

#     # Capacity constraint
#     demand_idx = routing.RegisterUnaryTransitCallback(demand_callback)
#     routing.AddDimensionWithVehicleCapacity(
#         demand_idx,
#         0,
#         [vehicle_capacity] * num_vehicles,
#         True,
#         "Capacity"
#     )

#     # Search parameters
#     search_parameters = pywrapcp.DefaultRoutingSearchParameters()
#     search_parameters.first_solution_strategy = (
#         routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
#     )
#     search_parameters.local_search_metaheuristic = (
#         routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
#     )
#     search_parameters.time_limit.seconds = time_limit_seconds

#     # Solve
#     start_time = time.time()
#     solution   = routing.SolveWithParameters(search_parameters)
#     solve_time = time.time() - start_time

#     if solution:
#         total_distance    = 0
#         num_vehicles_used = 0
#         routes_data       = []

#         for vehicle_id in range(num_vehicles):
#             index           = routing.Start(vehicle_id)
#             route_distance  = 0
#             route_customers = []

#             while not routing.IsEnd(index):
#                 node = manager.IndexToNode(index)
#                 if node != 0:
#                     route_customers.append(node - 1)
#                 prev_index = index
#                 index = solution.Value(routing.NextVar(index))
#                 route_distance += routing.GetArcCostForVehicle(
#                     prev_index, index, vehicle_id
#                 )

#             if route_customers:
#                 num_vehicles_used += 1
#                 total_distance    += route_distance
#                 routes_data.append({
#                     'route_id':         num_vehicles_used,
#                     'customer_indices': route_customers,
#                     'cost':             route_distance / SCALE,
#                     'num_customers':    len(route_customers)
#                 })

#         return {
#             'cost':             total_distance / SCALE,  # descale to real units
#             'time':             solve_time,
#             'num_vehicles':     num_vehicles_used,
#             'routes':           routes_data,
#             'feasible':         True,
#             'feasibility_rate': 1.0,  # fraction — metrics code multiplies by 100
#         }
#     else:
#         return {
#             'cost':             float('inf'),
#             'time':             solve_time,
#             'num_vehicles':     0,
#             'feasible':         False,
#             'feasibility_rate': 0.0,
#         }


# """
# OR-Tools baseline solver for comparison
# Runs in separate process to avoid memory conflicts
# """

# import time
# import math
# from typing import Optional, Dict


# def solve_with_ortools(instance_file: str, max_customers: Optional[int] = None,
#                        time_limit_seconds: int = 90) -> Dict:
#     """
#     Solve VRPTW using OR-Tools.
#     Automatically detects tight vs loose window instances and adjusts strategy.
#     """
#     try:
#         from ortools.constraint_solver import routing_enums_pb2
#         from ortools.constraint_solver import pywrapcp
#         from core.solomon_loader import load_solomon_instance, load_solomon_subset
#     except ImportError:
#         raise ImportError("OR-Tools not installed. Install with: pip install ortools")

#     # Load instance
#     if max_customers:
#         depot, customers, vehicle_capacity, fleet_size = load_solomon_subset(
#             instance_file, max_customers
#         )
#     else:
#         depot, customers, vehicle_capacity, fleet_size = load_solomon_instance(instance_file)

#     num_customers = len(customers)
#     num_vehicles  = fleet_size if fleet_size else num_customers

#     # DEBUG — remove after fixing
#     c = customers[0]
#     print(f"DEBUG fields: {vars(c) if hasattr(c, '__dict__') else dir(c)}")
#     print(f"DEBUG values: ready={getattr(c, 'ready_time', 'MISSING')} due={getattr(c, 'due_date', 'MISSING')} demand={getattr(c, 'demand', 'MISSING')}")
#     print(f"DEBUG fleet_size={fleet_size}, num_vehicles={num_vehicles}, num_customers={num_customers}")

#     # Detect instance type from filename for strategy selection

#     # Detect instance type from filename for strategy selection
#     import os
#     fname = os.path.basename(instance_file).upper()
#     # R1, C1, RC1 = tight windows; R2, C2, RC2 = loose windows
#     is_tight = any(fname.startswith(p) for p in ['R1', 'C1', 'RC1'])

#     SCALE = 100

#     def _node(idx):
#         return depot if idx == 0 else customers[idx - 1]

#     def distance_callback(from_index, to_index):
#         a = _node(manager.IndexToNode(from_index))
#         b = _node(manager.IndexToNode(to_index))
#         return int(math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2) * SCALE)

#     def time_callback(from_index, to_index):
#         """Unscaled — must match time window units."""
#         a = _node(manager.IndexToNode(from_index))
#         b = _node(manager.IndexToNode(to_index))
#         return int(math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2))

#     def demand_callback(from_index):
#         node = manager.IndexToNode(from_index)
#         return 0 if node == 0 else customers[node - 1].demand

#     manager = pywrapcp.RoutingIndexManager(num_customers + 1, num_vehicles, 0)
#     routing = pywrapcp.RoutingModel(manager)

#     transit_idx = routing.RegisterTransitCallback(distance_callback)
#     routing.SetArcCostEvaluatorOfAllVehicles(transit_idx)

#     time_idx = routing.RegisterTransitCallback(time_callback)
#     routing.AddDimension(
#         time_idx,
#         100,    # waiting time slack — unscaled
#         99999,  # max time per vehicle — unscaled
#         False,
#         "Time"
#     )
#     time_dim = routing.GetDimensionOrDie("Time")

#     # Time window constraints — original units, no scaling
#     for i, customer in enumerate(customers):
#         idx = manager.NodeToIndex(i + 1)
#         time_dim.CumulVar(idx).SetRange(
#             int(customer.ready_time),
#             int(customer.due_date)
#         )

#     # Capacity constraint
#     demand_idx = routing.RegisterUnaryTransitCallback(demand_callback)
#     routing.AddDimensionWithVehicleCapacity(
#         demand_idx, 0, [vehicle_capacity] * num_vehicles, True, "Capacity"
#     )

#     # --- Strategy selection ---
#     # Tight window instances (R1, C1, RC1) need a time-window-aware
#     # first solution strategy to find any feasible solution at all.
#     # Loose window instances work fine with PATH_CHEAPEST_ARC.
#     search_parameters = pywrapcp.DefaultRoutingSearchParameters()

#     if is_tight:
#         search_parameters.first_solution_strategy = (
#             routing_enums_pb2.FirstSolutionStrategy.PATH_MOST_CONSTRAINED_ARC
#         )
#     else:
#         search_parameters.first_solution_strategy = (
#             routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
#         )

#     search_parameters.local_search_metaheuristic = (
#         routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
#     )
#     search_parameters.time_limit.seconds = time_limit_seconds

#     # Solve
#     start_time = time.time()
#     solution   = routing.SolveWithParameters(search_parameters)
#     solve_time = time.time() - start_time

#     if solution:
#         total_distance    = 0
#         num_vehicles_used = 0
#         routes_data       = []

#         for vehicle_id in range(num_vehicles):
#             index           = routing.Start(vehicle_id)
#             route_distance  = 0
#             route_customers = []

#             while not routing.IsEnd(index):
#                 node = manager.IndexToNode(index)
#                 if node != 0:
#                     route_customers.append(node - 1)
#                 prev_index = index
#                 index = solution.Value(routing.NextVar(index))
#                 route_distance += routing.GetArcCostForVehicle(
#                     prev_index, index, vehicle_id
#                 )

#             if route_customers:
#                 num_vehicles_used += 1
#                 total_distance    += route_distance
#                 routes_data.append({
#                     'route_id':         num_vehicles_used,
#                     'customer_indices': route_customers,
#                     'cost':             route_distance / SCALE,
#                     'num_customers':    len(route_customers)
#                 })

#         return {
#             'cost':             total_distance / SCALE,
#             'time':             solve_time,
#             'num_vehicles':     num_vehicles_used,
#             'routes':           routes_data,
#             'feasible':         True,
#             'feasibility_rate': 1.0,
#         }
#     else:
#         # Fallback: retry with AUTOMATIC strategy if chosen strategy failed
#         print(f"  OR-Tools: primary strategy failed, retrying with AUTOMATIC...")
#         search_parameters.first_solution_strategy = (
#             routing_enums_pb2.FirstSolutionStrategy.AUTOMATIC
#         )
#         search_parameters.time_limit.seconds = time_limit_seconds

#         start_time = time.time()
#         solution   = routing.SolveWithParameters(search_parameters)
#         solve_time += time.time() - start_time

#         if solution:
#             total_distance    = 0
#             num_vehicles_used = 0
#             routes_data       = []

#             for vehicle_id in range(num_vehicles):
#                 index           = routing.Start(vehicle_id)
#                 route_distance  = 0
#                 route_customers = []

#                 while not routing.IsEnd(index):
#                     node = manager.IndexToNode(index)
#                     if node != 0:
#                         route_customers.append(node - 1)
#                     prev_index = index
#                     index = solution.Value(routing.NextVar(index))
#                     route_distance += routing.GetArcCostForVehicle(
#                         prev_index, index, vehicle_id
#                     )

#                 if route_customers:
#                     num_vehicles_used += 1
#                     total_distance    += route_distance
#                     routes_data.append({
#                         'route_id':         num_vehicles_used,
#                         'customer_indices': route_customers,
#                         'cost':             route_distance / SCALE,
#                         'num_customers':    len(route_customers)
#                     })

#             return {
#                 'cost':             total_distance / SCALE,
#                 'time':             solve_time,
#                 'num_vehicles':     num_vehicles_used,
#                 'routes':           routes_data,
#                 'feasible':         True,
#                 'feasibility_rate': 1.0,
#             }

#         # Both strategies failed — report infeasible
#         return {
#             'cost':             float('inf'),
#             'time':             solve_time,
#             'num_vehicles':     0,
#             'feasible':         False,
#             'feasibility_rate': 0.0,

#         }
    

"""
OR-Tools baseline solver for comparison
Runs in separate process to avoid memory conflicts
"""

import time
import math
from typing import Optional, Dict


def solve_with_ortools(instance_file: str, max_customers: Optional[int] = None,
                       time_limit_seconds: int = 90) -> Dict:
    """
    Solve VRPTW using OR-Tools.
    Automatically detects tight vs loose window instances and adjusts strategy.
    """
    try:
        from ortools.constraint_solver import routing_enums_pb2
        from ortools.constraint_solver import pywrapcp
        from core.solomon_loader import load_solomon_instance, load_solomon_subset
    except ImportError:
        raise ImportError("OR-Tools not installed. Install with: pip install ortools")

    # Load instance
    if max_customers:
        depot, customers, vehicle_capacity, fleet_size = load_solomon_subset(
            instance_file, max_customers
        )
    else:
        depot, customers, vehicle_capacity, fleet_size = load_solomon_instance(instance_file)

    num_customers = len(customers)
    # Always use num_customers as vehicle upper bound - fleet_size (25) is too
    # restrictive for OR-Tools search. It needs headroom to explore then minimises.
    num_vehicles  = num_customers

    # Detect instance type from filename for strategy selection
    import os
    fname = os.path.basename(instance_file).upper()
    # R1, C1, RC1 = tight windows; R2, C2, RC2 = loose windows
    is_tight = any(fname.startswith(p) for p in ['R1', 'C1', 'RC1'])

    SCALE = 100

    def _node(idx):
        return depot if idx == 0 else customers[idx - 1]

    def distance_callback(from_index, to_index):
        a = _node(manager.IndexToNode(from_index))
        b = _node(manager.IndexToNode(to_index))
        return int(math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2) * SCALE)

    def time_callback(from_index, to_index):
        """Unscaled — must match time window units."""
        a = _node(manager.IndexToNode(from_index))
        b = _node(manager.IndexToNode(to_index))
        return int(math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2))

    def demand_callback(from_index):
        node = manager.IndexToNode(from_index)
        return 0 if node == 0 else customers[node - 1].demand

    manager = pywrapcp.RoutingIndexManager(num_customers + 1, num_vehicles, 0)
    routing = pywrapcp.RoutingModel(manager)

    transit_idx = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_idx)

    time_idx = routing.RegisterTransitCallback(time_callback)
    routing.AddDimension(
        time_idx,
        100,    # waiting time slack — unscaled
        99999,  # max time per vehicle — unscaled
        False,
        "Time"
    )
    time_dim = routing.GetDimensionOrDie("Time")

    # Time window constraints — original units, no scaling
    for i, customer in enumerate(customers):
        idx = manager.NodeToIndex(i + 1)
        time_dim.CumulVar(idx).SetRange(
            int(customer.ready_time),
            int(customer.due_date)
        )

    # Capacity constraint
    demand_idx = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(
        demand_idx, 0, [vehicle_capacity] * num_vehicles, True, "Capacity"
    )

    # --- Strategy selection ---
    # Tight window instances (R1, C1, RC1) need a time-window-aware
    # first solution strategy to find any feasible solution at all.
    # Loose window instances work fine with PATH_CHEAPEST_ARC.
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()

    if is_tight:
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_MOST_CONSTRAINED_ARC
        )
    else:
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )

    search_parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    )
    search_parameters.time_limit.seconds = time_limit_seconds

    # Solve
    start_time = time.time()
    solution   = routing.SolveWithParameters(search_parameters)
    solve_time = time.time() - start_time

    if solution:
        total_distance    = 0
        num_vehicles_used = 0
        routes_data       = []

        for vehicle_id in range(num_vehicles):
            index           = routing.Start(vehicle_id)
            route_distance  = 0
            route_customers = []

            while not routing.IsEnd(index):
                node = manager.IndexToNode(index)
                if node != 0:
                    route_customers.append(node - 1)
                prev_index = index
                index = solution.Value(routing.NextVar(index))
                route_distance += routing.GetArcCostForVehicle(
                    prev_index, index, vehicle_id
                )

            if route_customers:
                num_vehicles_used += 1
                total_distance    += route_distance
                routes_data.append({
                    'route_id':         num_vehicles_used,
                    'customer_indices': route_customers,
                    'cost':             route_distance / SCALE,
                    'num_customers':    len(route_customers)
                })

        return {
            'cost':             total_distance / SCALE,
            'time':             solve_time,
            'num_vehicles':     num_vehicles_used,
            'routes':           routes_data,
            'feasible':         True,
            'feasibility_rate': 1.0,
        }
    else:
        # Fallback: retry with AUTOMATIC strategy if chosen strategy failed
        print(f"  OR-Tools: primary strategy failed, retrying with AUTOMATIC...")
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.AUTOMATIC
        )
        search_parameters.time_limit.seconds = time_limit_seconds

        start_time = time.time()
        solution   = routing.SolveWithParameters(search_parameters)
        solve_time += time.time() - start_time

        if solution:
            total_distance    = 0
            num_vehicles_used = 0
            routes_data       = []

            for vehicle_id in range(num_vehicles):
                index           = routing.Start(vehicle_id)
                route_distance  = 0
                route_customers = []

                while not routing.IsEnd(index):
                    node = manager.IndexToNode(index)
                    if node != 0:
                        route_customers.append(node - 1)
                    prev_index = index
                    index = solution.Value(routing.NextVar(index))
                    route_distance += routing.GetArcCostForVehicle(
                        prev_index, index, vehicle_id
                    )

                if route_customers:
                    num_vehicles_used += 1
                    total_distance    += route_distance
                    routes_data.append({
                        'route_id':         num_vehicles_used,
                        'customer_indices': route_customers,
                        'cost':             route_distance / SCALE,
                        'num_customers':    len(route_customers)
                    })

            return {
                'cost':             total_distance / SCALE,
                'time':             solve_time,
                'num_vehicles':     num_vehicles_used,
                'routes':           routes_data,
                'feasible':         True,
                'feasibility_rate': 1.0,
            }

        # Both strategies failed — report infeasible
        return {
            'cost':             float('inf'),
            'time':             solve_time,
            'num_vehicles':     0,
            'feasible':         False,
            'feasibility_rate': 0.0,
        }