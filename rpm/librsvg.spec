Name:           librsvg
Summary:        An SVG library based on cairo
Version:        2.63.4
Release:        1
License:        GPLv2 AND LGPLv2+ AND MIT
URL:            https://github.com/sailfishos/librsvg
Source0:        %{name}-%{version}.tar.xz
# Contains vendor/, .cargo/config.toml
Source1:        vendor.tar.zst
BuildRequires:  pkgconfig(cairo) >= 1.18.0
BuildRequires:  pkgconfig(cairo-png)  >= 1.2.0
BuildRequires:  pkgconfig(fontconfig)
BuildRequires:  pkgconfig(freetype2) >= 2.8.0
BuildRequires:  pkgconfig(gdk-pixbuf-2.0) >= 2.20
BuildRequires:  pkgconfig(gio-2.0) >= 2.24.0
BuildRequires:  pkgconfig(gio-unix-2.0)
BuildRequires:  pkgconfig(gobject-introspection-1.0)
BuildRequires:  pkgconfig(gmodule-2.0)
BuildRequires:  pkgconfig(gthread-2.0) >= 2.12.0
BuildRequires:  pkgconfig(libxml-2.0) >= 2.9.0
BuildRequires:  pkgconfig(pangocairo) >= 1.46.0
BuildRequires:  pkgconfig(pangoft2) >= 1.46.0
BuildRequires:  vala-devel
BuildRequires:  vala
BuildRequires:  meson
BuildRequires:  cargo-c

BuildRequires:  rust >= 1.75.0
BuildRequires:  rust-std-static
BuildRequires:  cargo

Patch1:         0001-Add-verbose-flag-to-cargo.patch

%description
An SVG library based on cairo.

%package devel
Summary:        Libraries and include files for developing with librsvg
Requires:       %{name} = %{version}-%{release}

%description devel
This package provides the necessary development libraries and include
files to allow you to develop with librsvg.

%package tools
Summary:        Extra tools for librsvg
Requires:       %{name} = %{version}-%{release}

%description tools
This package provides extra utilities based on the librsvg library.

%prep
%autosetup -p1 -n %{name}-%{version}/%{name}

%build

%ifarch %arm32
%global sb2_target armv7-unknown-linux-gnueabihf
%endif
%ifarch %arm64
%global sb2_target aarch64-unknown-linux-gnu
%endif
%ifarch %ix86
%global sb2_target i686-unknown-linux-gnu
%endif

%ifarch armv7hl
export CARGO_TARGET_ARMV7_UNKNOWN_LINUX_GNUEABIHF_LINKER=armv7hl-meego-linux-gnueabi-gcc
export CC_armv7_unknown_linux_gnueabihf=armv7hl-meego-linux-gnueabi-gcc
export CXX_armv7_unknown_linux_gnueabihf=armv7hl-meego-linux-gnueabi-g++
export AR_armv7_unknown_linux_gnueabihf=armv7hl-meego-linux-gnueabi-ar
export PKG_CONFIG_ALLOW_CROSS_armv7_unknown_linux_gnueabihf=1
%endif

%ifarch aarch64
export CARGO_TARGET_I686_UNKNOWN_LINUX_GNU_LINKER=aarch64-meego-linux-gnu-gcc
export CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER=aarch64-meego-linux-gnu-gcc
export CC_aarch64_unknown_linux_gnu=aarch64-meego-linux-gnu-gcc
export CXX_aarch64_unknown_linux_gnu=aarch64-meego-linux-gnu-g++
export AR_aarch64_unknown_linux_gnu=aarch64-meego-linux-gnu-ar
export PKG_CONFIG_ALLOW_CROSS_aarch64_unknown_linux_gnu=1
%endif

%ifarch %ix86
export PKG_CONFIG_ALLOW_CROSS_i686_unknown_linux_gnu=1
%endif

# https://git.sailfishos.org/mer-core/gecko-dev/blob/master/rpm/xulrunner-qt5.spec#L224
# When cross-compiling under SB2 rust needs to know what arch to emit
# when nothing is specified on the command line. That usually defaults
# to "whatever rust was built as" but in SB2 rust is accelerated and
# would produce x86 so this is how it knows differently. Not needed
# for native x86 builds
export SB2_RUST_TARGET_TRIPLE=%{sb2_target}
export RUST_HOST_TARGET=%{sb2_target}
export RUST_TARGET=%{sb2_target}
export TARGET=%{sb2_target}
export HOST=%{sb2_target}

export CFLAGS="-O2 -g -pipe -Wall -Wp,-D_FORTIFY_SOURCE=2 -fexceptions -fstack-protector --param=ssp-buffer-size=4 -Wformat -Wformat-security -fmessage-length=0"
export CXXFLAGS=$CFLAGS

%ifnarch %ix86
# This should be define...
export CROSS_COMPILE=%{sb2_target}

# This avoids a malloc hang in sb2 gated calls to execvp/dup2/chdir
# during fork/exec. It has no effect outside sb2 so doesn't hurt
# native builds.
#export SB2_RUST_EXECVP_SHIM="/usr/bin/env LD_PRELOAD=/usr/lib/libsb2/libsb2.so.1 /usr/bin/env"
#export SB2_RUST_USE_REAL_EXECVP=Yes
#export SB2_RUST_USE_REAL_FN=Yes

export HOST_CC=host-cc
export HOST_CXX=host-cxx
export CC_i686_unknown_linux_gnu=$HOST_CC
export CXX_i686_unknown_linux_gnu=$HOST_CXX
%endif

%meson \
  -Ddocs=disabled \
  -Dintrospection=enabled \
  -Dvala=enabled \
  -Davif=disabled \
  -Dpixbuf=enabled \
  -Dpixbuf-loader=enabled \
  -Dtests=false \
  -Dc_link_args="-ldl" \
  -Dtriplet=$SB2_RUST_TARGET_TRIPLE \
  %{nil}

%meson_build

%install
%ifarch %arm32
%global sb2_target armv7-unknown-linux-gnueabihf
%endif
%ifarch %arm64
%global sb2_target aarch64-unknown-linux-gnu
%endif
%ifarch %ix86
%global sb2_target i686-unknown-linux-gnu
%endif

# https://git.sailfishos.org/mer-core/gecko-dev/blob/master/rpm/xulrunner-qt5.spec#L224
# When cross-compiling under SB2 rust needs to know what arch to emit
# when nothing is specified on the command line. That usually defaults
# to "whatever rust was built as" but in SB2 rust is accelerated and
# would produce x86 so this is how it knows differently. Not needed
# for native x86 builds
export SB2_RUST_TARGET_TRIPLE=%{sb2_target}
export RUST_HOST_TARGET=%{sb2_target}
export RUST_TARGET=%{sb2_target}
export TARGET=%{sb2_target}
export HOST=%{sb2_target}

export CFLAGS="-O2 -g -pipe -Wall -Wp,-D_FORTIFY_SOURCE=2 -fexceptions -fstack-protector --param=ssp-buffer-size=4 -Wformat -Wformat-security -fmessage-length=0"
export CXXFLAGS=$CFLAGS

%meson_install

find $RPM_BUILD_ROOT -name '*.la' -exec rm -f {} ';'

rm -f ${TARGET}/%{_libdir}/mozilla/
rm -f ${TARGET}{_sysconfdir}/gtk-2.0/gdk-pixbuf.loaders
rm -f ${TARGET}%{_datadir}/pixmaps/svg-viewer.svg

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%files
%doc AUTHORS NEWS
%license COPYING.LIB
%{_libdir}/librsvg-2.so.*
%{_libdir}/gdk-pixbuf-2.0/*/loaders/libpixbufloader_svg.so
%{_libdir}/girepository-1.0/*
%dir %{_datadir}/thumbnailers
%{_datadir}/thumbnailers/librsvg.thumbnailer

%files devel
%{_libdir}/librsvg-2.so
%{_includedir}/librsvg-2.0
%{_libdir}/pkgconfig/librsvg-2.0.pc
%{_datadir}/gir-1.0/*
%dir %{_datadir}/vala
%dir %{_datadir}/vala/vapi
%{_datadir}/vala/vapi/librsvg-2.0.vapi
%{_datadir}/vala/vapi/librsvg-2.0.deps

%files tools
%{_bindir}/rsvg-convert
