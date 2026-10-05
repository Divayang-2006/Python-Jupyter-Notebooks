import math
import random



cities = {
    "Jaipur": (26.9124, 75.7873),
    "Udaipur": (24.5854, 73.7125),
    "Jodhpur": (26.2389, 73.0243),
    "Jaisalmer": (26.9157, 70.9083),
    "Bikaner": (28.0229, 73.3119),
    "Ajmer": (26.4499, 74.6399),
    "Pushkar": (26.4897, 74.5511),
    "Mount Abu": (24.5926, 72.7156),
    "Chittorgarh": (24.8887, 74.6269),
    "Kota": (25.2138, 75.8648),
    "Bundi": (25.4305, 75.6499),
    "Alwar": (27.5530, 76.6346),
    "Bharatpur": (27.2152, 77.5030),
    "Sawai Madhopur": (26.0173, 76.3441),
    "Ranthambore": (26.0173, 76.5026),
    "Neemrana": (27.9919, 76.3829),
    "Mandawa": (28.0559, 75.1483),
    "Shekhawati": (28.1300, 75.1500),
    "Dausa": (26.8932, 76.3375),
    "Osian": (26.7200, 72.9700),
    "Barmer": (25.7521, 71.3967)
}



def haversine(coord1, coord2):
    """
    Calculate approximate distance between two
    latitude/longitude points in kilometers.
    """

    lat1, lon1 = coord1
    lat2, lon2 = coord2

    R = 6371  # Radius of Earth in km

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (math.sin(dlat / 2) ** 2 +
         math.cos(lat1) *
         math.cos(lat2) *
         math.sin(dlon / 2) ** 2)

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c



city_names = list(cities.keys())
n = len(city_names)

distance = [[0] * n for _ in range(n)]

for i in range(n):
    for j in range(n):
        distance[i][j] = haversine(
            cities[city_names[i]],
            cities[city_names[j]]
        )



def tour_cost(tour):
    cost = 0

    for i in range(n - 1):
        cost += distance[tour[i]][tour[i + 1]]

    # Return to starting city
    cost += distance[tour[-1]][tour[0]]

    return cost




def get_neighbor(tour):
    """
    Swap two cities to create a nearby solution.
    """

    new_tour = tour.copy()

    i, j = random.sample(range(n), 2)

    new_tour[i], new_tour[j] = new_tour[j], new_tour[i]

    return new_tour 




def simulated_annealing(
    initial_temperature=10000,
    cooling_rate=0.995,
    min_temperature=1,
    iterations_per_temperature=100
):

    # Initial random solution
    current_tour = list(range(n))
    random.shuffle(current_tour)

    current_cost = tour_cost(current_tour)

    # Best solution found so far
    best_tour = current_tour.copy()
    best_cost = current_cost

    temperature = initial_temperature

    while temperature > min_temperature:

        for _ in range(iterations_per_temperature):

           # Generate neighboring solution
            new_tour = get_neighbor(current_tour)

            new_cost = tour_cost(new_tour)

            # Difference in cost
            delta = new_cost - current_cost

            # Always accept better solution
            if delta < 0:

                current_tour = new_tour
                current_cost = new_cost

            else:
                # Sometimes accept worse solution
                probability = math.exp(-delta / temperature)

                if random.random() < probability:
                    current_tour = new_tour
                    current_cost = new_cost

            # Update best solution
            if current_cost < best_cost:

                best_tour = current_tour.copy()
                best_cost = current_cost

        # Cool down
        temperature *= cooling_rate

    return best_tour, best_cost




best_tour, best_cost = simulated_annealing()




print("\nOptimal/Best Tour Found:")
print("-" * 50)

for i in best_tour:
    print(city_names[i], "->", end=" ")

print(city_names[best_tour[0]])

print("-" * 50)
print(f"Total approximate distance: {best_cost:.2f} km")