from itertools import product
from collections import Counter, defaultdict

P = 7

MECHANISMS = [
    (a, b)
    for a in range(1, P)
    for b in range(P)
]


def apply(mechanism, x):
    a, b = mechanism
    return (a * x + b) % P


def compose(f, g):
    a, b = f
    c, d = g

    return (
        (c * a) % P,
        (c * b + d) % P
    )


def enumerate_representations():
    groups = [
        defaultdict(list)
        for _ in range(3)
    ]

    for f, g in product(MECHANISMS, repeat=2):

        h = compose(f, g)

        for n in range(3):
            internal = tuple(
                apply(f, x)
                for x in range(n)
            )

            groups[n][h, internal].append((f, g))

    return groups


def evaluate_groups(groups):

    total = len(MECHANISMS) ** 2

    for n, collection in enumerate(groups):

        mechanism_counts = Counter(
            len(pairs)
            for pairs in collection.values()
        )

        outcome_counts = Counter()

        optimal_correct = 0

        for pairs in collection.values():

            outcomes = Counter(
                apply(f, 2)
                for f, g in pairs
            )

            outcome_counts[len(outcomes)] += 1

            optimal_correct += max(
                outcomes.values()
            )

        print(
            "Internal observations:", n,
            "\nEvidence groups:", len(collection),
            "\nMechanism counts:", mechanism_counts,
            "\nOutcome counts:", outcome_counts,
            "\nOptimal accuracy:",
            optimal_correct / total,
            "\n"
        )


def test_corruption():

    total = 0
    detected = 0

    valid_sequences = {
        tuple(apply(f, x) for x in range(3))
        for f in MECHANISMS
    }

    for f, g in product(MECHANISMS, repeat=2):

        original = [
            apply(f, x)
            for x in range(3)
        ]

        for position, error in product(
            range(3), range(1, P)
        ):

            corrupted = original.copy()

            corrupted[position] = (
                corrupted[position] + error
            ) % P

            total += 1

            if tuple(corrupted) not in valid_sequences:
                detected += 1

    assert detected == total

    print("Corruptions:", total)
    print("Detected:", detected)


if __name__ == "__main__":

    groups = enumerate_representations()

    assert [len(g) for g in groups] == [
        42, 294, 1764
    ]

    evaluate_groups(groups)
    test_corruption()
