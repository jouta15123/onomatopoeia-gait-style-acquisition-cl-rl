from __future__ import annotations

from pathlib import Path


def _first_existing(*paths: Path) -> Path:
    for path in paths:
        if path.exists():
            return path
    return paths[0]


def _find_archive_root(start: Path) -> Path | None:
    for candidate in (start, *start.parents):
        if (candidate / "MIGRATION_MAP.md").is_file() and (candidate / "Data").is_dir():
            return candidate
    return None


def resolve_contrastive_layout(script_file: str) -> dict[str, Path]:
    script_path = Path(script_file).resolve()
    archive_root = _find_archive_root(script_path.parent)
    default_repo_root = script_path.parents[2]

    if archive_root is None:
        hoyo_root = default_repo_root / "hoyo_v1_1"
        motionclip_root = default_repo_root / "MotionCLIP"
        return {
            "archive_root": default_repo_root,
            "package_root": default_repo_root,
            "hoyo_root": hoyo_root,
            "motionclip_root": motionclip_root,
        }

    code_root = archive_root / "Data" / "Study-01-Contrastive" / "code"
    hoyo_root = _first_existing(
        archive_root / "hoyo_v1_1",
        code_root / "hoyo_v1_1",
        script_path.parents[1],
    )
    motionclip_root = _first_existing(
        archive_root / "MotionCLIP",
        code_root / "MotionCLIP",
    )
    package_root = hoyo_root.parent
    return {
        "archive_root": archive_root,
        "package_root": package_root,
        "hoyo_root": hoyo_root,
        "motionclip_root": motionclip_root,
    }
