"""Interface de bureau pour étudier un flot, étape par étape."""
import json
import math
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox, scrolledtext

from algorithm import ford_fulkerson, reseau_residuel, verifier

MARINE, BLEU, VERT = "#102D49", "#155EB3", "#007567"
GRIS, ROUGE, VIOLET = "#536980", "#BD431D", "#8042B7"
FOND, BLANC = "#EDF2F7", "#FFFFFF"
X, C = [], {}
historique = []
indice = 0
positions = {}


def erreur(texte):
    messagebox.showwarning("Saisie à vérifier", texte)


def actualiser(event=None):
    """Toute modification du réseau invalide les anciens calculs."""
    global historique, indice
    historique, indice = [], 0
    for liste in listes:
        liste["values"] = X
    afficher()


def ajouter_sommet():
    nom = entree.get().strip()
    if not nom or nom in X or len(nom) > 5:
        return erreur("Choisissez un nom unique de 1 à 5 caractères.")
    X.append(nom)
    entree.delete(0, tk.END)
    positions.clear()
    if len(X) == 1:
        source.set(nom)
        depart.set(nom)
    else:
        destination.set(nom)
        arrivee.set(nom)
    actualiser()


def ajouter_arc():
    u = (depart.get(), arrivee.get())
    if u in C:
        return erreur("Cet arc existe déjà.")
    try:
        capacite = int(saisie.get())
        verifier(X, {u: capacite}, *u)
    except ValueError:
        return erreur("Sélectionnez deux sommets distincts et une capacité entière ≥ 0.")
    C[u] = capacite
    saisie.delete(0, tk.END)
    actualiser()


def charger():
    fichier = Path(__file__).with_name("exemples") / "exemple_cours.json"
    try:
        donnees = json.loads(fichier.read_text(encoding="utf-8-sig"))
        sommets = donnees["sommets"]
        arcs = {(x, y): c for x, y, c in donnees["arcs"]}
        s, t = donnees["source"], donnees["destination"]
        verifier(sommets, arcs, s, t)
        if len(arcs) != len(donnees["arcs"]):
            raise ValueError("Arc en double.")
    except (ValueError, KeyError, OSError, TypeError, AttributeError) as exc:
        return erreur(f"Impossible de charger l’exemple.\n{exc}")
    reinitialiser()
    X.extend(sommets)
    C.update(arcs)
    source.set(s)
    destination.set(t)
    actualiser()


def reinitialiser():
    X.clear()
    C.clear()
    positions.clear()
    for choix in (source, destination, depart, arrivee):
        choix.set("")
    for champ in (entree, saisie):
        champ.delete(0, tk.END)
    residuel.set(False)
    actualiser()


def avancer(tout=False):
    global historique, indice, S, coupe, capacite_coupe
    if not historique:
        try:
            historique, S, coupe, capacite_coupe = ford_fulkerson(
                X, C, source.get(), destination.get())
        except ValueError as exc:
            return erreur(str(exc))
    # Après la dernière augmentation, un clic confirme l'absence de chemin.
    indice = len(historique) if tout else min(indice + 1, len(historique))
    afficher()


def afficher():
    fin = bool(historique) and indice == len(historique)
    numero = indice - 1 if fin else indice
    valeur = historique[numero]["valeur"] if historique else 0
    tour.set(str(numero))
    courant.set(str(valeur))
    maximum.set(str(valeur) if fin else "—")
    suivant.config(state="disabled" if fin else "normal")
    journal.config(state="normal")
    journal.delete("1.0", tk.END)

    def ligne(texte, style="texte"):
        journal.insert(tk.END, texte + "\n", style)

    if fin:
        ligne(f"Flot maximum = {valeur}", "titre")
        ligne("Aucun chemin résiduel.")
        gauche = ", ".join(x for x in X if x in S)
        droite = ", ".join(x for x in X if x not in S)
        ligne(f"Coupe minimale\n{{{gauche}}}  |  {{{droite}}}", "titre")
        somme = " + ".join(str(C[u]) for u in coupe) or "0"
        ligne(f"Capacité = {somme} = {capacite_coupe}\n")
    if not numero and not fin:
        ligne("Flot initial nul", "titre")
        ligne("Ajoutez des sommets et des arcs ou chargez l’exemple du cours.\n"
              if not X else f"{len(X)} sommet(s) et {len(C)} arc(s).\n")
        ligne("Étape suivante lance une recherche en profondeur depuis la source.")
    for i in range(numero, 0, -1):
        etape = historique[i]
        chemin = etape["chemin"]
        sigma = etape["sigma"]
        ligne(f"Itération {i}", "titre")
        ligne(" → ".join([source.get()] + [arc[1] for arc in chemin]), "chemin")
        restes = ", ".join(str(arc[2]) for arc in chemin)
        ligne(f"σ = min({restes}) = {sigma}")
        for x, y, reste, u, signe in chemin:
            avant = historique[i-1]["flot"][u]
            apres = etape["flot"][u]
            action = "+" if signe == 1 else "−"
            if signe == -1:
                ligne(f"{x} → {y} est inverse", "inverse")
            ligne(f"φ({u[0]} → {u[1]}) = {avant} {action} {sigma} = {apres}")
        ligne(f"Valeur du flot = {etape['valeur']}\n", "chemin")
    journal.config(state="disabled")
    journal.yview_moveto(0)
    dessiner()


def placer(w, h):
    """Les coordonnées relatives permettent de redimensionner la fenêtre."""
    if not positions:
        autres = [x for x in X if x not in (source.get(), destination.get())]
        for i, x in enumerate(autres):
            if len(autres) <= 3:
                positions[x] = (0.5, (i + 0.5) / len(autres))
            else:
                angle = 2 * math.pi * (i + 0.5) / len(autres)
                positions[x] = (0.5 + 0.30 * math.cos(angle), 0.5 + 0.41 * math.sin(angle))
        positions[source.get()] = (0.10, 0.5)
        positions[destination.get()] = (0.90, 0.5)
    return {x: (w * positions[x][0], h * positions[x][1]) for x in X}


def deplacer(event):
    w, h = canevas.winfo_width(), canevas.winfo_height()
    if selection:
        positions[selection] = (max(30, min(w-30, event.x)) / w,
                                max(30, min(h-30, event.y)) / h)
        dessiner()


def choisir(event):
    global selection
    selection = None
    for x, (a, b) in placer(canevas.winfo_width(), canevas.winfo_height()).items():
        if math.hypot(event.x-a, event.y-b) <= 24:
            selection = x


def dessiner(event=None):
    canevas.delete("all")
    w, h = canevas.winfo_width(), canevas.winfo_height()
    if not X:
        canevas.create_text(w/2, h/2, text="Construisez votre réseau\nou chargez l’exemple du cours.",
                            justify="center", fill=GRIS, font=("Segoe UI", 14))
        return
    points = placer(w, h)
    etape = historique[min(indice, len(historique)-1)] if historique else None
    flot = etape["flot"] if etape else {u: 0 for u in C}
    chemin = {}
    if etape and indice < len(historique):
        chemin = {u: signe for x, y, r, u, signe in etape["chemin"]}
    arcs = []
    if residuel.get():
        for x, voisins in reseau_residuel(X, C, flot).items():
            for y, reste, u, signe in voisins:
                arcs.append((x, y, str(reste), VIOLET if signe < 0 else GRIS, signe < 0))
    else:
        for u in C:
            couleur = ROUGE if flot[u] == C[u] else GRIS
            if u in chemin:
                couleur = VERT if chemin[u] == 1 else VIOLET
            arcs.append((*u, f"{flot[u]} / {C[u]}", couleur, False))

    etiquettes = []
    for i, (x, y, texte, couleur, inverse) in enumerate(arcs):
        a, b = points[x]
        c, d = points[y]
        longueur = max(1, math.hypot(c-a, d-b))
        dx, dy = (c-a)/longueur, (d-b)/longueur
        # Décaler les flèches qui relient la même paire de sommets.
        meme = [j for j, arc in enumerate(arcs) if arc[:2] == (x, y)]
        retour = any(arc[:2] == (y, x) for arc in arcs)
        ecart = (27 if retour else 0) + 45 * meme.index(i)
        mx, my = (a+c)/2 - dy*ecart, (b+d)/2 + dx*ecart
        canevas.create_line(a+24*dx, b+24*dy, 2*mx-(a+c)/2, 2*my-(b+d)/2,
                            c-24*dx, d-24*dy, smooth=True, arrow="last",
                            arrowshape=(12, 14, 6), fill=couleur, dash=(6, 3) if inverse else (),
                            width=4 if couleur in (VERT, VIOLET) else 2)
        etiquettes.append((mx, my, texte, couleur))
    for a, b, texte, couleur in etiquettes:
        label = canevas.create_text(a, b, text=texte, fill=couleur, font=("Segoe UI", 12, "bold"))
        fond = canevas.create_rectangle(canevas.bbox(label), fill=BLANC, outline=BLANC)
        canevas.tag_lower(fond, label)
    for x, (a, b) in points.items():
        borne = x in (source.get(), destination.get())
        canevas.create_oval(a-23, b-23, a+23, b+23, fill=MARINE if borne else "#E2EFFF",
                            outline=MARINE, width=2)
        canevas.create_text(a, b, text=x, font=("Segoe UI", 13 if len(x)<4 else 9, "bold"),
                            fill=BLANC if borne else MARINE)


def bouton(parent, texte, fonction, couleur=BLEU):
    return tk.Button(parent, text=texte, command=fonction, bg=couleur, fg=BLANC,
                     activebackground=MARINE, activeforeground=BLANC, relief="flat",
                     cursor="hand2", font=("Segoe UI", 10, "bold"), pady=5)


def titre(parent, texte):
    tk.Label(parent, text=texte, bg=BLANC, fg=MARINE,
             font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(8, 5))


def choix(parent, variable, nom):
    tk.Label(parent, text=nom, bg=BLANC, fg=GRIS).pack(anchor="w")
    liste = ttk.Combobox(parent, textvariable=variable, state="readonly", width=20)
    liste.pack(fill="x", pady=(1, 4))
    listes.append(liste)
    return liste


fenetre = tk.Tk()
fenetre.title("Algorithme de Ford-Fulkerson")
fenetre.geometry("1160x620")
fenetre.minsize(990, 590)
fenetre.config(bg=FOND)
fenetre.option_add("*Font", ("Segoe UI", 10))
source, destination, depart, arrivee = [tk.StringVar() for i in range(4)]
tour, courant, maximum = [tk.StringVar() for i in range(3)]
residuel = tk.BooleanVar()
listes = []
selection = None
bandeau = tk.Frame(fenetre, bg=MARINE, padx=18, pady=10)
bandeau.pack(fill="x")
tk.Label(bandeau, text="Algorithme de Ford-Fulkerson", bg=MARINE, fg=BLANC,
         font=("Segoe UI", 18, "bold")).pack(side="left")
for nom, variable in [("Flot maximum", maximum), ("Flot actuel", courant), ("Itération", tour)]:
    tk.Label(bandeau, textvariable=variable, bg=MARINE, fg="#91EADB",
             font=("Segoe UI", 16, "bold")).pack(side="right", padx=(6, 14))
    tk.Label(bandeau, text=nom, bg=MARINE, fg=BLANC).pack(side="right")

bas = tk.Frame(fenetre, bg=FOND)
bas.pack(side="bottom", fill="x", padx=14, pady=(0, 12))
bouton(bas, "  Réinitialiser  ", reinitialiser, GRIS).pack(side="left")
bouton(bas, "  Charger un exemple  ", charger).pack(side="left", padx=10)
bouton(bas, "  Exécuter entièrement  ", lambda: avancer(True), MARINE).pack(side="right")
suivant = bouton(bas, "  Étape suivante  ", avancer, VERT)
suivant.pack(side="right", padx=10)

gauche = tk.Frame(fenetre, bg=BLANC, padx=14)
gauche.pack(side="left", fill="y", padx=14, pady=12)
titre(gauche, "Sommets")
entree = ttk.Entry(gauche, width=22)
entree.pack(fill="x", pady=(0, 5))
bouton(gauche, "Ajouter un sommet", ajouter_sommet).pack(fill="x")
titre(gauche, "Arcs")
choix(gauche, depart, "Départ")
choix(gauche, arrivee, "Arrivée")
tk.Label(gauche, text="Capacité C(u)", bg=BLANC, fg=GRIS).pack(anchor="w")
saisie = ttk.Entry(gauche)
saisie.pack(fill="x", pady=(1, 6))
bouton(gauche, "Ajouter un arc", ajouter_arc).pack(fill="x")
titre(gauche, "Bornes du réseau")
choix(gauche, source, "Source").bind("<<ComboboxSelected>>", actualiser)
choix(gauche, destination, "Destination").bind("<<ComboboxSelected>>", actualiser)

droite = tk.Frame(fenetre, bg=BLANC, padx=12)
droite.pack(side="right", fill="y", padx=14, pady=12)
titre(droite, "Détail des calculs")
journal = scrolledtext.ScrolledText(droite, width=30, wrap="word", relief="flat",
                                    fg=MARINE, spacing3=4, font=("Segoe UI", 11))
journal.pack(fill="both", expand=True, pady=(0, 10))
journal.tag_config("titre", font=("Segoe UI", 13, "bold"), foreground=BLEU)
journal.tag_config("chemin", foreground=VERT, font=("Segoe UI", 11, "bold"))
journal.tag_config("inverse", foreground=VIOLET)

centre = tk.Frame(fenetre, bg=BLANC, padx=10, pady=10)
centre.pack(fill="both", expand=True, pady=12)
onglets = tk.Frame(centre, bg=BLANC)
onglets.pack()
for nom, mode in [("Réseau   φ / C", False), ("Graphe résiduel   Gᵉ(φ)", True)]:
    tk.Radiobutton(onglets, text=nom, variable=residuel, value=mode, command=dessiner,
                   bg=BLANC, fg=MARINE, selectcolor="#CBE8FF", indicatoron=False,
                   relief="flat", padx=14, pady=6).pack(side="left")
legende = tk.Frame(centre, bg=BLANC)
legende.pack(side="bottom")
for nom, couleur in [("Ordinaire", GRIS), ("Chemin", VERT), ("Saturé", ROUGE), ("Inverse", VIOLET)]:
    tk.Label(legende, text="━ " + nom, bg=BLANC, fg=couleur).pack(side="left", padx=5)
canevas = tk.Canvas(centre, bg=BLANC, highlightthickness=0)
canevas.pack(fill="both", expand=True)
canevas.bind("<Configure>", dessiner)
canevas.bind("<Button-1>", choisir)
canevas.bind("<B1-Motion>", deplacer)
actualiser()
if __name__ == "__main__":
    fenetre.mainloop()
