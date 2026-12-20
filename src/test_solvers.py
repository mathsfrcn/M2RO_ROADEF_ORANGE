"""
cd C:\Users\Mathis\OneDrive\Documents\M2RO_ROADEF_ORANGE

# Test avec HiGHS
docker compose run --rm dev python src/test_solvers.py --solver highs

# Test avec CPLEX
docker compose run --rm dev python src/test_solvers.py --solver cplex
"""

import argparse
import pulp

def get_solver(solver_name: str, time_limit: int = 60, msg: bool = True):
    name = solver_name.lower()
    if name == "highs":
        # Utilise highspy (installé via pip dans Docker)
        return pulp.HiGHS(msg=msg, timeLimit=time_limit)
    if name == "cplex":
        # Préfère l'API Python CPLEX_PY si le package Python `cplex` est dispo,
        # sinon bascule sur l'exécutable `cplex` (CPLEX_CMD, pratique sur Linux)
        py_solver = pulp.CPLEX_PY(msg=msg, timeLimit=time_limit)
        if py_solver.available():
            return py_solver
        cmd_solver = pulp.CPLEX_CMD(msg=msg, timeLimit=time_limit)
        if cmd_solver.available():
            return cmd_solver
        raise RuntimeError(
            "CPLEX introuvable (ni API Python `cplex`, ni exécutable `cplex` dans le PATH)."
        )
    raise ValueError(f"Solveur inconnu : {solver_name} (attendu : 'highs' ou 'cplex')")

def run_test(solver_name: str) -> None:
    # Petit PLNE jouet :
    #   Maximiser  3x + 2y
    #   Sous       x + y <= 4
    #              2x + y <= 5
    #              x, y >= 0, entiers
    # Solution optimale attendue : x = 1, y = 3, objectif = 9
    prob = pulp.LpProblem("Test_Solveur", pulp.LpMaximize)
    x = prob.add_variable("x", lowBound=0, cat="Integer")
    y = prob.add_variable("y", lowBound=0, cat="Integer")

    prob += 3 * x + 2 * y, "Objectif"
    prob += x + y <= 4, "Contrainte_1"
    prob += 2 * x + y <= 5, "Contrainte_2"

    solver = get_solver(solver_name, msg=True)
    print(f"=== Solveur sélectionné : {solver.name} ===")
    stats = prob.solve(solver)

    print(f"Solveur  : {stats.solver}")
    print(f"Statut   : {stats.status.name}")
    print(f"Temps    : {stats.time:.4f} s")
    print(f"x        : {pulp.value(x)}")
    print(f"y        : {pulp.value(y)}")
    print(f"Objectif : {pulp.value(prob.objective)} (attendu : 9.0)")

def main() -> None:
    parser = argparse.ArgumentParser(description="Test PuLP avec HiGHS ou CPLEX")
    parser.add_argument(
        "--solver",
        choices=["highs", "cplex"],
        default="highs",
        help="Solveur à tester (highs ou cplex)",
    )
    args = parser.parse_args()
    run_test(args.solver)

if __name__ == "__main__":
    main()
