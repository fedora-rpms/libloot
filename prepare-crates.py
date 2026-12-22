"""Verify the fallback crate archives against upstream's lock and wire them into Cargo."""
import hashlib
from pathlib import Path
import shutil
import tarfile
import tomllib

import tomlkit


def main():
    packages = tomllib.loads(Path("Cargo.lock").read_text())["package"]
    checksums = {f"{p['name']}-{p['version']}": p["checksum"] for p in packages if "checksum" in p}
    overrides = {}
    vendor = Path("vendor")
    for archive in sorted(Path("crates").glob("*.crate")):
        name = archive.stem
        if hashlib.sha256(archive.read_bytes()).hexdigest() != checksums[name]:
            raise ValueError(f"{archive.name} differs from Cargo.lock")
        with tarfile.open(archive) as source:
            if any(Path(m.name).parts[0] != name for m in source):
                raise ValueError(f"Unexpected crate layout in {archive.name}")
            source.extractall(vendor, filter="data")
        crate = vendor / name
        manifest = crate / "Cargo.toml"
        spec = tomlkit.loads(manifest.read_text())
        pkg = spec["package"]
        if f"{pkg['name']}-{pkg['version']}" != name:
            raise ValueError(f"Wrong package identity in {name}")
        # These APIs are specific to Windows and are absent from Fedora's registry.
        if pkg["name"] == "libloadorder":
            del spec["target"]["cfg(windows)"]
            manifest.write_text(tomlkit.dumps(spec))
        overrides[pkg["name"]] = {"path": crate.as_posix()}
    # Minimal buildroots can omit the %doc file used by include_str!().
    parser = Path("/usr/share/cargo/registry/keyvalues-parser-0.2.4")
    if parser.is_dir() and not (parser / "README.md").exists():
        local = Path("keyvalues-parser")
        shutil.copytree(parser, local)
        (local / "README.md").touch()
        overrides["keyvalues-parser"] = {"path": local.as_posix()}

    manifest = Path("Cargo.toml")
    project = tomlkit.loads(manifest.read_text())
    project["patch"] = {"crates-io": overrides}
    manifest.write_text(tomlkit.dumps(project))


if __name__ == "__main__":
    main()
