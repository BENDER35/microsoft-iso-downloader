# Beginner's guide: downloading and installing official Windows ISOs

This guide assumes you have never used a command-line downloader before. Please read the [legal notice](../README.md#aviso-legal) first: the ISOs belong to Microsoft; this tool only requests them.

## 1. Key concepts

- **ISO**: a file containing an exact copy of an installation disc. It ends in `.iso`.
- **Client edition**: Windows 11/10 Home, Pro, Education… The ISO is multi-edition: you pick the edition during setup and activate it with a product key.
- **Evaluation ISO**: an official trial (Windows Server, Enterprise, IoT). It expires: 180 days for servers, 90 days for client evaluations. It is not a replacement for a production licence.
- **x64 / ARM64**: processor type. A regular Intel/AMD PC uses `x64`; a Snapdragon device uses `ARM64`.
- **SHA256**: a digital fingerprint. If it matches the value published by Microsoft, your download is intact.

## 2. Preparation

### Linux

```bash
# For DVD burning (optional)
sudo apt install xorriso        # Debian/Ubuntu/Mint
sudo dnf install xorriso        # Fedora/RHEL

# Check the tools
command -v python3
command -v lsblk
```

### Windows

1. Install Python 3.10+ from https://www.python.org/downloads/.
2. Open Command Prompt or PowerShell.
3. No extra Python packages are needed.

### macOS

Install Python 3 with Homebrew (`brew install python`). Use balenaEtcher for writing USB drives.

## 3. Install the script

**Option A: published package**

```bash
sudo apt install ./microsoft-iso-downloader_1.0.0_all.deb   # Debian/Ubuntu
sudo rpm -i microsoft-iso-downloader-1.0.0-1.noarch.rpm    # Fedora/RHEL
```

**Option B: ZIP archive**

```bash
unzip microsoft-iso-downloader-1.0.0.zip
cd microsoft-iso-downloader-1.0.0
```

**Option C: clone the repository**

```bash
git clone https://github.com/BENDER35/microsoft-iso-downloader.git
cd microsoft-iso-downloader
```

Check that it runs:

```bash
python3 microsoft_iso_downloader.py --version
```

## 4. See what you can download

```bash
python3 microsoft_iso_downloader.py --list
python3 microsoft_iso_downloader.py --list --ui-lang es
```

Example output:

```
win11-x64                38 languages  Windows 11 26H2 (x64)
win11-arm64              38 languages  Windows 11 26H2 (ARM64)
server2025-eval           8 variants  Windows Server 2025 (evaluation)
w11-iot-ltsc-eval         2 variants  Windows 11 IoT Enterprise LTSC (evaluation)
```

For evaluation families the number is the count of language/architecture combinations.

## 5. Interactive download (best for the first run)

```bash
python3 microsoft_iso_downloader.py
```

Step by step:

1. A numbered menu appears. Type, for example, `2` for Windows 11 ARM64 and press Enter.
2. Choose the ISO language by number. Type `T` for all languages.
3. Enter the destination folder (press Enter to accept the default).
4. Watch the progress: bytes downloaded, total, percentage and speed.
5. When Microsoft publishes a SHA256 for that ISO, the script checks it and prints `SHA256: OK`.
6. When it finishes you are asked whether to burn a DVD, copy to USB, or only download.

### Non-interactive example

```bash
python3 microsoft_iso_downloader.py \
  --download win11-x64 \
  --language Spanish \
  --output ~/Downloads/ISO
```

`--language` accepts Microsoft's name (`Spanish`, `English`, `German`) or the localized name (`Español`, `Deutsch`).

### Downloading everything

```bash
python3 microsoft_iso_downloader.py --download win11-x64 --all-languages
python3 microsoft_iso_downloader.py --download eval:server2022-eval
```

The first command downloads all 38 Windows 11 x64 ISOs (over 300 GB). The second downloads every variant of the given family. Make sure you have enough disk space.

## 6. Verify the download

```bash
# With the script itself
python3 microsoft_iso_downloader.py --hash isos/win11-x64_Spanish.iso

# On Linux
sha256sum isos/win11-x64_Spanish.iso

# On Windows (PowerShell)
Get-FileHash C:\Downloads\Win11_25H2_Spanish_x64.iso -Algorithm SHA256
```

Compare the result with the "Hash values for the ISO files for Each Language" table on Microsoft's Windows 11 download page.

## 7. Write the ISO to media

### 7.1 USB drive on Linux

Choose `u` after the download. The script:

1. Lists disks with `lsblk`.
2. Asks for the exact device, e.g. `/dev/sdb`.
3. Rejects partitions such as `/dev/sdb1` and paths that do not exist.
4. Asks you to type `s` to confirm.
5. Unmounts partitions and runs `dd` with `status=progress`.

**Warning:** everything on `/dev/sdb` will be erased with no backup. Check the device name twice. If unsure, cancel with `n` and use balenaEtcher instead.

### 7.2 DVD on Linux

Choose `d`. You need `xorriso` or `wodim` and a recorder. The default device is `/dev/sr0` and the command is:

```bash
xorriso -as cdrecord -v -eject dev=/dev/sr0 image.iso
```

Use a blank DVD-R/DVD+R (4.7 GB). Server ISOs are larger and need a dual-layer DVD or a USB drive.

### 7.3 Windows and macOS

The script does not burn media there. Use:

- [Rufus](https://rufus.ie/) → select the ISO, the USB drive and "Start".
- [balenaEtcher](https://www.balena.io/etcher/) → select image, target and "Flash!".

## 8. Boot and install

1. Insert the DVD or USB drive and restart.
2. Press the boot key (F12, F11, Esc… depending on the manufacturer) and select the device.
3. If asked for a BitLocker password, use the recovery key from your Microsoft account.
4. Pick language, edition and partition in setup.
5. Activate Windows with a valid licence in "Settings → Activation".

Evaluation clocks start at installation (180 days for servers, 90 days for Enterprise/IoT).

## 9. Troubleshooting

| Symptom | Fix |
|---|---|
| "Microsoft rejected the automated request" | Change network, disable VPN/proxy or wait a few hours. This is Microsoft's anti-abuse protection, not a script bug. |
| "No download in the X language available" | That combination is not published; run `--list`. |
| Download stops | Re-run the same command: it resumes from the last byte. |
| "Wrong size" | Delete the incomplete file and download again. |
| `dd: permission denied` | Use `sudo` or fix permissions on the device. |
| `/dev/sr0` missing | Check the recorder is connected and the `sr` module is loaded. |

## 10. Cleanup

Language and evaluation lists are cached for six hours in `~/.cache/microsoft-iso-downloader/`. Delete that folder or use `--refresh` to query Microsoft again.

---

Also available: [Español](GUIA_ES.md) · [Asturianu](GUIA_AST.md)
