#!/usr/bin/env python3
"""Export Unity serialized Mesh/Texture/Audio objects into Godot-readable files.

UnityPy is used only as a format converter. This does not recreate Unity scene
hierarchies, skinning rigs, animation state machines, shaders, or gameplay.
Every exported object receives a provenance record with source asset and path ID.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path


def safe_name(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9._-]+", "_", value.strip())
    return value.strip("._")[:100] or "unnamed"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()




def copy_loose_asset_files(assets_root: Path, output_root: Path, records: list, counts: dict) -> None:
    """Preserve AssetRipper's already-decoded image, font and FMOD bank files.

    These files are not Unity serialized objects, so UnityPy's object iterator
    does not see them. FMOD .bank files are retained as source data; this does
    not make them directly playable by Godot.
    """
    extensions = {
        ".png": ("textures", "TextureFile"),
        ".jpg": ("textures", "TextureFile"),
        ".jpeg": ("textures", "TextureFile"),
        ".otf": ("fonts", "FontFile"),
        ".ttf": ("fonts", "FontFile"),
        ".bank": ("audio_banks", "AudioBank"),
    }
    used_destinations = set()
    case_collision_renames = 0
    for source in sorted(assets_root.rglob("*")):
        if not source.is_file() or source.is_symlink():
            continue
        category = extensions.get(source.suffix.lower())
        if category is None:
            continue
        folder, type_name = category
        relative = source.relative_to(assets_root)
        destination = output_root / folder / relative
        destination_key = destination.relative_to(output_root).as_posix().casefold()
        renamed_for_collision = False
        if destination_key in used_destinations:
            # GitHub artifact paths are case-insensitive on some clients/runners.
            # Preserve both source files by adding a deterministic source-path hash.
            source_path_hash = hashlib.sha256(relative.as_posix().encode("utf-8")).hexdigest()[:12]
            destination = destination.with_name(
                f"{source.stem}__{source_path_hash}{source.suffix}"
            )
            destination_key = destination.relative_to(output_root).as_posix().casefold()
            if destination_key in used_destinations:
                raise RuntimeError(f"Could not make case-insensitive asset path unique: {relative}")
            renamed_for_collision = True
            case_collision_renames += 1
        used_destinations.add(destination_key)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(source.read_bytes())
        counts[type_name] += 1
        records.append({
            "type": type_name,
            "name": source.stem,
            "source_asset": relative.as_posix(),
            "path_id": None,
            "output": destination.relative_to(output_root).as_posix(),
            "bytes": destination.stat().st_size,
            "sha256": digest(destination),
            "renamed_for_case_collision": renamed_for_collision,
            "integration_status": "PRESERVED_SOURCE_ONLY" if type_name == "AudioBank" else "COPIED_ASSET_FILE",
        })
    return case_collision_renames


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--assets-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    if not args.assets_root.is_dir():
        raise SystemExit(f"Assets root does not exist: {args.assets_root}")

    try:
        import UnityPy
    except ImportError as exc:
        raise SystemExit("UnityPy is required; install the pinned requirements.") from exc

    args.output.mkdir(parents=True, exist_ok=True)
    env = UnityPy.load(str(args.assets_root))
    records = []
    counts = {"Mesh": 0, "Texture2D": 0, "Sprite": 0, "AudioClip": 0, "Font": 0, "TextureFile": 0, "AudioBank": 0, "FontFile": 0}
    errors = []

    for obj in env.objects:
        type_name = obj.type.name
        if type_name not in counts:
            continue
        try:
            parsed = obj.parse_as_object()
            name = safe_name(getattr(parsed, "m_Name", "") or f"{type_name}_{obj.path_id}")
            stem = f"{name}_{obj.path_id}"
            output_path = None

            if type_name == "Mesh":
                output_path = args.output / "meshes" / f"{stem}.obj"
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_text(parsed.export(), encoding="utf-8", newline="")
            elif type_name in ("Texture2D", "Sprite"):
                output_path = args.output / "textures" / f"{stem}.png"
                output_path.parent.mkdir(parents=True, exist_ok=True)
                parsed.image.save(output_path)
            elif type_name == "AudioClip":
                samples = parsed.samples
                if not samples:
                    continue
                for sample_name, payload in samples.items():
                    audio_path = args.output / "audio" / f"{stem}_{safe_name(sample_name)}.wav"
                    audio_path.parent.mkdir(parents=True, exist_ok=True)
                    audio_path.write_bytes(payload)
                    records.append({
                        "type": type_name,
                        "name": name,
                        "source_asset": str(getattr(obj.assets_file, "name", "")),
                        "path_id": int(obj.path_id),
                        "output": audio_path.relative_to(args.output).as_posix(),
                        "bytes": audio_path.stat().st_size,
                        "sha256": digest(audio_path),
                    })
                counts[type_name] += 1
                continue
            elif type_name == "Font":
                font_data = bytes(getattr(parsed, "m_FontData", b""))
                if not font_data:
                    continue
                ext = ".otf" if font_data[:4] == b"OTTO" else ".ttf"
                output_path = args.output / "fonts" / f"{stem}{ext}"
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_bytes(font_data)

            if output_path and output_path.is_file() and output_path.stat().st_size:
                counts[type_name] += 1
                records.append({
                    "type": type_name,
                    "name": name,
                    "source_asset": str(getattr(obj.assets_file, "name", "")),
                    "path_id": int(obj.path_id),
                    "output": output_path.relative_to(args.output).as_posix(),
                    "bytes": output_path.stat().st_size,
                    "sha256": digest(output_path),
                })
        except Exception as exc:
            errors.append({
                "type": type_name,
                "path_id": int(getattr(obj, "path_id", 0)),
                "error": f"{type(exc).__name__}: {exc}"[:500],
            })

    case_collision_renames = copy_loose_asset_files(args.assets_root, args.output, records, counts)

    report = {
        "schema": "fall-guys-unitypy-export/v1",
        "status": "LOOSE_ASSETS_COPIED_WITH_RUNTIME_LIMITATIONS",
        "source_assets_root": str(args.assets_root),
        "counts": counts,
        "exported_count": len(records),
        "error_count": len(errors),
        "case_collision_renames": case_collision_renames,
        "exports": records,
        "errors": errors[:500],
        "limitations": [
            "OBJ mesh export does not preserve Unity skinning, bones, rig hierarchy, or animation.",
            "Copied PNG/JPG files preserve decoded source textures; Unity materials/shaders still require conversion. FMOD .bank files are preserved but are not directly playable by Godot and require event/sample extraction.",
            "Unity scenes, prefabs, colliders, transforms and gameplay logic require semantic conversion.",
            "Exported assets are not proof of original visual or gameplay fidelity.",
        ],
    }
    (args.output / "godot-asset-export-report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "counts": counts,
        "exported_count": len(records),
        "error_count": len(errors),
        "case_collision_renames": case_collision_renames,
        "status": report["status"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
