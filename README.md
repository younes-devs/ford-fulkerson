# Algorithme de Ford-Fulkerson

Application de bureau en Python pour suivre le calcul d’un flot maximum dans un réseau de transport. Elle affiche le réseau initial, les chemins choisis par la recherche en profondeur (DFS), le graphe d’écart et une coupe minimale.

Projet d’optimisation mathématique, ENSA Oujda, Université Mohammed Premier. Filière Ingénierie Data Sciences et Cloud Computing (IDSCC), année universitaire 2026-2027.

![Résultat de l’exemple du cours](captures/06_resultat.png)

## Lancer l’application

Utiliser Python 3.8 ou une version plus récente avec Tkinter et un environnement graphique. Le programme utilise uniquement la bibliothèque standard. Aucune installation par `pip` n’est nécessaire.

Télécharger le ZIP du dépôt, le décompresser et ouvrir un terminal dans le dossier qui contient `main.py`. Pour récupérer le projet avec Git, utiliser les commandes suivantes.

```bash
git clone https://github.com/younes-devs/ford-fulkerson.git
cd ford-fulkerson
```

Sous Windows, avec le lanceur Python installé sur le poste de démonstration, exécuter

```powershell
py -3 main.py
```

Sous Linux ou macOS, exécuter

```bash
python3 main.py
```

Si la commande Python disponible est `python`, utiliser `python main.py`. On peut tester Tkinter séparément avec `py -3 -m tkinter` ou `python3 -m tkinter`. Une petite fenêtre doit s’ouvrir. Si le module manque, installer le composant Tcl/Tk de Python ou le paquet `python3-tk` sous Debian et Ubuntu.

## Refaire les deux itérations du cours

1. Cliquer sur **Charger un exemple**. Les cinq arcs indiquent un flot nul. Une étiquette se lit **flot / capacité**.
2. Cliquer sur **Étape suivante**. Le chemin s → b → a → t donne σ = min(2, 5, 2) = 2.
3. Afficher **Graphe résiduel**. Les étiquettes indiquent les marges positives. L’arc inverse a → b, en pointillés violets, permet de retirer jusqu’à deux unités sur b → a.
4. Revenir à **Réseau** et avancer. Le chemin s → a → b → t donne σ = min(1, 2, 1) = 1. Le débit sur b → a passe de 2 à 1. Le flot total passe de 2 à 3.
5. Avancer une dernière fois pour confirmer l’absence de chemin. La coupe {s} et {a, b, t} a une capacité de 3. Le flot est donc maximum.

**Exécuter entièrement** affiche directement le bilan et le journal des calculs. Le premier clic de calcul construit tout l’historique. Le mode pas à pas en révèle un état à la fois.

| Arc | Capacité | Flot après le premier envoi | Flot final |
|---|---:|---:|---:|
| s → a | 1 | 0 | 1 |
| s → b | 2 | 2 | 2 |
| b → a | 5 | 2 | 1 |
| a → t | 2 | 2 | 2 |
| b → t | 1 | 0 | 1 |

L’ordre des arcs dans le fichier JSON guide la DFS. En modifiant cet ordre, on peut obtenir d’autres chemins pour une même valeur maximale. Dans le cours, le chemin se ferme par l’arc fictif u₀ de t vers s pour former un circuit d’incrémentation. La variable `valeur` tient le rôle du flot sur cet arc.

## Construire un réseau

- Cliquer sur **Réinitialiser** pour effacer les données. Ajouter les sommets un par un avec des noms distincts de 1 à 5 caractères.
- Choisir le départ et l’arrivée, saisir une capacité entière positive ou nulle et cliquer sur **Ajouter un arc**. Deux arcs de sens opposés sont possibles. Les boucles et les doublons de même sens sont refusés.
- Sélectionner une source et une destination distinctes. Déplacer les sommets à la souris si des étiquettes se superposent.
- Lancer le calcul. Toute modification du réseau ou des bornes annule l’ancien historique.

Dans la vue du réseau, le vert signale le chemin utilisé, le violet une diminution et l’orange les arcs saturés. La couleur de l’opération en cours est prioritaire. Dans le graphe d’écart Gᵉ(φ), un arc direct a pour marge C(u⁺) = C(u) − φ(u), et un inverse C(u⁻) = φ(u).

L’outil convient surtout aux petits réseaux. Un grand nombre d’augmentations peut ralentir la fenêtre et accroître la mémoire nécessaire à l’historique.

## Fichiers

| Chemin | Contenu |
|---|---|
| [main.py](main.py) | Fenêtre Tkinter, saisie, dessin sur Canvas et journal |
| [algorithm.py](algorithm.py) | Contrôles, réseau résiduel, DFS, historique du flot et coupe minimale |
| [exemples/exemple_cours.json](exemples/exemple_cours.json) | Sommets, arcs ordonnés, capacités et bornes |
| [captures/](captures/) | Six captures de l’application en cours d’exécution |
| [Rapport Word](documents/Rapport_Ford_Fulkerson.docx) | Étude, calcul manuel, réalisation et tests |
| [Présentation PowerPoint](documents/Presentation_Ford_Fulkerson.pptx) | Douze diapositives et notes pour les quatre intervenants |

## Vérifications

Les essais comprennent le réseau du cours, un arc unique, des chemins séparés, une destination inaccessible, une inversion indispensable, une capacité nulle et deux arcs opposés. Les saisies négatives et non numériques ont été refusées. Les contrôles ont porté sur les capacités, les bilans des sommets et l’égalité entre le flot maximum et la capacité de la coupe.

Le chapitre 7 présente les résultats et la comparaison avec l’énumération exhaustive des coupes sur 1 000 petits graphes. Pour contrôler rapidement le moteur sans ouvrir la fenêtre, exécuter le code suivant dans Python depuis le dossier du projet.

```python
from algorithm import ford_fulkerson

C = {("s", "b"): 2, ("b", "a"): 5, ("a", "t"): 2, ("s", "a"): 1, ("b", "t"): 1}
etapes, S, coupe, capacite = ford_fulkerson(["s", "a", "b", "t"], C, "s", "t")
assert [e["valeur"] for e in etapes] == [0, 2, 3]
assert etapes[-1]["flot"][("b", "a")] == 1
assert S == {"s"} and capacite == 3
```

## Groupe et soutenance

- YOUNES MAHMOUD YASSINE
- [Nom de l'étudiant 2]
- [Nom de l'étudiant 3]
- [Nom de l'étudiant 4]

Encadré par [Nom du professeur].

Chaque intervenant présente trois diapositives. Les trois premiers axes portent sur les fondements, la méthode et l’exemple du cours. Younes Mahmoud Yassine présente le quatrième axe, consacré à la réalisation informatique et à la démonstration. Prévoir la fenêtre de l’application ouverte avant la diapositive 11.
