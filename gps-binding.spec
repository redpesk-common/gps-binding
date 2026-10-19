Name: gps-binding
Version: 2.0.22
Release: 1%{?dist}
License:  APL2.0
Summary: Gps service set to be used in the redpesk
URL: https://git.ovh.iot/redpesk/redpesk-common/gps-binding
Source: %{name}-%{version}.tar.gz

%bcond_with coverage

%global _afmappdir %{_prefix}/redpesk
%global coverage_dir %{_libexecdir}/redtest/%{name}/coverage_data

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  afb-cmake-modules
BuildRequires:  pkgconfig(json-c)
BuildRequires:  pkgconfig(afb-binding)
BuildRequires:  pkgconfig(afb-libhelpers)
BuildRequires:  pkgconfig(afb-libcontroller)
BuildRequires:  pkgconfig(libsystemd) >= 222
BuildRequires:  pkgconfig(afb-helpers4)
BuildRequires:  pkgconfig(libgps)
BuildRequires:  pkgconfig(liburcu)


%if 0%{?suse_version}
BuildRequires:  libdb-4_8-devel
%else
BuildRequires:  libdb-devel
%endif

Requires:       afb-binder

%description
This binding provide a gps service


%package redtest
Summary: redtest package
Requires: %{name} = %{version}-%{release}
Requires: afb-test-py
Requires: afb-libpython
Requires: gpsd
Requires: gpsd-clients
%if %{with coverage}
Requires: gcc
%endif

%description redtest
This package contains the redtest test suite. Coverage support is disabled by
default and can be enabled at build time with --with coverage.

%prep
%autosetup -p 1

%build
mkdir build && cd build
%cmake \
  -DAFM_APP_DIR=%{_afmappdir} \
%if %{with coverage}
  -DCMAKE_BUILD_TYPE=Debug \
  -DCMAKE_C_FLAGS="--coverage -fPIC" \
  -DCMAKE_CXX_FLAGS="--coverage -fPIC" \
%else
  -DCMAKE_BUILD_TYPE=Release \
%endif
  ..

%cmake_build
cd ..

%install
cd build
%cmake_install
cd ..

# Install redtest scripts (for testing)
install -Dm755 redtest/run-redtest %{buildroot}%{_libexecdir}/redtest/%{name}/run-redtest
install -Dm755 redtest/gcov-total.sh %{buildroot}%{_libexecdir}/redtest/%{name}/gcov-total.sh
install -Dm644 test/tests.py %{buildroot}%{_libexecdir}/redtest/%{name}/tests.py
install -Dm644 test/lorient.nmea %{buildroot}%{_libexecdir}/redtest/%{name}/lorient.nmea

%if %{with coverage}
# Copy gcov metadata into the redtest package.
mkdir -p %{buildroot}%{coverage_dir}
cd build
find . -name "*.gcno" -exec cp --parents {} %{buildroot}%{coverage_dir}/ \;
cd ..

# Enable coverage in the installed redtest runner.
sed -i 's/^COVERAGE=no$/COVERAGE=yes/' \
  %{buildroot}%{_libexecdir}/redtest/%{name}/run-redtest
%endif

%files
%defattr(-,root,root)
%dir %{_afmappdir}/%{name}
%{_afmappdir}/%{name}/lib/
%{_afmappdir}/%{name}/.rpconfig/


%files redtest
%defattr(-,root,root)
%{_libexecdir}/redtest/%{name}/run-redtest
%{_libexecdir}/redtest/%{name}/gcov-total.sh
%{_libexecdir}/redtest/%{name}/tests.py
%{_libexecdir}/redtest/%{name}/lorient.nmea
%if %{with coverage}
%{coverage_dir}
%endif

