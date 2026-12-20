import argparse
import json
from pathlib import Path


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def solve(net: dict, tm: dict, scenario: dict) -> dict:
    """
    Point d'entrée du modèle d'optimisation.

    Pour l'instant, retourne une solution baseline valide : aucun chemin SR
    personnalisé (toutes les demandes utilisent le plus court chemin IGP).
    """
    # TODO: remplacer par le modèle d'optimisation (PLNE / heuristique)
    srpaths = []
    return {"srpaths": srpaths}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Solveur M2RO - Challenge EURO/ROADEF 2026 (Orange)"
    )
    parser.add_argument("--net", required=True, type=Path, help="Fichier JSON topologie réseau")
    parser.add_argument("--tm", required=True, type=Path, help="Fichier JSON matrice de trafic")
    parser.add_argument("--scenario", required=True, type=Path, help="Fichier JSON scénario")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("outputs/solution.json"),
        help="Fichier JSON de sortie (srpaths)",
    )
    args = parser.parse_args()

    net = load_json(args.net)
    tm = load_json(args.tm)
    scenario = load_json(args.scenario)

    print(f"Réseau     : {len(net['nodes'])} noeuds, {len(net['links'])} arcs")
    print(f"Trafic     : {len(tm['demands'])} demandes sur {tm['num_time_slots']} pas de temps")
    print(
        f"Scénario   : max_segments={scenario['max_segments']}, "
        f"budgets={scenario['budget']}, interventions={scenario['interventions']}"
    )

    solution = solve(net, tm, scenario)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as f:
        json.dump(solution, f, indent=2)

    print(f"Solution écrite dans : {args.output}")


if __name__ == "__main__":
    main()
