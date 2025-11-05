import re

def parse_vrplib_data(data):
    # Extraire la capacité
    capacity_match = re.search(r'CAPACITY\s*:\s*(\d+)', data)
    capacity = int(capacity_match.group(1)) if capacity_match else None

    # Extraire l'ID du dépôt
    depot_match = re.search(r'DEPOT_SECTION\s*\n\s*(\d+)\s*\n', data)
    depot_id = int(depot_match.group(1)) if depot_match else None

    # Extraire les coordonnées des nœuds
    coords_section = re.search(r'NODE_COORD_SECTION\s*(.*?)(?:\nDEMAND_SECTION|\nEOF)', data, re.DOTALL)
    coords_dict = {}
    if coords_section:
        coords_data = coords_section.group(1).strip().split('\n')
        for line in coords_data:
            parts = line.split()
            node_id = int(parts[0])
            x = int(parts[1])
            y = int(parts[2])
            coords_dict[node_id] = (x, y)

    # Extraire les demandes
    demand_section = re.search(r'DEMAND_SECTION\s*(.*?)(?:\nDEPOT_SECTION|\nEOF)', data, re.DOTALL)
    demand_dict = {}
    if demand_section:
        demand_data = demand_section.group(1).strip().split('\n')
        for line in demand_data:
            parts = line.split()
            node_id = int(parts[0])
            demand_value = int(parts[1])
            demand_dict[node_id] = demand_value

    # Obtenir les coordonnées du dépôt
    depot = coords_dict.get(depot_id)

    # Construire les tuples des nœuds et demandes en excluant le dépôt
    nodes = tuple(coords_dict[i] for i in sorted(coords_dict) if i != depot_id)
    demand = tuple(demand_dict[i] for i in sorted(demand_dict) if i != depot_id)

    return capacity, depot, nodes, demand

def get_cost_from_file(filename: str) -> int:
    with open(filename, 'r') as f:
        for line in f:
            if line.startswith("Cost"):
                # On récupère la partie après 'Cost' et on la convertit en entier
                f.close()
                return int(line.split()[1])
    raise ValueError("Aucune ligne 'Cost' trouvée dans le fichier.")
