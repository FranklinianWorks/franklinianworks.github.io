"""Install released scientific editions into a built public site."""

from pathlib import Path
import hashlib
import json
import shutil
import sys
import xml.etree.ElementTree as ET

source = Path(__file__).resolve().parent / "editions"
site = Path(sys.argv[1]).resolve(strict=True)
base = "https://franklinianworks.github.io/"

rows = []

for edition in sorted(source.iterdir()):

    if not edition.is_dir():
        raise RuntimeError("Unexpected edition entry.")

    metadata = json.loads(
        (edition / "metadata.json").read_text(encoding="utf-8")
    )

    slug = metadata["work_id"]
    url = base + "editions/" + slug + "/"

    if edition.name != slug or metadata["canonical_url"] != url:
        raise RuntimeError("Edition identity mismatch.")

    files = metadata["files"]

    actual = {
        p.relative_to(edition).as_posix()
        for p in edition.rglob("*") if p.is_file()
    }

    if actual != set(files) | {"metadata.json"}:
        raise RuntimeError("Edition inventory mismatch.")

    for name, record in files.items():
        relative = Path(name)
        path = edition / relative

        if (relative.is_absolute() or ".." in relative.parts
            or not path.resolve().is_relative_to(edition.resolve())
            or path.is_symlink()):
            raise RuntimeError("Unsafe edition path.")

        data = path.read_bytes()

        if (hashlib.sha256(data).hexdigest() != record["sha256"]
            or len(data) != record["bytes"]):
            raise RuntimeError("Edition fingerprint mismatch.")

    target = site / "editions" / slug

    if target.exists():
        raise RuntimeError("Edition route collision.")

    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(edition, target)

    rows.append({
        "work_id": slug,
        "work_number": metadata["work_number"],
        "title": metadata["title"],
        "author": metadata["author"],
        "edition": metadata["edition"],
        "license": metadata["license"],
        "html": url,
        "markdown": url + "work.md",
        "metadata": url + "metadata.json",
        "files": {
            name: {"url": url + name, **record}
            for name, record in files.items()
        }
    })

rows.sort(key=lambda row: row["work_number"])

machine = site / "machine"
machine.mkdir(exist_ok=True)

with (machine / "catalog.json").open("x", encoding="utf-8") as output:
    json.dump({
        "schema": 1,
        "collection": "The Franklinian Works",
        "editions": rows
    }, output, indent=2)
    output.write("\n")

ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
ET.register_namespace("", ns)

sitemap = site / "sitemap.xml"
tree = ET.parse(sitemap)
document = tree.getroot()

existing = {
    n.text for n in document.findall(f".//{{{ns}}}loc")
}

for row in rows:
    if row["html"] not in existing:
        entry = ET.SubElement(document, f"{{{ns}}}url")
        ET.SubElement(entry, f"{{{ns}}}loc").text = row["html"]
        existing.add(row["html"])

tree.write(sitemap, encoding="utf-8", xml_declaration=True)

print("Scientific editions installed:", len(rows))
print("Machine catalog and sitemap: CREATED")
