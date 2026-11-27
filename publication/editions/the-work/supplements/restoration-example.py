from hashlib import sha256
from pathlib import Path
from shutil import copy2


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def audit(directory, manifest):
    directory = Path(directory)

    return {
        name: (
            (directory / name).is_file()
            and digest(directory / name) == expected
        )
        for name, expected in manifest.items()
    }


def restore(directory, snapshot, manifest):
    directory = Path(directory)
    snapshot = Path(snapshot)

    for name, valid in audit(
        directory, manifest
    ).items():

        if valid:
            continue

        source = snapshot / name

        if (
            not source.is_file()
            or digest(source) != manifest[name]
        ):
            raise ValueError(
                f"Unverified recovery source: {name}"
            )

        copy2(source, directory / name)

    return audit(directory, manifest)
