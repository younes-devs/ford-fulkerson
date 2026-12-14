"""Ford-Fulkerson sur G = (X, U). Un arc u est un couple (départ, arrivée)."""


def reseau_residuel(X, C, flot):
    """Dans Gᵉ(φ), garder l'arc d'origine et le signe de chaque modification."""
    voisins = {x: [] for x in X}
    for u in C:
        x, y = u
        if C[u] > flot[u]:  # u⁺ : place disponible
            voisins[x].append((y, C[u] - flot[u], u, 1))
        if flot[u] > 0:  # u⁻ : quantité qu'on peut retirer
            voisins[y].append((x, flot[u], u, -1))
    return voisins


def chercher_chemin(voisins, s, t):
    """DFS. En cas d'échec, les sommets visités donnent le côté source de la coupe."""
    visites = {s}
    pile = [(s, iter(voisins[s]))]
    chemin = []
    while pile:
        x, arcs = pile[-1]
        if x == t:
            return chemin, visites
        # Chaque retour en arrière reprend au voisin suivant de x.
        arc = next(arcs, None)
        if arc is None:
            pile.pop()
            if chemin:
                chemin.pop()
        else:
            y, reste, u, signe = arc
            if y not in visites:
                visites.add(y)
                chemin.append((x, y, reste, u, signe))
                pile.append((y, iter(voisins[y])))
    return [], visites


def verifier(X, C, s, t):
    if len(set(X)) != len(X) or any(not x.strip() for x in X):
        raise ValueError("Les noms des sommets doivent être distincts et non vides.")
    if s not in X or t not in X or s == t:
        raise ValueError("Sélectionnez deux sommets distincts.")
    for (x, y), capacite in C.items():
        if x not in X or y not in X or x == y:
            raise ValueError("Un arc doit relier deux sommets distincts du réseau.")
        if type(capacite) is not int or capacite < 0:
            raise ValueError("La capacité doit être un entier positif ou nul.")


def ford_fulkerson(X, C, s, t):
    """C associe à chaque arc de U sa capacité. L'ordre de C guide la DFS."""
    verifier(X, C, s, t)
    flot = {u: 0 for u in C}
    valeur = 0
    historique = [{"flot": flot.copy(), "valeur": 0, "chemin": [], "sigma": 0}]
    while True:
        voisins = reseau_residuel(X, C, flot)
        chemin, S = chercher_chemin(voisins, s, t)
        if not chemin:
            break
        # Le chemin, fermé par u₀ = (t, s), forme le circuit du cours.
        sigma = min(arc[2] for arc in chemin)
        for x, y, reste, u, signe in chemin:
            flot[u] += signe * sigma
        valeur += sigma
        historique.append({"flot": flot.copy(), "valeur": valeur,
                           "chemin": chemin, "sigma": sigma})

    coupe = [(x, y) for x, y in C if x in S and y not in S]
    capacite = sum(C[u] for u in coupe)
    return historique, S, coupe, capacite
