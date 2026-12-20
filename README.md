# M2RO — Challenge EURO/ROADEF 2026 (Orange : *Keep the Flow!*)

Dépôt du projet M2RO portant sur le challenge **EURO/ROADEF 2026 — Adaptive Segment Routing**.

Ce guide explique pas à pas comment configurer l'environnement (avec **Docker** sous Windows/macOS ou en **natif sous Linux**), lancer les scripts Python et valider les solutions avec le `checker` officiel d'Orange.

---

## 1. Structure du dépôt

```text
M2RO_ROADEF_ORANGE/
├── PROJET/                  # Fichiers officiels du challenge (ne pas modifier)
│   ├── checker/             # Code source C++20 du checker officiel
│   ├── doc/                 # Sujet, règlement et slides du challenge
│   ├── instances/           # Jeux d'instances (setA, setB, setC, setX)
│   └── templates/           # Templates Dockerfile / run.sh officiels
├── REPPORT/                 # Rapport du projet
├── src/                     # Code source Python
│   └── main.py              # Point d'entrée principal
├── outputs/                 # Solutions générées (ignoré par Git)
├── Dockerfile               # Image Docker partagée (Python + checker compilé)
├── docker-compose.yml       # Configuration pour lancer le conteneur facilement
├── requirements.txt         # Bibliothèques Python du projet
└── .gitignore
```

---

## 2. Mise en place avec Docker (recommandé sous Windows)

L'environnement Docker embarque **Ubuntu 24.04**, **Python 3.12**, toutes les librairies de `requirements.txt` et le **`checker` officiel d'Orange déjà compilé**. Aucune installation de compilateur C++ ni de Python local n'est nécessaire.

### Étape 1 — Installer les prérequis (une seule fois)
1. Installer **Git** et **Docker Desktop** :
   - Windows : installer [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop/) (activer le backend **WSL 2** lors de l'installation si demandé).
   - Linux : installer **Docker Engine** + le plugin `docker compose`.
2. Lancer **Docker Desktop** et attendre que le statut soit au vert (*Engine running*).

### Étape 2 — Cloner le projet et se placer dans le dossier
Ouvrir un terminal (**PowerShell** sous Windows, ou terminal intégré de VS Code) et exécuter :

```powershell
git clone https://github.com/mathsfrcn/M2RO_ROADEF_ORANGE.git
cd M2RO_ROADEF_ORANGE
```

> **Important :** toutes les commandes `docker compose` ci-dessous doivent impérativement être lancées **depuis la racine du projet**.

### Étape 3 — Construire l'image Docker
À lancer la première fois (puis uniquement quand `requirements.txt` ou `Dockerfile` change) :

```powershell
docker compose build
```

Cette étape prend 1 à 2 minutes la première fois : elle télécharge Ubuntu 24.04, installe les packages Python et compile le `checker` d'Orange.

---

## 3. Lancer et tester les scripts Python étape par étape

Le dossier local du projet est **monté en direct** dans le conteneur (`/workspace`).  
**Conséquence :** chaque fois que tu modifies `src/main.py` (ou un autre fichier `.py`) sur ton PC, le changement est immédiatement pris en compte dans Docker — **pas besoin de relancer `docker compose build`**.

### Méthode 1 — Commandes directes depuis PowerShell (Windows)

1. **Générer une solution** sur la première instance (`setA-01`) :
   ```powershell
   docker compose run --rm dev python src/main.py `
     --net PROJET/instances/setA/setA-01-net.json `
     --tm PROJET/instances/setA/setA-01-tm.json `
     --scenario PROJET/instances/setA/setA-01-scenario.json `
     --output outputs/setA-01-srpaths.json
   ```

2. **Valider la solution avec le checker officiel** :
   ```powershell
   docker compose run --rm dev checker `
     --net PROJET/instances/setA/setA-01-net.json `
     --tm PROJET/instances/setA/setA-01-tm.json `
     --scenario PROJET/instances/setA/setA-01-scenario.json `
     --srpaths outputs/setA-01-srpaths.json `
     --max-decimal-places 6
   ```

*(Sous Linux/macOS ou Git Bash, remplacer les backticks `` ` `` de fin de ligne par des antislashs `\`.)*

### Méthode 2 — Terminal interactif dans le conteneur (le plus pratique au quotidien)

Pour éviter de retaper `docker compose run --rm dev` avant chaque commande, ouvre un shell Linux dans le conteneur :

```powershell
docker compose run --rm dev bash
```

Tu es alors directement dans `/workspace` (ton projet) et tu peux enchaîner les commandes normalement :

```bash
# Lancer le solveur
python src/main.py \
  --net PROJET/instances/setA/setA-01-net.json \
  --tm PROJET/instances/setA/setA-01-tm.json \
  --scenario PROJET/instances/setA/setA-01-scenario.json \
  --output outputs/setA-01-srpaths.json

# Vérifier avec le checker
checker \
  --net PROJET/instances/setA/setA-01-net.json \
  --tm PROJET/instances/setA/setA-01-tm.json \
  --scenario PROJET/instances/setA/setA-01-scenario.json \
  --srpaths outputs/setA-01-srpaths.json \
  --max-decimal-places 6

# En cas de solution invalide, ajouter --verbose pour voir le détail des erreurs :
checker \
  --net PROJET/instances/setA/setA-01-net.json \
  --tm PROJET/instances/setA/setA-01-tm.json \
  --scenario PROJET/instances/setA/setA-01-scenario.json \
  --srpaths outputs/setA-01-srpaths.json \
  --verbose
```

Tape `exit` pour quitter le conteneur.

### Lire la sortie du checker
Quand la solution est valide, le checker renvoie un JSON sur la sortie standard :
- `"valid": true` : toutes les contraintes (format JSON, `max_segments`, budget de changements, interventions) sont respectées.
- `"total_cost"` : nombre total de changements de routage effectués sur tous les pas de temps.
- `"objectives"` : pour chaque pas de temps `t`, la charge maximale d'arc (`mlu`), `inv_load_cost` et `jain_index`.
- `"saturations"` : le vecteur des saturations de tous les arcs à tous les pas de temps, trié par ordre décroissant (c'est ce vecteur qui sert à la comparaison lexicographique officielle avec `--max-decimal-places 6`).

---

## 4. Ajouter une nouvelle bibliothèque Python

Si tu as besoin d'un nouveau package (ex. `scipy`) :
1. Ajoute son nom dans `requirements.txt`.
2. Reconstruis l'image Docker :
   ```powershell
   docker compose build
   ```
3. Pense à commiter `requirements.txt` pour que tes coéquipiers récupèrent la même dépendance (ils devront eux aussi faire un `docker compose build` après `git pull`).

---

## 5. Exécution native sous Linux (avec CPLEX industriel)

Si tu travailles sur une machine Linux qui dispose déjà de la **version industrielle / académique complète de CPLEX**, tu peux exécuter le code directement en natif sans passer par Docker :

1. **Créer un environnement virtuel Python :**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```
2. **Utiliser ton CPLEX industriel plutôt que la Community Edition de PyPI :**
   Le package `cplex` installé depuis PyPI est la *Community Edition* (limitée à 1 000 variables et 1 000 contraintes). Sur une machine disposant du vrai CPLEX :
   ```bash
   pip uninstall -y cplex
   # Puis installer l'API Python fournie dans le dossier d'installation CPLEX, ex. :
   # python /opt/ibm/ILOG/CPLEX_Studio2212/python/setup.py install
   # ou pointer PYTHONPATH vers le dossier python de CPLEX.
   ```
3. **Utiliser le checker en natif sous Linux :**
   - Soit télécharger le binaire précompilé Linux depuis les releases GitLab d'Orange (`chmod +x checker-v...`),
   - Soit le compiler depuis `PROJET/checker/src/` en suivant `PROJET/checker/README.md`.
4. **Lancer le code :**
   ```bash
   python src/main.py \
     --net PROJET/instances/setA/setA-01-net.json \
     --tm PROJET/instances/setA/setA-01-tm.json \
     --scenario PROJET/instances/setA/setA-01-scenario.json \
     --output outputs/setA-01-srpaths.json
   ```

---

## 6. Note sur les solveurs disponibles

| Solveur | Où il tourne | Limite de taille | Usage conseillé |
| :--- | :--- | :--- | :--- |
| **HiGHS** (`highspy`, via `PuLP` / `Pyomo`) | Dans Docker (Windows/Linux) et en natif | Aucune (open-source) | Développement et tests pour toute l'équipe |
| **CPLEX (PyPI)** (`docplex` + `cplex`) | Dans Docker | **1 000 variables / 1 000 contraintes** (Community Edition) | Tests syntaxiques / très petites instances |
| **CPLEX Industriel / Académique** | Machine Linux locale (ou licence étudiante IBM) | Aucune | Résolution sur `setA`, `setB`, `setC`, `setX` |

---

## 7. Dépannage rapide

- **`no configuration file provided: not found`**  
  Tu n'es pas dans le dossier du projet. Fais d'abord `cd` vers le dossier contenant `docker-compose.yml`.
- **`error during connect` / `Cannot connect to the Docker daemon`**  
  Docker Desktop n'est pas démarré. Lance-le et attends que l'icône indique *Engine running*.
- **`ModuleNotFoundError: No module named '...'`**  
  Vérifie que le package est bien dans `requirements.txt` et relance `docker compose build`.
- **`CPLEX Error 1016: Community Edition. Problem size limits exceeded`**  
  Le modèle dépasse les 1 000 variables/contraintes autorisées par `cplex` Community Edition dans Docker. Utilise **HiGHS** dans Docker, ou lance le script sur la machine Linux équipée de CPLEX complet.
