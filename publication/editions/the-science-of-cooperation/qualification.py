from itertools import combinations
from collections import Counter
from fractions import Fraction

N = 5
EDGES = list(combinations(range(N), 2))


def partitions(items):
    """Generate each set partition exactly once."""
    if not items:
        yield ()
        return

    first, *rest = items

    for p in partitions(rest):
        yield ((first,),) + p

        for i in range(len(p)):
            yield (
                p[:i]
                + ((first,) + p[i],)
                + p[i + 1:]
            )


PARTITIONS = list(partitions(list(range(N))))

assert len(PARTITIONS) == 52
assert len(set(PARTITIONS)) == 52


def encode_partition(partition):
    masks = []
    fixed_cost = 0

    for block in partition:

        if len(block) == 1:
            continue

        mask = sum(
            1 << j
            for j, (a, b) in enumerate(EDGES)
            if a in block and b in block
        )

        masks.append(mask)

        # Four times (1 + k/2).
        fixed_cost += 4 + 2 * len(block)

    return masks, fixed_cost


SPECS = [
    encode_partition(p)
    for p in PARTITIONS
]


def evaluate(graph, spec):
    masks, fixed_cost = spec

    internal_counts = [
        (graph & mask).bit_count()
        for mask in masks
    ]

    cross_edges = (
        graph.bit_count()
        - sum(internal_counts)
    )

    cost = 4 * cross_edges + fixed_cost

    failure_exposure = max(
        internal_counts,
        default=0
    )

    return (
        cost,
        failure_exposure,
        len(masks)
    )


totals = [0, 0, 0, 0]
classes = Counter()
overhead_wins = Counter()
failure_totals = Counter()

GRAPH_COUNT = 1 << len(EDGES)

for graph in range(GRAPH_COUNT):

    m = graph.bit_count()

    direct = 4 * m
    central = 14

    binary = min(direct, central)

    selected = min(
        evaluate(graph, spec)
        for spec in SPECS
    )

    optimal, exposure, hub_count = selected

    assert optimal <= binary

    for i, cost in enumerate(
        (direct, central, binary, optimal)
    ):
        totals[i] += cost

    if optimal == direct:
        classes["direct"] += 1

    if optimal == central:
        classes["central"] += 1

    if optimal < binary:
        classes["intermediate"] += 1

    for overhead in (0, 1, 2, 4):

        if optimal + overhead < binary:
            overhead_wins[overhead] += 1

    failure_totals["central"] += m
    failure_totals["partitioned"] += exposure


assert GRAPH_COUNT == 1024
assert GRAPH_COUNT * len(SPECS) == 53248

assert totals == [
    20480,
    14336,
    13712,
    13472
]

assert classes == {
    "direct": 166,
    "central": 738,
    "intermediate": 120
}

assert overhead_wins[0] == 120
assert overhead_wins[1] == 120
assert overhead_wins[2] == 0
assert overhead_wins[4] == 0

assert failure_totals["central"] == 5120
assert failure_totals["partitioned"] == 4680


print("Mean coordination costs:")

for name, total in zip(
    ("Direct", "Central", "Binary", "Partitioned"),
    totals
):
    mean = Fraction(total, 4 * GRAPH_COUNT)
    print(name, mean, float(mean))

print("Optimal architecture classes:", classes)

print("Overhead sensitivity:", dict(overhead_wins))

print(
    "Mean intermediary failure exposure:",
    {
        key: float(Fraction(value, GRAPH_COUNT))
        for key, value in failure_totals.items()
    }
)
