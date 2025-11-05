import instanceParser as ip
import math as m
import random
import matplotlib.pyplot as plt

# --------------- Config ---------------
instances = ["A-n32-k5", "X-n101-k25"]
filename = instances[1]
random.seed(42)  # for reproducibility; remove or change if you want nondeterminism

# --------------- Load data ---------------
with open('instances/' + filename + '.vrp', 'r') as f:
    contenu = f.read()
capacity, depot, nodes, demand = ip.parse_vrplib_data(contenu)
try:
    cost = ip.get_cost_from_file('instances/' + filename + '.sol')
except Exception:
    cost = None

n = len(nodes)
indices = list(range(n))
population_size = 10
population = []
mutation_rate = 0.1

# --------------- Helpers ---------------
def euclidian_dist(p1, p2):
    return m.sqrt((p2[0] - p1[0])**2 + (p2[1] - p1[1])**2)

for _ in range(population_size):
    chromosome = indices[:]
    random.shuffle(chromosome)
    population.append(chromosome)

def split(chromosome):
    """Greedy split into capacity-feasible tours (list of lists of node indices)."""
    tours = []
    current_tour = []
    current_load = 0
    for i in chromosome:
        d = demand[i]
        if current_load + d > capacity:
            if current_tour:
                tours.append(current_tour)
            current_tour = [i]
            current_load = d
        else:
            current_tour.append(i)
            current_load += d
    if current_tour:
        tours.append(current_tour)
    return tours

def tour_distance(tour):
    """Distance of a single tour (indices) starting/ending at the depot."""
    last_p = depot
    dist = 0.0
    for idx in tour:
        current_p = nodes[idx]
        dist += euclidian_dist(last_p, current_p)
        last_p = current_p
    dist += euclidian_dist(last_p, depot)
    return dist

def fitness(chromosome):
    """Total distance over all tours (lower is better)."""
    total = 0.0
    for t in split(chromosome):
        total += tour_distance(t)
    return total

def selection(population):
    """Rank-based roulette selection.
    Returns a list of selected chromosomes (with replacement) of size population_size.
    """
    popwithfitness = [(chrom, fitness(chrom)) for chrom in population]
    ranked = sorted(popwithfitness, key=lambda x: x[1])
    ranks = list(range(len(ranked), 0, -1))  # best gets highest weight
    total = sum(ranks)
    probs = [r / total for r in ranks]
    selected = random.choices([ind for ind, fit in ranked], weights=probs, k=len(population))
    return selected

def mutation(chromosome):
    c = chromosome[:]
    if random.random() < 0.5:
        i, j = random.sample(range(len(c)), 2)
        c[i], c[j] = c[j], c[i]
    else:
        i, j = sorted(random.sample(range(len(c)), 2))
        c[i:j] = reversed(c[i:j])
    return c

def crossover(parent1, parent2):
    """Cycle Crossover (CX) for permutations."""
    size = len(parent1)
    child1 = [-1] * size
    child2 = [-1] * size
    # child1 cycles from parent1
    idx = 0
    while child1[idx] == -1:
        child1[idx] = parent1[idx]
        idx = parent1.index(parent2[idx])
    for i in range(size):
        if child1[i] == -1:
            child1[i] = parent2[i]
    # child2 cycles from parent2
    idx = 0
    while child2[idx] == -1:
        child2[idx] = parent2[idx]
        idx = parent2.index(parent1[idx])
    for i in range(size):
        if child2[i] == -1:
            child2[i] = parent1[i]
    return child1, child2

def newGeneration(population):
    selected = selection(population)
    next_generation = []
    for i in range(0, len(selected), 2):
        parent1 = selected[i]
        parent2 = selected[(i + 1) % len(selected)]
        child1, child2 = crossover(parent1, parent2)
        if random.random() < mutation_rate:
            child1 = mutation(child1)
        if random.random() < mutation_rate:
            child2 = mutation(child2)
        next_generation.extend([child1, child2])
    return next_generation[:len(population)]

# --------------- NEW: track best chromosome + decode final tours ---------------

def best_of(pop):
    """Return (best_fitness, best_chromosome) in the given population."""
    best_c = pop[0]
    best_f = fitness(best_c)
    for c in pop[1:]:
        f = fitness(c)
        if f < best_f:
            best_f, best_c = f, c
    return best_f, best_c

best_val, best_chrom = best_of(population)
best_history = []

for i in range(100000):
    # update global best from current population
    cur_best_val, cur_best_chrom = best_of(population)
    if cur_best_val < best_val:
        best_val, best_chrom = cur_best_val, cur_best_chrom
    best_history.append(best_val)
    # evolve
    population = newGeneration(population)

# Decode the final best solution
final_tours = split(best_chrom)

print("\n===== FINAL BEST SOLUTION =====")
print("Instance:", filename)
print(f"Best total distance: {best_val:.3f}")
if cost is not None and cost > 0:
    gap = (best_val - cost) / cost * 100.0
    print(f"Gap vs reference: {gap:.2f}%")

for k, tour in enumerate(final_tours, 1):
    load = sum(demand[i] for i in tour)
    dist = tour_distance(tour)
    # Pretty path string: depot -> i -> j -> ... -> depot
    path_str = "depot -> " + " -> ".join(map(str, tour)) + " -> depot"
    print(f"Tour {k:02d} | load={load}/{capacity} | length={dist:.3f} | {path_str}")

# --- Plot ---
# plt.figure(figsize=(10, 6))
# plt.plot(best_history, label="Best-so-far", color="green")
# plt.title("Évolution du coût des solutions au fil des générations")
# plt.xlabel("Génération")
# plt.ylabel("Valeur de la fonction de coût")
# plt.legend()
# plt.grid(True)
# plt.tight_layout()
# plt.show()
