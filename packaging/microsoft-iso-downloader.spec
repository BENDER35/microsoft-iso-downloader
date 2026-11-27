Name:           microsoft-iso-downloader
Version:        %{_version}
Release:        1%{?dist}
Summary:        Official Windows ISO downloader from Microsoft servers
License:        MIT
URL:            https://github.com/BENDER35/microsoft-iso-downloader
BuildArch:      noarch
Requires:       python3 >= 3.8

%description
Python 3 script that lists and downloads all Windows ISO images publicly
offered by Microsoft, including evaluation editions. It can optionally burn
the image to a DVD or copy it to a USB drive, and supports Spanish, English
and Asturian interfaces. No product keys or images are distributed.

%install
mkdir -p %{buildroot}%{_bindir}
mkdir -p %{buildroot}%{_datadir}/doc/%{name}
install -m 0755 %{_sourcedir}/microsoft_iso_downloader.py \
        %{buildroot}%{_bindir}/%{name}
install -m 0644 %{_sourcedir}/README.md \
        %{buildroot}%{_datadir}/doc/%{name}/README.md
install -m 0644 %{_sourcedir}/LICENSE \
        %{buildroot}%{_datadir}/doc/%{name}/LICENSE
install -m 0644 %{_sourcedir}/GUIA_ES.md \
        %{buildroot}%{_datadir}/doc/%{name}/GUIA_ES.md
install -m 0644 %{_sourcedir}/GUIDE_EN.md \
        %{buildroot}%{_datadir}/doc/%{name}/GUIDE_EN.md
install -m 0644 %{_sourcedir}/GUIA_AST.md \
        %{buildroot}%{_datadir}/doc/%{name}/GUIA_AST.md

%files
%{_bindir}/%{name}
%dir %{_datadir}/doc/%{name}
%{_datadir}/doc/%{name}/README.md
%{_datadir}/doc/%{name}/LICENSE
%{_datadir}/doc/%{name}/GUIA_ES.md
%{_datadir}/doc/%{name}/GUIDE_EN.md
%{_datadir}/doc/%{name}/GUIA_AST.md

%changelog
* Sat Nov 28 2026 BENDER35 <grandrodri3@gmail.com> - %{_version}-1
- Initial release: full official Windows ISO catalogue, multi-language guides.
