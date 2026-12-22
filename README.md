# libloot for Fedora

RPM packaging for the shared C++ library used by Vortex to sort Bethesda game plugins. The runtime package is `libloot`. The `libloot-devel` subpackage provides the public headers, linker symlink and the `libloot::libloot` CMake target.

The target repositories are Fedora 44, Fedora 45 and Rawhide in [vertigo-red/packages](https://copr.fedorainfracloud.org/coprs/vertigo-red/packages/). The upstream source and API documentation are maintained in [loot/libloot](https://github.com/loot/libloot).


## Building from Git

Use the repository root and the `main` branch with Copr's **make srpm** method. To run the same source preparation locally on Fedora:

```sh
make -f .copr/Makefile srpm outdir="$PWD/srpms"
mock -r fedora-45-x86_64 --rebuild srpms/libloot-*.src.rpm
```

Only source preparation needs network access for upstream archives. The Makefile checks the libloot and testing-plugins archives against `.copr/sources.sha256`. It also fetches seven crates unavailable in the target Fedora repositories and verifies them against upstream Cargo.lock. The remaining crates and GoogleTest come from Fedora packages.

During the RPM build, Cargo resolves dependencies offline against the Fedora registry and the seven local paths. The package builds the shared C++ API and runs the C++ and Rust library tests. The Python and Node.js bindings are outside the build.

## Updating

Update the version, upstream commit abbreviation and release in the spec. Verify the archive checksums, compare the fallback crates with the current Fedora repositories and update the bundled provides and license list as needed. Check that the CMake patch and test fixtures still match the new release.
