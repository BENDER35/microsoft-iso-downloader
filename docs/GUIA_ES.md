# Guía didáctica: descargar e instalar ISOs oficiales de Windows

Esta guía está pensada para alguien que nunca ha usado un descargador por terminal. Lee primero el **[aviso legal](../README.md#aviso-legal)**: las ISO son de Microsoft, aquí solo las pedimos.

## 1. Conceptos básicos

- **ISO**: un archivo que contiene una copia exacta de un disco de instalación. Termina en `.iso`.
- **Edición de cliente**: Windows 11/10 Home, Pro, Education… La ISO es multi-edición: se elige la edición al instalar y se activa con una clave.
- **ISO de evaluación**: versión de prueba oficial (Windows Server, Enterprise, IoT). Caduca: 180 días en servidores, 90 días en cliente. No sirve para sustituir una licencia de producción.
- **x64 / ARM64**: tipo de procesador. Un PC normal con Intel/AMD usa `x64`. Un dispositivo con Snapdragon usa `ARM64`.
- **SHA256**: una «huella digital» del archivo. Si coincide con la que publica Microsoft, la descarga es íntegra.

## 2. Preparación

### En Linux

```bash
# Para grabar DVDs (opcional)
sudo apt install xorriso        # Debian/Ubuntu/Mint
sudo dnf install xorriso        # Fedora/RHEL

# Comprobar herramientas
command -v python3
command -v lsblk
```

### En Windows

1. Instala Python 3.10 o superior desde https://www.python.org/downloads/.
2. Abre «Símbolo del sistema» o PowerShell.
3. No hace falta instalar paquetes adicionales.

### En macOS

Python 3 viene con Homebrew (`brew install python`). La grabación se hará con balenaEtcher.

## 3. Instalar el script

**Opción A: paquete publicado**

```bash
sudo apt install ./microsoft-iso-downloader_1.0.0_all.deb   # Debian/Ubuntu
sudo rpm -i microsoft-iso-downloader-1.0.0-1.noarch.rpm    # Fedora/RHEL
```

**Opción B: ZIP**

```bash
unzip microsoft-iso-downloader-1.0.0.zip
cd microsoft-iso-downloader-1.0.0
```

**Opción C: clonar el repositorio**

```bash
git clone https://github.com/BENDER35/microsoft-iso-downloader.git
cd microsoft-iso-downloader
```

Comprueba que funciona:

```bash
python3 microsoft_iso_downloader.py --version
```

## 4. Ver qué se puede descargar

```bash
python3 microsoft_iso_downloader.py --list
python3 microsoft_iso_downloader.py --list --ui-lang en
```

Verás una lista como esta:

```
win11-x64                38 idiomas  Windows 11 26H2 (x64)
win11-arm64              38 idiomas  Windows 11 26H2 (ARM64)
server2025-eval           8 variantes  Windows Server 2025 (evaluación)
w11-iot-ltsc-eval         2 variantes  Windows 11 IoT Enterprise LTSC (evaluación)
```

El número entre paréntesis de cada familia de evaluación indica las combinaciones de idioma y arquitectura.

## 5. Descarga interactiva (recomendada la primera vez)

```bash
python3 microsoft_iso_downloader.py
```

Paso a paso:

1. Aparece un menú numerado. Escribe, por ejemplo, `2` para Windows 11 ARM64 y pulsa Enter.
2. Elige el idioma escribiendo su número. Escribe `T` si quieres todos.
3. Indica el directorio donde guardar la ISO (pulsa Enter para aceptar el valor por defecto).
4. Verás el progreso: tamaño ya bajado, tamaño total, porcentaje y velocidad.
5. Si Microsoft publica la huella SHA256 de esa ISO, el script la compara al terminar e imprime `SHA256: OK`.
6. Al terminar te preguntará si quieres grabar en DVD, copiar a USB o solo descargar.

### Ejemplo no interactivo

```bash
python3 microsoft_iso_downloader.py \
  --download win11-x64 \
  --language Spanish \
  --output ~/Descargas/ISO
```

`--language` acepta el nombre que usa Microsoft (`Spanish`, `English`, `German`) o el nombre localizado (`Español`, `Deutsch`).

### Descargar todas las ISOs

```bash
python3 microsoft_iso_downloader.py --download win11-x64 --all-languages
python3 microsoft_iso_downloader.py --download eval:server2022-eval
```

El primero baja las 38 ISOs de Windows 11 x64 (más de 300 GB). El segundo baja todas las variantes de la familia indicada. Ten espacio suficiente.

## 6. Comprobar la descarga

```bash
# Huella SHA256 con el propio script
python3 microsoft_iso_downloader.py --hash isos/win11-x64_Spanish.iso

# En Linux también puedes usar
sha256sum isos/win11-x64_Spanish.iso

# En Windows (PowerShell)
Get-FileHash C:\Descargas\Win11_25H2_Spanish_x64.iso -Algorithm SHA256
```

Compara el resultado con la tabla «Hash values for the ISO files for Each Language» de la página oficial de Windows 11.

## 7. Grabar la ISO

### 7.1 Copiar a un pendrive USB en Linux

En el menú posterior a la descarga elige `u`. El script:

1. Muestra los discos detectados con `lsblk`.
2. Te pide el dispositivo exacto, por ejemplo `/dev/sdb`.
3. Rechaza particiones como `/dev/sdb1` y rutas que no existan.
4. Te pide confirmar escribiendo `s`.
5. Desmonta las particiones y ejecuta `dd` con `status=progress`.

**Advertencia:** todo lo que contuviera `/dev/sdb` se borrará sin copia de seguridad. Comprueba dos veces el nombre del dispositivo. Si tienes dudas, cancela con `n` y usa balenaEtcher, que muestra una interfaz gráfica.

### 7.2 Grabar un DVD en Linux

Elige `d`. Necesitas `xorriso` o `wodim` y un grabador. El script usará por defecto `/dev/sr0` y ejecutará:

```bash
xorriso -as cdrecord -v -eject dev=/dev/sr0 imagen.iso
```

Introduce un DVD virgen (DVD-R o DVD+R de 4,7 GB; las ISO de servidor superan esa capacidad y necesitan DVD de doble capa o USB).

### 7.3 En Windows y macOS

El script no graba en estos sistemas. Usa:

- [Rufus](https://rufus.ie/) → selecciona la ISO, el pendrive y «Iniciar».
- [balenaEtcher](https://www.balena.io/etcher/) → selecciona imagen, destino y «Flash!».

## 8. Arranque e instalación

1. Inserta el DVD o el pendrive y reinicia.
2. Pulsa la tecla de arranque (F12, F11, Esc… según fabricante) y elige el dispositivo.
3. Si te pide contraseña de BitLocker, usa la clave de recuperación de tu cuenta Microsoft.
4. En la pantalla de instalación elige idioma, edición y partición.
5. Al terminar, activa Windows con una licencia válida desde «Configuración → Activación».

En las ISO de evaluación, el periodo de prueba empieza en la instalación (servidores: 180 días; Enterprise/IoT: 90 días).

## 9. Problemas habituales

| Síntoma | Solución |
|---|---|
| «Microsoft rechazó la petición automatizada» | Cambia de red, desactiva VPN/proxy o espera unas horas. Es el anti-abuso de Microsoft, no un fallo del script. |
| «No download in the X language available» | Esa combinación no existe; consulta `--list`. |
| La descarga se corta | Vuelve a ejecutar el mismo comando: continúa desde el último byte. |
| «Tamaño incorrecto» | Borra el archivo incompleto y descárgalo de nuevo. |
| `dd: permission denied` | Ejecuta con `sudo` o asegúrate de tener permisos sobre el dispositivo. |
| No aparece `/dev/sr0` | Comprueba que el grabador está conectado y que el módulo `sr` está cargado. |

## 10. Limpieza

Las listas de idiomas y evaluaciones se guardan en `~/.cache/microsoft-iso-downloader/` durante 6 horas. Puedes borrar esa carpeta (o usar `--refresh`) para forzar una consulta nueva a Microsoft.

---

¿Quieres leer lo mismo en otros idiomas? [English](GUIDE_EN.md) · [Asturianu](GUIA_AST.md)
