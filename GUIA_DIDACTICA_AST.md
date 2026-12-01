# Guía didáctica: Descargador oficial de ISOs de Windows

[Español](README.md) · [English](README_EN.md) · [Bable/Asturianu](README_AST.md) · [Guía ES](GUIA_DIDACTICA.md) · [Guía EN](GUIA_DIDACTICA_EN.md) · [Guía AST](GUIA_DIDACTICA_AST.md)

## Oxetivu

Aprender a usar `microsoft_iso_downloader.py` pasu a pasu, entender cada opción y comprobar el resultáu.

## Antes d’empezar

script en Python 3 (sin dependencias externas) que baxada todas les imágenes ISO de Windows que Microsoft ofrece públicamente, incluidas les ISO de evaluación, y al terminar pregunta si quieres grabarlas en un DVD o copiarlas a un pendrive USB.

## Pasu 1. Preparar l’entornu

```bash
git clone https://github.com/BENDER35/microsoft-iso-downloader.git
cd microsoft-iso-downloader
chmod +x microsoft_iso_downloader.py
```

## Pasu 2. Probar de forma segura

Executa primero l’ayuda o’l modo simulación (si esiste) y llee la salida:

```bash
./microsoft_iso_downloader.py --help
```

## Pasu 3. Executar un casu real

```bash
sudo apt install ./microsoft-iso-downloader_1.0.0_all.deb
sudo rpm -i microsoft-iso-downloader-1.0.0-1.noarch.rpm
unzip microsoft-iso-downloader-1.0.0.zip
cd microsoft-iso-downloader-1.0.0
python3 microsoft_iso_downloader.py --help
git clone https://github.com/BENDER35/microsoft-iso-downloader.git
```

## Pasu 4. Comprobar

- Mira los ficheros xeneraos y la salida de terminal.
- Usa `git status` pa confirmar que nun hai cambeos inesperaos.
- Si da fallu, vuelve executar con `--help` y revisa los requisitos.

## Exercicios

1. Executa el script con cada opción principal y anota les diferencies.
2. Cambia un parámetru y esplica cómo cambia’l resultáu.
3. Restaura l’estáu inicial con `git checkout -- .`.

## Problemes habituales

| Síntoma | Aición |
|---|---|
| `Permission denied` | `chmod +x microsoft_iso_downloader.py` |
| Falta un módulu de Python | `python3 -m pip install <módulu>` |
| L’espeyu nun sincroniza | Comprueba los secretos `GITLAB_TOKEN` / `GH_TOKEN` |

## Glosariu

- **script**: ficheru con instrucciones pa automatizar una xera.
- **espeyu**: copia idéntica del repositoriu n’otra plataforma.
- **dry-run**: simulación que nun cambia nada.

Pa más contestu: Script en Python 3 (sin dependencias externas) que descarga todas las imágenes ISO de Windows que Microsoft ofrece públicamente, incluidas las ISO de evaluación, y al terminar pregunta si quieres grabarlas en un DVD o copiarlas a un pendrive USB..

## Apéndiz: Windows

1. Instala WSL2 con `wsl --install` y trabaya dende la distro Ubuntu.
2. Pa sincronizar espeyos dende PowerShell, define `GITLAB_TOKEN` o `GH_TOKEN` y executa’l `.ps1` correspondiente en `scripts/`.
3. Comprueba’l resultáu con `git status` y `git ls-remote` en dambes plataformes.


## Apéndiz: Android

1. Instala Termux dende F-Droid (non de Google Play) y executa `pkg update && pkg install git openssh`.
2. Clona’l repositoriu: `git clone <url> && cd <repo>`.
3. Pa sincronizar espeyos dende’l móvil, define `GITLAB_TOKEN` o `GH_TOKEN` y executa `scripts/mirror-to-gitlab.termux.sh` o `scripts/mirror-to-github.termux.sh`.
4. Comprueba con `git status`, `git ls-remote` y viendo los cambios na otra plataforma.


## Apéndiz: versión de Windows (.NET)

1. Instala’l SDK de .NET 10 y abre PowerShell en `dotnet/MirrorNet`.
2. Compila con `dotnet publish -c Release -r win-x64 --self-contained false`.
3. Define `GITLAB_TOKEN` o `GH_TOKEN` y executa `MirrorNet.exe --to=gitlab` o `--to=github`.
4. El programa comprueba cada códigu de salida de `git` y avisa si da fallu daqué.
