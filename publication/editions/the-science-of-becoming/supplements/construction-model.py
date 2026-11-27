from itertools import combinations

TARGETS = "ABCDE"

INDEPENDENT_COST = dict(zip(
    TARGETS, [2, 2, 2, 4, 5]
))

PREREQUISITES = {
    "A": set(),
    "B": set(),
    "C": set(),
    "D": set("AB"),
    "E": set("CD"),
}

COST = {
    "H": 2,
    **{
        "i" + x: INDEPENDENT_COST[x]
        for x in TARGETS
    },
    **{
        "g" + x: 1
        for x in TARGETS
    },
}

CONFIGURATIONS = {
    "Independent": {
        "i" + x for x in TARGETS
    },
    "Shared": {
        "H", *("g" + x for x in TARGETS)
    },
    "Hybrid": set(COST),
}


def total_cost(state):
    return sum(COST[x] for x in state)


def live_capabilities(state):
    live = {
        x for x in TARGETS
        if "i" + x in state
    }

    if "H" in state:
        for x in TARGETS:
            if (
                "g" + x in state
                and PREREQUISITES[x] <= live
            ):
                live.add(x)

    return live


def admissible_addition(state, mechanism):
    if mechanism.startswith("g"):
        return (
            "H" in state
            and PREREQUISITES[mechanism[1]]
            <= live_capabilities(state)
        )

    return True


def enumerate_sequential(
    allowed, budget, horizon=6
):
    reachable = {frozenset()}

    for _ in range(horizon):
        additions = set()

        for state in reachable:
            for mechanism in allowed - state:
                candidate = state | {mechanism}

                if (
                    total_cost(candidate) <= budget
                    and admissible_addition(
                        state, mechanism
                    )
                ):
                    additions.add(candidate)

        reachable |= additions

    return reachable


def enumerate_subsets(
    allowed, budget, horizon=6
):
    reachable = set()

    for n in range(horizon + 1):
        for group in combinations(allowed, n):
            state = frozenset(group)

            if total_cost(state) > budget:
                continue

            if all(
                admissible_addition(state, x)
                for x in state
            ):
                reachable.add(state)

    return reachable


def evaluate(state):
    normal = len(live_capabilities(state))

    retained = min(
        (
            len(live_capabilities(state - {x}))
            for x in state
        ),
        default=0,
    )

    return normal, retained


def pareto_frontier(states):
    outcomes = {
        evaluate(state) for state in states
    }

    return sorted(
        x for x in outcomes
        if not any(
            y != x
            and y[0] >= x[0]
            and y[1] >= x[1]
            for y in outcomes
        )
    )


def run():
    comparisons = 0

    for budget in range(16):
        for name, allowed in CONFIGURATIONS.items():

            sequential = enumerate_sequential(
                allowed, budget
            )

            subsets = enumerate_subsets(
                allowed, budget
            )

            assert sequential == subsets

            comparisons += 1

            print(
                budget,
                name,
                len(sequential),
                pareto_frontier(sequential),
            )

    print("Matching comparisons:", comparisons)


if __name__ == "__main__":
    run()
