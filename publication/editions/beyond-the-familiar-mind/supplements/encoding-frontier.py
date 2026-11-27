from itertools import product
from collections import Counter

# All possible four-bit inputs.
inputs = list(product((0, 1), repeat=4))

# Four individual retrieval targets and parity.
targets = [
    x + (sum(x) % 2,)
    for x in inputs
]

# Bit masks identifying inputs with target value 1.
target_masks = [
    sum(t[j] << i for i, t in enumerate(targets))
    for j in range(5)
]

N = len(inputs)
FULL = (1 << N) - 1


def optimal_scores(encoder):
    """
    Encoder bit i specifies the retained memory
    state for input configuration i.
    """
    n1 = encoder.bit_count()
    n0 = N - n1
    complement = FULL ^ encoder

    scores = []

    for target in target_masks:

        ones1 = (encoder & target).bit_count()
        ones0 = (complement & target).bit_count()

        correct1 = max(ones1, n1 - ones1)
        correct0 = max(ones0, n0 - ones0)

        scores.append(correct1 + correct0)

    return sum(scores[:4]), scores[4]


def investigate():

    outcomes = Counter()
    representatives = {}

    # Evaluate every deterministic one-bit encoder.
    for encoder in range(1 << N):

        result = optimal_scores(encoder)

        outcomes[result] += 1
        representatives[result] = encoder

    frontier = sorted(
        (a, b)
        for a, b in outcomes
        if not any(
            c >= a and d >= b
            and (c, d) != (a, b)
            for c, d in outcomes
        )
    )

    expected_frontier = [
        (32, 16),
        (36, 15),
        (38, 14),
        (40, 13),
        (42, 12),
        (44, 11),
    ]

    assert sum(outcomes.values()) == 65536
    assert frontier == expected_frontier

    # Independent analytical maximum.
    assert max(a for a, b in outcomes) == 44

    # Perfect parity retention.
    assert max(b for a, b in outcomes) == 16

    print("Encoders evaluated:", sum(outcomes.values()))
    print("Individual | Parity | Encoders")

    for a, b in frontier:
        print(
            f"{a / 64:.6f}",
            f"{b / 16:.6f}",
            outcomes[a, b],
            sep=" | "
        )


if __name__ == "__main__":
    investigate()
