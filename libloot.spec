%global _vpath_srcdir cpp
%global plugins_version 1.6.2
%global revision d0cda3f

Name:           libloot
Version:        0.29.8
Release:        1%{?dist}
Summary:        Library for LOOT metadata and plugin sorting
License:        GPL-3.0-or-later AND MIT AND BSD-3-Clause AND MPL-2.0 AND Unicode-3.0 AND Unicode-DFS-2016 AND Zlib
URL:            https://github.com/loot/libloot
Source0:        https://github.com/loot/libloot/archive/refs/tags/%{version}.tar.gz#/libloot-%{version}.tar.gz
Source1:        https://github.com/Ortham/testing-plugins/archive/%{plugins_version}.tar.gz#/testing-plugins-%{plugins_version}.tar.gz
Source2:        libloot-sources.tar.xz
Source3:        prepare-crates.py
Source4:        delegate-LICENSE-MIT.txt
Patch0:         fedora-offline-build.patch

BuildRequires:  cmake >= 3.24
BuildRequires:  gcc-c++
BuildRequires:  ninja-build
BuildRequires:  cmake(GTest)
BuildRequires:  cargo-rpm-macros
BuildRequires:  cargo
BuildRequires:  python3-tomlkit
BuildRequires:  crate(crc32fast/default)
BuildRequires:  crate(log/std)
BuildRequires:  crate(petgraph/default) >= 0.6
BuildRequires:  crate(rayon/default)
BuildRequires:  crate(rustc-hash/default) >= 2
BuildRequires:  crate(unicase/default)
BuildRequires:  crate(cxx/c++17) >= 1.0.192
BuildRequires:  crate(cxx/default) >= 1.0.192
BuildRequires:  crate(cxx-build/default) >= 1.0.192
BuildRequires:  crate(encoding_rs/default)
BuildRequires:  crate(memchr/std)
BuildRequires:  crate(nom/default) >= 8
BuildRequires:  crate(dirs/default) >= 6
BuildRequires:  crate(keyvalues-parser/default) >= 0.2.4
BuildRequires:  crate(rust-ini/case-insensitive) >= 0.19
BuildRequires:  crate(regex/default)
BuildRequires:  crate(hashlink/default) >= 0.12
BuildRequires:  crate(ordered-float) >= 5.3
BuildRequires:  crate(thiserror) >= 2.0.20
BuildRequires:  crate(arraydeque) >= 0.5.1
BuildRequires:  crate(proc-macro2/default)
BuildRequires:  crate(quote/default)
BuildRequires:  (crate(syn/visit-mut) >= 2 with crate(syn/visit-mut) < 3)
BuildRequires:  (crate(syn/full) >= 2 with crate(syn/full) < 3)
BuildRequires:  crate(tempfile/default)

Provides:       bundled(crate(delegate)) = 0.13.5
Provides:       bundled(crate(esplugin)) = 6.1.4
Provides:       bundled(crate(libloadorder)) = 18.8.2
Provides:       bundled(crate(loot-condition-interpreter)) = 6.0.0
Provides:       bundled(crate(regress)) = 0.12.0
Provides:       bundled(crate(saphyr)) = 0.2.2
Provides:       bundled(crate(saphyr-parser)) = 0.2.2

%description
The LOOT C++ library reads metadata and computes plugin load orders for
Bethesda games.

%package devel
Summary:        Development files for the LOOT C++ library
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Headers and CMake configuration for building applications against libloot.

%prep
%autosetup -p1 -a 1
%{__tar} --no-same-owner -xf %{SOURCE2}
mv testing-plugins-%{plugins_version} testing-plugins
mv libloot-sources crates
python3 %{SOURCE3}
cp %{SOURCE4} vendor/delegate-0.13.5/LICENSE-MIT
mkdir licenses
for file in vendor/*/LICENSE*; do
    dest=licenses/$(basename "$(dirname "$file")")
    mkdir -p "$dest"
    cp "$file" "$dest/"
done
for crate in vendor/saphyr*; do
    cp -r "$crate/.licenses" "licenses/$(basename "$crate")/"
done
%cargo_prep
cargo generate-lockfile --offline

%build
export LIBLOOT_REVISION=%{revision}
export RUSTFLAGS="%{build_rustflags}"
export CARGO_BUILD_JOBS=%{_smp_build_ncpus}
%cmake -DLIBLOOT_INSTALL_DOCS=OFF -DCPACK_PACKAGE_VERSION=%{version}
%cmake_build
(cd cpp && %cargo_license) > LICENSES.dependencies

%install
%cmake_install

%check
(cd %{_vpath_builddir} && ./libloot_tests)
export LIBLOOT_REVISION=%{revision}
%{__cargo} test --offline --locked --profile rpm -j%{_smp_build_ncpus} --lib -p libloot

%files
%license LICENSE LICENSES.dependencies licenses
%doc README.md
%{_libdir}/libloot.so.0
%{_libdir}/libloot.so.%{version}

%files devel
%{_includedir}/loot/
%{_libdir}/libloot.so
%{_libdir}/cmake/libloot/

%changelog
* Tue Dec 22 2026 Vertigo.Red - 0.29.8-1
- Package the shared C++ library and development files for Fedora
