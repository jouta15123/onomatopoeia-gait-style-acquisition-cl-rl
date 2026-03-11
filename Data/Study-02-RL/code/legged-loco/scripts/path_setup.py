from __future__ import annotations

import os
import sys
from pathlib import Path


def _add_sys_path(path: Path, *, prepend: bool = False) -> None:
    path_str = str(path)
    if path.is_dir() and path_str not in sys.path:
        if prepend:
            sys.path.insert(0, path_str)
        else:
            sys.path.append(path_str)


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


def configure_archive_paths(script_file: str) -> dict[str, Path]:
    script_path = Path(script_file).resolve()
    scripts_dir = script_path.parent
    legged_loco_root = scripts_dir.parent
    archive_root = _find_archive_root(scripts_dir)
    navila_root = archive_root or legged_loco_root.parent

    actual_legged_loco_root = _first_existing(
        navila_root / "legged-loco",
        navila_root / "Data" / "Study-02-RL" / "code" / "legged-loco",
        legged_loco_root,
    )
    scripts_root = _first_existing(
        navila_root / "scripts",
        actual_legged_loco_root / "scripts",
    )
    hoyo_root = _first_existing(
        navila_root / "hoyo_v1_1",
        navila_root / "Data" / "Study-01-Contrastive" / "code" / "hoyo_v1_1",
    )

    _add_sys_path(actual_legged_loco_root)
    _add_sys_path(navila_root)
    _add_sys_path(actual_legged_loco_root / "scripts")
    _add_sys_path(scripts_root)
    _add_sys_path(hoyo_root.parent)

    for rsl_root in (
        actual_legged_loco_root / "rsl_rl",
        scripts_root / "rsl_rl",
    ):
        _add_sys_path(rsl_root)

    home_root = navila_root.parent
    isaaclab_source = home_root / "IsaacLab" / "source"
    _add_sys_path(isaaclab_source)
    _add_sys_path(isaaclab_source / "isaaclab")
    _add_sys_path(isaaclab_source / "isaaclab_tasks")
    _add_sys_path(isaaclab_source / "isaaclab_rl")

    py_version = f"python{sys.version_info.major}.{sys.version_info.minor}"
    isaaclab_site_packages = (
        isaaclab_source.parent / "env_isaaclab" / "lib" / py_version / "site-packages"
    )
    _add_sys_path(isaaclab_site_packages, prepend=True)

    local_ext_path_groups = [
        (
            "omni.isaac.leggedloco",
            [
                actual_legged_loco_root / "isaaclab_exts" / "omni.isaac.leggedloco",
                navila_root / "isaaclab_exts" / "omni.isaac.leggedloco",
            ],
        ),
        (
            "omni.isaac.vlnce",
            [
                navila_root / "omni.isaac.vlnce",
                navila_root / "isaaclab_exts" / "omni.isaac.vlnce",
            ],
        ),
        (
            "omni.isaac.matterport",
            [
                navila_root / "omni.isaac.matterport",
                navila_root / "isaaclab_exts" / "omni.isaac.matterport",
            ],
        ),
    ]
    for _, candidate_paths in local_ext_path_groups:
        for ext_path in candidate_paths:
            if ext_path.is_dir():
                _add_sys_path(ext_path)

    return {
        "archive_root": navila_root,
        "legged_loco_root": actual_legged_loco_root,
        "navila_root": navila_root,
        "scripts_root": scripts_root,
        "hoyo_root": hoyo_root,
        "isaaclab_source": isaaclab_source,
        "isaaclab_site_packages": isaaclab_site_packages,
    }
