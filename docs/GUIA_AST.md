# Guía didáctica: baxar ya instalar ISOs oficiales de Windows

Esta guía ye pa daquién que nunca usó un descargador pela terminal. Llei primero l'[avisu llegal](../README.md#aviso-legal): les ISOs son de Microsoft; equí namás les pidimos.

## 1. Idees básiques

- **ISO**: un ficheru que contién una copia exacta d'un discu d'instalación. Acaba en `.iso`.
- **Edición de veceru**: Windows 11/10 Home, Pro, Education… La ISO ye multi-edición: escueyes la edición al instalalu y actívala con una clave.
- **ISO d'evaluación**: versión de prueba oficial (Windows Server, Enterprise, IoT). Caduca: 180 díes nos servidores, 90 díes nos veceros. Nun sirve pa sustituyir una llicencia de producción.
- **x64 / ARM64**: tipu de procesador. Un PC normal con Intel/AMD usa `x64`. Un preséu con Snapdragon usa `ARM64`.
- **SHA256**: una «buelta dixital» del ficheru. Si coincide cola que publica Microsoft, la descarga ta entera.

## 2. Preparación

### En Linux

```bash
# Pa grabar DVDs (opcional)
sudo apt install xorriso        # Debian/Ubuntu/Mint
sudo dnf install xorriso        # Fedora/RHEL

# Comprobar les ferramientes
command -v python3
command -v lsblk
```

### En Windows

1. Instala Python 3.10 o superior dende https://www.python.org/downloads/.
2. Abre'l «Símbolu del sistema» o PowerShell.
3. Nun fa falta instalar paquetes extra.

### En macOS

Instala Python 3 con Homebrew (`brew install python`). Pa los pendrives usa balenaEtcher.

## 3. Instalar el script

**Opción A: paquete publicáu**

```bash
sudo apt install ./microsoft-iso-downloader_1.0.0_all.deb   # Debian/Ubuntu
sudo rpm -i microsoft-iso-downloader-1.0.0-1.noarch.rpm    # Fedora/RHEL
```

**Opción B: ZIP**

```bash
unzip microsoft-iso-downloader-1.0.0.zip
cd microsoft-iso-downloader-1.0.0
```

**Opción C: clonar el repositoriu**

```bash
git clone https://github.com/BENDER35/microsoft-iso-downloader.git
cd microsoft-iso-downloader
```

Comprueba que funciona:

```bash
python3 microsoft_iso_downloader.py --version
```

## 4. Ver qué se pue baxar

```bash
python3 microsoft_iso_downloader.py --list
python3 microsoft_iso_downloader.py --list --ui-lang en
```

Vas ver una llista asina:

```
win11-x64                38 idiomes  Windows 11 26H2 (x64)
win11-arm64              38 idiomes  Windows 11 26H2 (ARM64)
server2025-eval           8 variantes  Windows Server 2025 (evaluación)
w11-iot-ltsc-eval         2 variantes  Windows 11 IoT Enterprise LTSC (evaluación)
```

El númberu de cada familia d'evaluación indica les combinaciones d'idioma y arquitectura.

## 5. Descarga interactiva (la meyor la primer vegada)

```bash
python3 microsoft_iso_downloader.py
```

Pasu a pasu:

1. Aparez un menú numberáu. Escribi, por exemplu, `2` pa Windows 11 ARM64 y pulsa Intro.
2. Escueyi l'idioma de la ISO escribiendo'l so númberu. Escribi `T` si quies tolos idiomes.
3. Indica'l directoriu onde guardar la ISO (pulsa Intro pa aceptar el valor por defectu).
4. Vas ver el progresu: tamañu baxáu, tamañu total, porcentaxe y velocidá.
5. Si Microsoft publica la buelta SHA256 d'esa ISO, el script compárala al acabar y escribe `SHA256: OK`.
6. Al acabar pregúntate si quies grabar nun DVD, copiar a un USB o namás baxar.

### Exemplu non interactivu

```bash
python3 microsoft_iso_downloader.py \
  --download win11-x64 \
  --language Spanish \
  --output ~/Descargues/ISO
```

`--language` acepta'l nome de Microsoft (`Spanish`, `English`, `German`) o'l nome llocalizáu (`Español`, `Deutsch`).

### Baxar toes les ISOs

```bash
python3 microsoft_iso_downloader.py --download win11-x64 --all-languages
python3 microsoft_iso_downloader.py --download eval:server2022-eval
```

El primeru baxa les 38 ISOs de Windows 11 x64 (más de 300 GB). El segundu baxa toles variantes de la familia indicada. Ten espaciu abondo.

## 6. Comprobar la descarga

```bash
# Buelta SHA256 col propiu script
python3 microsoft_iso_downloader.py --hash isos/win11-x64_Spanish.iso

# En Linux tamién pu usar
sha256sum isos/win11-x64_Spanish.iso

# En Windows (PowerShell)
Get-FileHash C:\Descargues\Win11_25H2_Spanish_x64.iso -Algorithm SHA256
```

Compara'l resultáu cola tabla «Hash values for the ISO files for Each Language» de la páxina oficial de Windows 11.

## 7. Grabar la ISO

### 7.1 Copiar a un pendrive USB en Linux

Escueyi `u` dempués de la descarga. El script:

1. Amuesa los discos atopaos con `lsblk`.
2. Píde-y el preséu exactu, por exemplu `/dev/sdb`.
3. Refuga particiones como `/dev/sdb1` y rutes que nun esistan.
4. Píde-y confirmar escribiendo `s`.
5. Desmonta les particiones y executa `dd` con `status=progress`.

**Atención:** too lo que hubiera en `/dev/sdb` va borrase ensin copia de seguridá. Comprueba dos veces el nome del preséu. Si tienes duldes, cancela con `n` y usa balenaEtcher, que tien interfaz gráfica.

### 7.2 Grabar un DVD en Linux

Escueyi `d`. Faen falta `xorriso` o `wodim` y un grabador. El preséu por defectu ye `/dev/sr0` y el comandu:

```bash
xorriso -as cdrecord -v -eject dev=/dev/sr0 imaxe.iso
```

Usa un DVD virxe (DVD-R o DVD+R de 4,7 GB; les ISOs de servidor son más grandes y precisen DVD de doble capa o USB).

### 7.3 En Windows y macOS

El script nun graba n'esos sistemes. Usa:

- [Rufus](https://rufus.ie/) → escueyi la ISO, el pendrive y «Iniciar».
- [balenaEtcher](https://www.balena.io/etcher/) → escueyi imaxe, destín y «Flash!».

## 8. Arrancar ya instalar

1. Inserta'l DVD o'l pendrive y reinicia.
2. Pulsa la tecla d'arranque (F12, F11, Esc… según el fabricante) y escueyi'l preséu.
3. Si pide contraseña de BitLocker, usa la clave de recuperación de la tu cuenta Microsoft.
4. Na pantalla d'instalación escueyi idioma, edición y partición.
5. Al acabar, activa Windows con una llicencia válida en «Configuración → Activación».

Nes ISOs d'evaluación el periodu de prueba empieza na instalación (180 díes nos servidores, 90 díes n'Enterprise/IoT).

## 9. Problemes habituales

| Síntoma | Solución |
|---|---|
| «Microsoft refugo la petición automatizada» | Cambia de rede, desactiva VPN/proxy o espera unes hores. Ye la proteición anti-abusu de Microsoft, nun ye un fallu del script. |
| «Nun hai descarga nel idioma X» | Esa combinación nun esiste; usa `--list`. |
| La descarga córtase | Repite'l mesmu comandu: sigue dende'l postrer byte. |
| «Tamañu incorreutu» | Borra'l ficheru incompletu y baxa de nuevu. |
| `dd: permission denied` | Usa `sudo` o arregla los permisos del preséu. |
| Nun apaez `/dev/sr0` | Comprueba que'l grabador ta conectáu y que'l módulu `sr` ta cargáu. |

## 10. Llimpieza

Les llistes d'idiomes y evaluaciones guárdense en `~/.cache/microsoft-iso-downloader/` mientres 6 hores. Pues borrar esa carpeta (o usar `--refresh`) pa forzar una consulta nueva a Microsoft.

---

¿Quieres lleer lo mesmo n'otros idiomes? [Español](GUIA_ES.md) · [English](GUIDE_EN.md)
