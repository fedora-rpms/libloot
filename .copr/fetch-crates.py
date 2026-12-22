"""Fetch only the crates missing from the target Fedora repositories."""
import concurrent.futures
import hashlib
from pathlib import Path
import subprocess
import sys
import tomllib

CRATES = (
    "delegate", "esplugin", "libloadorder", "loot-condition-interpreter",
    "regress", "saphyr", "saphyr-parser",
)


def main():
    lock, destination = map(Path, sys.argv[1:])
    packages = [p for p in tomllib.loads(lock.read_text())["package"] if p["name"] in CRATES]
    if sorted(p["name"] for p in packages) != sorted(CRATES):
        raise ValueError("Check fallback crate versions in the upstream lockfile")

    def fetch(package):
        name, version = package["name"], package["version"]
        path = destination / f"{name}-{version}.crate"
        subprocess.run(["curl", "--fail", "--location", "--silent", "--show-error", "--retry", "4",
                        "--output", str(path), f"https://static.crates.io/crates/{name}/{path.name}"], check=True)
        if hashlib.sha256(path.read_bytes()).hexdigest() != package["checksum"]:
            raise ValueError(f"Incorrect Cargo.lock checksum for {path.name}")

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        list(executor.map(fetch, packages))


if __name__ == "__main__":
    main()
