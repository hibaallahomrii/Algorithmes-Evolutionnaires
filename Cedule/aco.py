import random
import numpy as np

# Données du problème
capacites = [30, 20, 25, 40, 15, 10, 20]   # puissance de chaque centrale (MW)
demandes = [85, 90, 70, 75]                # demande de chaque intervalle (MW)

# choix[u] : périodes de maintenance autorisées pour la centrale u
choix = [
    ["1100", "0110", "0011"],
    ["1100", "0110", "0011"],
    ["1000", "0100", "0010", "0001"],
    ["1000", "0100", "0010", "0001"],
    ["1000", "0100", "0010", "0001"],
    ["1000", "0100", "0010", "0001"],
    ["1000", "0100", "0010", "0001"]
]

# Paramètres de l'algorithme ACO
nb_fourmis = 20
nb_iterations = 100
taux_evaporation = 0.5
depot_pheromones = 10.0
alpha = 1.0
beta = 2.0

# pheromones[u][k] : désirabilité de choisir la période k pour la centrale u
pheromones = [np.ones(len(periodes)) for periodes in choix]

def calculer_reserves(solut):
    # Réserve (intervalle) = capacité totale - puissance en maintenance - demande
    reserves = []
    for t in range(len(demandes)):
        perdue = sum(capacites[u] for u in range(len(solut)) if solut[u][t] == "1")
        reserves.append(sum(capacites) - perdue - demandes[t])
    return reserves

def performance(solut):
    # Plus petite réserve de l'année (0 si la cédule est invalide)
    return max(min(calculer_reserves(solut)), 0)

def construire_cedule():
    # La fourmi place les centrales une par une, dans un ordre aléatoire
    solut = [None] * len(choix)
    reserves = [sum(capacites) - demande for demande in demandes]
    for u in random.sample(range(len(choix)), len(choix)):
        attrait = []
        for k, periode in enumerate(choix[u]):
            # Information heuristique : réserve qui resterait pendant la maintenance de la centrale u
            # (au moins 1, pour que l'attrait reste positif)
            reste = min(reserves[t] - capacites[u] for t in range(len(demandes)) if periode[t] == "1")
            attrait.append((pheromones[u][k] ** alpha) * (max(reste, 1) ** beta))
        solut[u] = random.choices(choix[u], weights=attrait)[0]
        for t in range(len(demandes)):
            if solut[u][t] == "1":
                reserves[t] -= capacites[u]
    return solut

def mettre_a_jour_pheromones(cedules):
    for u in range(len(choix)):
        pheromones[u] *= taux_evaporation
    for solut in cedules:
        # Plus la réserve est grande, plus la fourmi dépose de phéromones (rien si la cédule est invalide)
        depot = depot_pheromones * performance(solut) / sum(capacites)
        for u in range(len(choix)):
            pheromones[u][choix[u].index(solut[u])] += depot

def colonie_de_fourmis():
    meilleure_cedule, meilleure_performance = None, -1
    for _ in range(nb_iterations):
        cedules = [construire_cedule() for _ in range(nb_fourmis)]
        mettre_a_jour_pheromones(cedules)
        solut = max(cedules, key=performance)
        if performance(solut) > meilleure_performance:
            meilleure_cedule, meilleure_performance = solut, performance(solut)
    return meilleure_cedule

# Fixer le hasard pour obtenir des résultats reproductibles
random.seed(42)
cedule_finale = colonie_de_fourmis()

# Afficher les résultats
print("Meilleure solution trouvée :", cedule_finale)
print("Reserves par intervalle :", calculer_reserves(cedule_finale))
print("Performance (plus petite reserve) :", performance(cedule_finale))
