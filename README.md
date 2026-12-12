# Mirror Status
- GitHub: https://github.com/BENDER35/sc_desc_winis
- GitLab: https://gitlab.com/BENDER_5000/sc_desc_winis

This project is mirrored between GitHub and GitLab for backup and accessibility.


[![CI](https://github.com/BENDER35/microsoft-iso-downloader/actions/workflows/ci.yml/badge.svg)](https://github.com/BENDER35/microsoft-iso-downloader/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/BENDER35/microsoft-iso-downloader)](https://github.com/BENDER35/microsoft-iso-downloader/releases)
[![Mirror en GitLab](https://img.shields.io/badge/mirror-GitLab-orange)](https://gitlab.com/BENDER_5000/microsoft-iso-downloader)

Script en Python 3 (sin dependencias externas) que descarga **todas las imágenes ISO de Windows que Microsoft ofrece públicamente**, incluidas las ISO de evaluación, y al terminar pregunta si quieres grabarlas en un DVD o copiarlas a un pendrive USB.

> **Aviso legal.** Este proyecto no distribuye imágenes de Windows ni claves de producto. Todas las descargas se solicitan directamente a los servidores oficiales de Microsoft (`microsoft.com`, `go.microsoft.com` y `download.prss.microsoft.com`). Las ISO de evaluación están sujetas a los términos del [Microsoft Evaluation Center](https://www.microsoft.com/en-us/evalcenter/) (180 días para servidores, 90 días para evaluaciones de cliente). Necesitas una licencia válida para usar Windows en producción. Tú eres responsable de cumplir los términos de Microsoft.

## Características

- **Catálogo completo y dinámico**:
  - Windows 11 26H2 x64 y ARM64, Windows 10 22H2 x64.
  - Ediciones China Only y compilaciones Insider que Microsoft sirve actualmente.
  - Compilaciones anteriores (Windows 11 25H2) aún disponibles.
  - Windows Server 2025/2022/2019/2016/2012 R2 (evaluación), Hyper-V Server 2019.
  - Windows 11 Enterprise y Enterprise LTSC (evaluación, 11 idiomas).
  - Windows 11 IoT Enterprise LTSC (evaluación, x64 y ARM64).
  - Todos los idiomas publicados por Microsoft (38 en las ISO de cliente).
- Obtención de enlaces **en el momento de la descarga** (los enlaces de Microsoft caducan a las 24 h).
- **Reanudación** de descargas parciales (`Range`), reintentos y barra de progreso.
- **Verificación SHA256** con la tabla oficial que Microsoft publica en sus páginas de ISO.
- Pregunta interactiva para **grabar en DVD** (`xorriso`/`wodim`) o **copiar a USB** (`dd`), siempre con confirmación explícita.
- Interfaz en **español, inglés y asturianu (bable)**.
- Caché local de 6 horas para no saturar los servidores de Microsoft al listar.

## Instalación

### Paquetes publicados

Descarga el `.zip`, `.deb` o `.rpm` de la [última release](https://github.com/BENDER35/microsoft-iso-downloader/releases).

```bash
# Debian / Ubuntu / Linux Mint
sudo apt install ./microsoft-iso-downloader_1.0.0_all.deb

# Fedora / RHEL / openSUSE
sudo rpm -i microsoft-iso-downloader-1.0.0-1.noarch.rpm

# Cualquier sistema con Python 3.8+
unzip microsoft-iso-downloader-1.0.0.zip
cd microsoft-iso-downloader-1.0.0
python3 microsoft_iso_downloader.py --help
```

### Desde el código

```bash
git clone https://github.com/BENDER35/microsoft-iso-downloader.git
cd microsoft-iso-downloader
python3 microsoft_iso_downloader.py --list
```

No hay que instalar `requests` ni otros módulos: solo la biblioteca estándar de Python. Para grabar en DVD/USB necesitas `xorriso` o `wodim`, y `dd` respectivamente (ya incluidos en la mayoría de distribuciones Linux).

## Uso

```bash
# Menú interactivo (elige edición, idioma y si quieres grabar)
python3 microsoft_iso_downloader.py

# Ver todas las ediciones e idiomas disponibles
python3 microsoft_iso_downloader.py --list

# Comprobar enlaces sin descargar nada (útil para verificar el mirror del script)
python3 microsoft_iso_downloader.py --check win11-x64
python3 microsoft_iso_downloader.py --check server2025-eval

# Descarga no interactiva de una ISO concreta
python3 microsoft_iso_downloader.py --download win11-x64 --language Spanish --output ~/Descargas/ISO

# Todos los idiomas de Windows 11 ARM64
python3 microsoft_iso_downloader.py --download win11-arm64 --all-languages --output ~/ISO

# Todas las ISO de evaluación de una familia
python3 microsoft_iso_downloader.py --download eval:w11-enterprise-eval --language es-es

# Interfaz en inglés o asturianu, y verificación de una ISO ya descargada
python3 microsoft_iso_downloader.py --ui-lang en --list
python3 microsoft_iso_downloader.py --ui-lang ast --hash isos/win11-x64_Spanish.iso
```

Si se interrumpe una descarga, vuelve a ejecutar el mismo comando: el script continuará desde el último byte y comprobará el tamaño final.

### Grabación

Después de cada descarga, en modo interactivo aparece:

```
¿Quieres grabar la ISO en un DVD o copiarla a un pendrive USB?
  [d] Grabar en DVD   [u] Copiar a pendrive USB   [n] No, solo descargar
```

- **DVD**: usa `xorriso -as cdrecord` (o `wodim` como alternativa). Te pedirá el dispositivo, normalmente `/dev/sr0`, y una confirmación.
- **USB**: muestra `lsblk`, te pide escribir **exactamente** el disco (por ejemplo `/dev/sdb`), rechaza particiones y te pide una segunda confirmación antes de ejecutar `dd`. **Esto borra todo el contenido del pendrive.**
- En Windows/macOS el script solo descarga; para grabar usa [Rufus](https://rufus.ie/) o [balenaEtcher](https://www.balena.io/etcher/).

## Fuentes oficiales

| Producto | Página de Microsoft |
|---|---|
| Windows 11 ISO x64 | https://www.microsoft.com/software-download/windows11 |
| Windows 11 ISO ARM64 | https://www.microsoft.com/software-download/windows11arm64 |
| Windows 10 ISO | https://www.microsoft.com/en-us/software-download/windows10ISO |
| Windows Server 2025 (eval) | https://www.microsoft.com/en-us/evalcenter/download-windows-server-2025 |
| Windows Server 2022 (eval) | https://www.microsoft.com/en-us/evalcenter/download-windows-server-2022 |
| Windows Server 2019 (eval) | https://www.microsoft.com/en-us/evalcenter/download-windows-server-2019 |
| Windows Server 2016 (eval) | https://www.microsoft.com/en-us/evalcenter/download-windows-server-2016 |
| Windows Server 2012 R2 (eval) | https://www.microsoft.com/en-us/evalcenter/download-windows-server-2012-r2 |
| Hyper-V Server 2019 | https://www.microsoft.com/en-us/evalcenter/download-hyper-v-server-2019 |
| Windows 11 Enterprise (eval) | https://www.microsoft.com/en-us/evalcenter/download-windows-11-enterprise |
| Windows 11 IoT Enterprise LTSC (eval) | https://www.microsoft.com/en-us/evalcenter/download-windows-11-iot-enterprise-ltsc-eval |

Las ISO de cliente se obtienen del mismo endpoint que usa la página web de Microsoft (`software-download-connector/api/`), con una sesión válida. Las de evaluación se descubren en tiempo real desde los `go.microsoft.com/fwlink` publicados en el Evaluation Center; nunca guardamos las URL finales del CDN porque cambian con cada compilación.

## Repositorios y publicación

- **Origen (GitHub):** https://github.com/BENDER35/microsoft-iso-downloader
- **Mirror automático (GitLab):** https://gitlab.com/BENDER_5000/microsoft-iso-downloader
- El mirror se sincroniza automáticamente con `.github/workflows/mirror-to-gitlab.yml` en cada `push` a GitHub (usa los secretos `GITLAB_TOKEN` y `GITLAB_REPO`). GitLab es de solo lectura: no commits directos allí.
- La sincronización se verifica con `bash scripts/verify_mirror.sh` y con el trabajo `verify-mirror` de `.gitlab-ci.yml`, que compara los SHA de ambos repositorios.
- Cada release incluye: ZIP con el código y las guías, paquete `.deb` (arquitectura `all`) y paquete `.rpm` (noarch).

## Guías didácticas

- [Guía en español](docs/GUIA_ES.md)
- [English guide](docs/GUIDE_EN.md)
- [Guía en asturianu/bable](docs/GUIA_AST.md)

## Solución de problemas

- **«Microsoft rechazó la petición automatizada»**: el servicio anti-abuso de Microsoft puede bloquear IP de VPN, proxies o centros de datos. Prueba desde otra red, sin VPN, o más tarde. El script no intenta eludir esa protección.
- **«no download in X language»**: esa ISO no se publica en ese idioma; usa `--list` para ver los disponibles.
- **Descarga lenta o cortada**: repite el comando; se reanuda automáticamente. Si el enlace firmado caducó (24 h), el script genera uno nuevo.
- **«SHA256 no coincide»**: borra el archivo y vuelve a descargar. No uses una ISO dañada.
- **DVD/USB**: revisa que el dispositivo sea correcto; un error aquí puede destruir datos de otro disco.

## Desarrollo

```bash
python3 -m unittest discover -s tests -v     # pruebas sin red
bash tests/smoke_online.sh                   # comprobación opcional contra Microsoft
bash packaging/build_release.sh 1.0.0        # genera ZIP, DEB y RPM en dist/
```

## Licencia

Código bajo [MIT](LICENSE). Las imágenes ISO descargadas son propiedad de Microsoft y se rigen por sus propias licencias; este proyecto no concede ningún derecho sobre ellas.

## Uso en Windows

- **WSL2 (recomendado):** `wsl --install`, después abre Ubuntu y ejecuta los scripts `.sh` como en Linux.
- **PowerShell nativo:** los scripts de espejo tienen versión `.ps1` en `scripts/`:

```powershell
$env:GITLAB_TOKEN = "tu-token-de-gitlab"
.\scripts\mirror-to-gitlab.ps1
$env:GH_TOKEN = "tu-token-de-github"
.\scripts\mirror-to-github.ps1
```

- Si el script principal solo existe en Bash, ejecútalo desde WSL o Git Bash.


## Uso en Android

- **Termux (recomendado):** instala Termux desde F-Droid y ejecuta `pkg update && pkg install git openssh`; después clona el repositorio con `git clone <url>`.
- **Scripts de espejo para Termux:** están en `scripts/` con el sufijo `.termux.sh`:

```bash
export GITLAB_TOKEN="tu-token-de-gitlab"
./scripts/mirror-to-gitlab.termux.sh
export GH_TOKEN="tu-token-de-github"
./scripts/mirror-to-github.termux.sh
```

- Los scripts `.sh` originales también funcionan en Termux. Si alguna herramienta requiere escritorio, usa `proot-distro install ubuntu`.


## Versión Windows (.NET)

El espejo también está implementado en C#/.NET 10 en `dotnet/MirrorNet`:

```powershell
cd dotnet\MirrorNet
dotnet publish -c Release -r win-x64 --self-contained false
$env:GITLAB_TOKEN = "tu-token-de-gitlab"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=gitlab
$env:GH_TOKEN = "tu-token-de-github"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=github
```

Los repositorios de destino ya vienen configurados en `mirror.json`; también puedes indicarlos con `--repo=owner/name.git`.

<!-- PLATAFORMAS:INICIO -->
## Plataformas: Windows · Android (APK) · Termux y espejo GitHub <-> GitLab

| Plataforma | Versión en este repo | Uso |
|---|---|---|
| Linux | Programa principal del repo (`microsoft_iso_downloader.py`) | Ejecuta el programa como indica el README principal |
| Windows | `windows/microsoft-iso-downloader.cmd` / `windows/microsoft-iso-downloader.ps1` | `powershell -ExecutionPolicy Bypass -File windows\microsoft-iso-downloader.ps1 --list` · `windows\microsoft-iso-downloader.cmd` |
| Android (APK) | `android/microsoft-iso-downloader.apk` (WebView + puente a Termux) | Instala el APK y pulsa «Ejecutar en Termux» (requiere Termux de F-Droid) |
| Termux | `termux/microsoft-iso-downloader.sh` | `bash termux/microsoft-iso-downloader.sh --install` · `bash termux/microsoft-iso-downloader.sh --list` · `bash termux/microsoft-iso-downloader.sh --run 1` |

- **Espejo bidireccional automático:** GitHub: https://github.com/BENDER35/microsoft-iso-downloader · GitLab: https://gitlab.com/BENDER_5000/microsoft-iso-downloader
- GitLab → GitHub: *push mirror* nativo de GitLab (Settings → Repository → Mirroring) + respaldo `mirror-pull-gitlab.yml`.
- GitHub → GitLab: workflow `mirror-to-gitlab.yml` + `scripts/mirror.sh --to gitlab` (sin `--force`; si diverge, avisa).
- Verificar sin escribir: `bash scripts/mirror.sh --to gitlab --verify` y `bash scripts/mirror.sh --to github --verify`.
- Detalle completo y comandos de compilación: [`PLATAFORMAS.md`](PLATAFORMAS.md).
<!-- PLATAFORMAS:FIN -->
