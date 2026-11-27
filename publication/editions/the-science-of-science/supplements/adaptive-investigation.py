from fractions import Fraction as F
from itertools import product
from functools import lru_cache

# Hypothesis-specific deterministic responses.
RESPONSES = (
    (0, 0, 0),
    (0, 1, 0),
    (1, 0, 0),
    (1, 0, 1),
)

PRIOR = (F(1, 4),) * 4
EXPERIMENTS = range(3)
OUTCOMES = (0, 1)


def investigate(reliability):

    r = F(reliability)

    def observe(weights, experiment, outcome):
        return tuple(
            weight * (
                r
                if response[experiment] == outcome
                else 1 - r
            )
            for weight, response
            in zip(weights, RESPONSES)
        )

    def fixed_accuracy(sequence):
        total = F(0)

        for outcomes in product(
            OUTCOMES, repeat=len(sequence)
        ):
            weights = PRIOR

            for experiment, outcome in zip(
                sequence, outcomes
            ):
                weights = observe(
                    weights, experiment, outcome
                )

            total += max(weights)

        return total

    @lru_cache(None)
    def adaptive_accuracy(weights, remaining):

        if remaining == 0 or not sum(weights):
            return max(weights), None

        values = [
            sum(
                adaptive_accuracy(
                    observe(weights, experiment, y),
                    remaining - 1
                )[0]
                for y in OUTCOMES
            )
            for experiment in EXPERIMENTS
        ]

        best = max(values)
        return best, values.index(best)

    for budget in (1, 2, 3):

        sequences = list(
            product(EXPERIMENTS, repeat=budget)
        )

        scores = [
            fixed_accuracy(sequence)
            for sequence in sequences
        ]

        random_accuracy = (
            sum(scores) / len(scores)
        )

        best_fixed = max(scores)

        best_adaptive, first = adaptive_accuracy(
            PRIOR, budget
        )

        if budget == 2:
            assert best_adaptive == r**2
            assert best_fixed == (2*r*r+r)/4

        print(
            f"Reliability: {float(r):.2f}",
            f"Budget: {budget}",
            f"Random: {float(random_accuracy):.4f}",
            f"Fixed: {float(best_fixed):.4f}",
            f"Adaptive: {float(best_adaptive):.4f}",
            f"Initial experiment: {first}",
            sep=" | ",
        )


if __name__ == "__main__":

    for reliability in (
        F(4, 5),
        F(9, 10),
        F(19, 20),
        F(1),
    ):
        investigate(reliability)
