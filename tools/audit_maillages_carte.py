"""Inventory the mesh sources reachable by the Unity free-visit map."""
import argparse
import array
import json
import mmap
import re
import struct
import zlib
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path("unity/SoireeDeMereGrand")
ASSETS = ROOT / "Assets"
ZONE_ROOT = ASSETS / "Refonte/ClairiereIle/ZonesGenerees"
MINIMUM = 10_000
GUID = re.compile(rb"\bguid:\s*([a-f0-9]{32})")
UNITY_HEADER = re.compile(rb"(?m)^--- !u!(\d+) &(-?\d+)")
TEXT_EXTENSIONS = {".asset", ".unity", ".prefab", ".mat", ".controller", ".overridecontroller"}
MODEL_EXTENSIONS = {".fbx", ".glb", ".gltf", ".obj"}


def path_name(path):
    return path.relative_to(ROOT).as_posix()


def reference_graph():
    by_guid = {}
    for meta in ASSETS.rglob("*.meta"):
        raw = meta.read_bytes()[:256]
        match = GUID.search(raw)
        if match:
            by_guid[match[1]] = meta.with_suffix("")
    roots = {path: "Clairière" for path in ZONE_ROOT.glob("*.unity")}
    house = ASSETS / "Resources/MaisonConnectee"
    roots[house / "MaisonQuatreNiveaux.prefab"] = "Maison"
    roots[house / "FacadeOuvrable.prefab"] = "Maison"
    for folder in ("Clairiere", "Construction20261129", "Coffres20261201",
                   "Farming20261129", "FauneMare", "LanterneMaison", "MaisonBroken"):
        for path in (ASSETS / "Resources" / folder).rglob("*"):
            if path.suffix.lower() in TEXT_EXTENSIONS | MODEL_EXTENSIONS:
                roots[path] = "Ressources chargées en jeu"
    for key in ("Sacoche20261129/Aliments.asset",):
        path = ASSETS / "Resources" / key
        if path.is_file():
            roots[path] = "Ressources chargées en jeu"
    coverage = defaultdict(set)
    graph = {}
    unknown = set()
    for root, category in roots.items():
        pending = [root]
        seen = set()
        while pending:
            path = pending.pop()
            if path in seen:
                continue
            seen.add(path)
            if not path.is_file():
                continue
            coverage[path].add(category)
            if path.suffix.lower() not in TEXT_EXTENSIONS:
                continue
            if path not in graph:
                with path.open("rb") as stream:
                    if not stream.read(8).startswith(b"%YAML"):
                        if path.suffix == ".asset":
                            unknown.add(path)
                        graph[path] = []
                        continue
                    with mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data:
                        graph[path] = [by_guid[value] for value in set(GUID.findall(data)) if value in by_guid]
            pending.extend(graph[path])
    return roots, coverage, unknown


def unity_meshes(path):
    with path.open("rb") as stream:
        if not stream.read(8).startswith(b"%YAML"):
            return []
        with mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data:
            headers = list(UNITY_HEADER.finditer(data))
            result = []
            for index, header in enumerate(headers):
                if header[1] != b"43":
                    continue
                end = headers[index + 1].start() if index + 1 < len(headers) else len(data)
                boundary = data.find(b"\n  m_IndexBuffer:", header.end(), end)
                if boundary < 0:
                    boundary = end
                info = data[header.end():boundary]
                name = re.search(rb"(?m)^  m_Name:\s*(.+)$", info)
                submeshes = re.findall(rb"(?m)^    indexCount: (\d+)\r?\n    topology: (\d+)", info)
                count = sum(int(indices) // 3 for indices, topology in submeshes if topology == b"0")
                if name and count:
                    label = name[1].decode("utf-8", "replace").strip()
                    try:
                        label = json.loads(label) if label.startswith('"') else label
                    except ValueError:
                        label = re.sub(r"\\x([0-9A-Fa-f]{2})", lambda value: chr(int(value[1], 16)), label.strip('"'))
                    result.append((label, count))
            return result


def fbx_meshes(path):
    geometries = []
    models = {}
    links = defaultdict(list)
    with path.open("rb") as src:
        header = src.read(27)
        if not header.startswith(b"Kaydara FBX Binary"):
            source = src.read().decode("utf-8", "replace")
            meshes = []
            for match in re.finditer(r'(?ms)Geometry:\s*\d+,\s*"([^"]*)",\s*"Mesh".*?PolygonVertexIndex:.*?a:\s*([^}]+)', source):
                values = array.array("i", (int(value) for value in re.findall(r"-?\d+", match[2])))
                meshes.append((match[1], len(values) - 2 * sum(value < 0 for value in values)))
            if not meshes and "PolygonVertexIndex" in source:
                raise ValueError("FBX texte non reconnu")
            return meshes
        version = struct.unpack_from("<I", header, 23)[0]
        fields = struct.Struct("<QQQB" if version >= 7500 else "<IIIB")

        def value():
            kind = src.read(1)
            if kind in (b"S", b"R"):
                return src.read(struct.unpack("<I", src.read(4))[0])
            layouts = {b"L": "<q", b"I": "<i", b"Y": "<h"}
            fmt = layouts[kind]
            return struct.unpack(fmt, src.read(struct.calcsize(fmt)))[0]

        def label(raw):
            return raw.split(b"\x00\x01", 1)[0].decode("utf-8", "replace").removeprefix("Geometry::").removeprefix("Model::")

        def walk(limit, geometry=None):
            while src.tell() + fields.size <= limit:
                end, nprops, length, name_length = fields.unpack(src.read(fields.size))
                if end == 0:
                    return
                kind = src.read(name_length)
                start = src.tell()
                current = geometry
                if kind in (b"Geometry", b"Model") and nprops >= 3:
                    identifier, name, subtype = value(), value(), value()
                    if kind == b"Geometry" and subtype == b"Mesh":
                        current = [identifier, label(name), 0]
                        geometries.append(current)
                    if kind == b"Model":
                        models[identifier] = label(name)
                elif kind == b"C" and nprops >= 3:
                    link_kind, child, parent = value(), value(), value()
                    if link_kind == b"OO":
                        links[child].append(parent)
                elif kind == b"PolygonVertexIndex" and current is not None:
                    number, encoding, length_bytes = struct.unpack("<III", src.read(13)[1:])
                    payload = src.read(length_bytes)
                    values = array.array("i")
                    values.frombytes(zlib.decompress(payload) if encoding else payload)
                    if number != len(values):
                        raise ValueError("Longueur d’indices FBX inattendue")
                    current[2] = number - 2 * sum(value < 0 for value in values)
                src.seek(start + length)
                if src.tell() + fields.size < end:
                    walk(end, current)
                src.seek(end)

        walk(path.stat().st_size)
    return [(next((models[key] for key in links[identifier] if key in models), name or f"Mesh {identifier}"), count)
            for identifier, name, count in geometries if count > 0]


def other_meshes(path):
    if path.suffix == ".obj":
        with path.open("rb") as stream:
            counts = Counter()
            name = path.stem
            for line in stream:
                if line.startswith(b"o "):
                    name = line[2:].strip().decode("utf-8", "replace")
                elif line.startswith(b"f "):
                    counts[name] += len(line.split()) - 3
        return list(counts.items())
    if path.suffix == ".glb":
        with path.open("rb") as stream:
            stream.seek(12)
            size, kind = struct.unpack("<I4s", stream.read(8))
            if kind != b"JSON":
                raise ValueError("GLB sans bloc JSON initial")
            model = json.loads(stream.read(size))
    else:
        model = json.loads(path.read_text(encoding="utf-8"))
    accessors = model["accessors"]
    result = []
    for index, mesh in enumerate(model.get("meshes", [])):
        count = 0
        for part in mesh["primitives"]:
            if part.get("mode", 4) == 4:
                accessor = part.get("indices", part["attributes"]["POSITION"])
                count += accessors[accessor]["count"] // 3
        result.append((mesh.get("name", f"Mesh {index}"), count))
    return result


def category(path, scopes):
    relative = path_name(path)
    for label in ("Grenier", "Etage1", "Rez", "SousSol", "PortesVertes", "Rideaux"):
        if relative.startswith(f"Assets/MaisonInteractions/{label}/"):
            return {"Etage1": "Étage 1", "Rez": "Rez-de-chaussée", "SousSol": "Sous-sol",
                    "PortesVertes": "Portes"}.get(label, label)
    if "/MaisonConnectee/" in relative or "Maison" in scopes and "Clairière" not in scopes:
        return "Maison commune"
    if "Clairière" in scopes:
        return "Clairière"
    if "/Coffres/" in relative or "/Coffres20261201/" in relative:
        return "Coffres"
    return "Ressources chargées en jeu"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    roots, paths, unknown = reference_graph()
    records = []
    errors = []
    for path, scopes in sorted(paths.items()):
        ext = path.suffix.lower()
        try:
            if ext == ".fbx":
                items = fbx_meshes(path)
            elif ext in MODEL_EXTENSIONS:
                items = other_meshes(path)
            elif ext in {".asset", ".prefab", ".unity"} and path not in unknown:
                items = unity_meshes(path)
            else:
                continue
            records.extend((category(path, scopes), name, count, path_name(path)) for name, count in items)
        except (ValueError, KeyError, OSError, struct.error, zlib.error) as error:
            errors.append((path_name(path), str(error)))
    large = sorted((row for row in records if row[2] > MINIMUM), key=lambda item: (-item[2], item[0], item[1]))
    counts = Counter(row[0] for row in large)
    lines = [
        "# Inventaire des maillages de La Soirée de Mère-grand", "",
        "Relevé des sources liées à Visite libre. Périmètre : clairière principale, 16 zones, "
        "maison et façade, coffres, végétation et accessoires chargés depuis les ressources repérées.", "",
        f"- {len(paths)} fichiers référencés, {len(records)} maillages comptés et {len(large)} au-dessus de 10 000 triangles.",
        "- Les données FBX comptent les maillages du fichier référencé, y compris ceux qui peuvent être "
        "masqués ou inutilisés dans une scène. Les instances répétées et les textures sont exclues du compte.",
        "- Pour les maillages Unity, le nombre correspond aux indices de sous-maillages triangulés. "
        "Les FBX sont comptés avant leur import Unity. Les maillages générés seulement en jeu nécessitent un relevé dans le moteur.", "",
        "| Zone ou dossier | Maillages au-dessus de 10 000 |", "|---|---:|",
    ]
    lines += [f"| {group} | {count} |" for group, count in counts.most_common()]
    lines += ["", "## Liste complète", "", "| Triangles | Maillage | Zone ou dossier | Fichier source |",
              "|---:|---|---|---|"]
    for group, name, count, path in large:
        safe_name = name.replace("|", r"\|").replace("\n", " ")
        lines.append(f"| {count:,} | {safe_name} | {group} | `{path}` |")
    animation_meshes = sum("/MaisonInteractions/Animations/" in row[3] for row in large)
    if animation_meshes:
        lines += ["", f"{animation_meshes} entrées de la maison commune sont des maillages embarqués dans des FBX d’animation. "
                  "Vérifier les liens vers les modèles avant de les compter comme du mobilier affiché en jeu."]
    if errors or unknown:
        lines += ["", "## Fichiers à vérifier dans Unity", ""]
        lines += [f"- `{path}` · {error}" for path, error in errors]
        lines += [f"- `{path_name(path)}` · fichier Unity non YAML" for path in sorted(unknown)]
    args.report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"roots={len(roots)} paths={len(paths)} meshes={len(records)} above={len(large)} unknown={len(unknown)} errors={len(errors)}")
    print(counts)
    for row in large[:22]:
        print(row)


if __name__ == "__main__":
    main()
