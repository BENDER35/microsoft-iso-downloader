#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Descargador oficial de imágenes ISO de Windows / Official Windows ISO downloader.

Este programa NO incluye ni distribuye imágenes de Windows ni claves de producto:
solicita las ISO a los servicios públicos de Microsoft y guarda lo que Microsoft
devuelve. Las ISO de evaluación tienen sus propios términos de licencia.

Uso rápido / quick start:
    python3 microsoft_iso_downloader.py --list
    python3 microsoft_iso_downloader.py --check win11-x64
    python3 microsoft_iso_downloader.py --download win11-x64 --language Spanish

Requiere Python 3.8+ (solo biblioteca estándar).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional, Tuple

VERSION = "1.0.0"
APP_NAME = "microsoft-iso-downloader"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")
API_BASE = "https://www.microsoft.com/software-download-connector/api/"
API_PROFILE = "606624d44113"
VLS_URL = "https://vlscppe.microsoft.com/tags?org_id=y6jn8c31&session_id={sid}"
OV_JS = ("https://ov-df.microsoft.com/mdt.js?instanceId="
         "560dc9f3-1aa5-4a2f-b63c-9e18f8d0e175&PageId=si&session_id={sid}")
OV_REPLY = ("https://ov-df.microsoft.com/?session_id={sid}"
            "&CustomerId=560dc9f3-1aa5-4a2f-b63c-9e18f8d0e175&PageId=si"
            "&w={token}&mdt={mdt}&rticks={ticks}")
CACHE_DIR = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / APP_NAME
CACHE_TTL = 6 * 3600

# --------------------------------------------------------------------------- #
# Traducciones (español, inglés, bable/asturianu)
# --------------------------------------------------------------------------- #

STRINGS: Dict[str, Dict[str, str]] = {
    "es": {
        "app": "Descargador oficial de ISOs de Windows de Microsoft",
        "legal": "Descarga exclusivamente desde servidores de Microsoft. No se incluyen claves de producto.",
        "menu_title": "ELIGE UNA IMAGEN ISO",
        "menu_all": "Descargar TODAS las ediciones y todos los idiomas",
        "menu_check": "Comprobar enlaces (sin descargar)",
        "menu_lang": "Cambiar idioma de la interfaz",
        "menu_exit": "Salir",
        "prompt": "Opción",
        "choose_lang": "Elige idioma de la ISO",
        "all_langs": "Todos los idiomas disponibles",
        "choose_output": "Directorio de destino",
        "downloading": "Descargando",
        "resuming": "Reanudando desde",
        "saved": "Guardado en",
        "already": "Ya existe y está completo:",
        "size": "Tamaño",
        "unknown_size": "desconocido",
        "burn_ask": "¿Quieres grabar la ISO en un DVD o copiarla a un pendrive USB?",
        "burn_dvd": "Grabar en DVD",
        "burn_usb": "Copiar a pendrive USB",
        "burn_no": "No, solo descargar",
        "burn_choice": "Elige [d/u/n]",
        "dvd_device": "Dispositivo de grabación (por defecto /dev/sr0)",
        "dvd_missing": "No se encontró xorriso ni wodim. Instala uno de los dos paquetes.",
        "dvd_confirm": "ATENCIÓN: se grabará la ISO en",
        "usb_devices": "Dispositivos de bloque detectados",
        "usb_device": "Escribe el dispositivo exacto (por ejemplo /dev/sdb)",
        "usb_warning": "PELIGRO: se BORRARÁN TODOS los datos de",
        "usb_confirm": "Escribe la ruta del dispositivo para confirmar",
        "usb_bad": "La ruta no parece un disco completo; cancelo por seguridad.",
        "usb_missing": "No se encontró dd. No se puede copiar la imagen.",
        "done": "Proceso terminado.",
        "error": "Error",
        "retry": "Reintentando con un enlace nuevo",
        "check_ok": "ENLACE OK",
        "no_items": "No se han encontrado imágenes disponibles.",
        "not_interactive": "La opción --download requiere --language o --all-languages.",
        "linux_only": "La grabación solo se admite en Linux; usa Rufus o balenaEtcher en otros sistemas.",
        "total_warning": "Vas a descargar muchas imágenes. El espacio total puede superar los 100 GB.",
        "confirm": "Confirma escribiendo s/S",
        "cancelled": "Cancelado.",
        "hash": "SHA256",
        "categories": {"client": "Ediciones de cliente", "eval": "Ediciones de evaluación"},
    },
    "en": {
        "app": "Official Microsoft Windows ISO downloader",
        "legal": "Downloads come from Microsoft servers only. No product keys are included.",
        "menu_title": "CHOOSE A WINDOWS ISO IMAGE",
        "menu_all": "Download ALL editions in ALL languages",
        "menu_check": "Check links (no download)",
        "menu_lang": "Change interface language",
        "menu_exit": "Exit",
        "prompt": "Option",
        "choose_lang": "Choose the ISO language",
        "all_langs": "All available languages",
        "choose_output": "Destination directory",
        "downloading": "Downloading",
        "resuming": "Resuming from",
        "saved": "Saved to",
        "already": "Already complete:",
        "size": "Size",
        "unknown_size": "unknown",
        "burn_ask": "Do you want to burn the ISO to a DVD or copy it to a USB drive?",
        "burn_dvd": "Burn to DVD",
        "burn_usb": "Copy to USB drive",
        "burn_no": "No, download only",
        "burn_choice": "Choose [d/u/n]",
        "dvd_device": "Burner device (default /dev/sr0)",
        "dvd_missing": "Neither xorriso nor wodim was found. Install one of them.",
        "dvd_confirm": "WARNING: the ISO will be burned to",
        "usb_devices": "Detected block devices",
        "usb_device": "Type the exact device (for example /dev/sdb)",
        "usb_warning": "DANGER: ALL data on",
        "usb_confirm": "Type the device path to confirm",
        "usb_bad": "That path does not look like a whole disk; cancelled for safety.",
        "usb_missing": "dd was not found. Cannot write the image.",
        "done": "Finished.",
        "error": "Error",
        "retry": "Retrying with a fresh link",
        "check_ok": "LINK OK",
        "no_items": "No images were found.",
        "not_interactive": "--download requires --language or --all-languages.",
        "linux_only": "Burning is supported on Linux only; use Rufus or balenaEtcher elsewhere.",
        "total_warning": "You are about to download many images. Total size may exceed 100 GB.",
        "confirm": "Type s/S to confirm",
        "cancelled": "Cancelled.",
        "hash": "SHA256",
        "categories": {"client": "Client editions", "eval": "Evaluation editions"},
    },
    "ast": {
        "app": "Descargador oficial d'ISOs de Windows de Microsoft",
        "legal": "Baxes namás de los servidores de Microsoft. Nun s'inclúin claves de productu.",
        "menu_title": "ESCUELLE UNA IMaxe ISO",
        "menu_all": "Baxar TODES les ediciones en tolos idiomes",
        "menu_check": "Comprobar enllaces (ensin baxar)",
        "menu_lang": "Camudar l'idioma de la interfaz",
        "menu_exit": "Colar",
        "prompt": "Opción",
        "choose_lang": "Escuelle l'idioma de la ISO",
        "all_langs": "Tolos idiomes disponibles",
        "choose_output": "Directoriu de destín",
        "downloading": "Baxando",
        "resuming": "Continuando dende",
        "saved": "Guardáu en",
        "already": "Ya ta completu:",
        "size": "Tamañu",
        "unknown_size": "desconocíu",
        "burn_ask": "¿Quieres grabar la ISO nun DVD o copiala a un pendrive USB?",
        "burn_dvd": "Grabar nun DVD",
        "burn_usb": "Copiar a un pendrive USB",
        "burn_no": "Non, namás baxar",
        "burn_choice": "Escueye [d/u/n]",
        "dvd_device": "Preséu de grabación (por defectu /dev/sr0)",
        "dvd_missing": "Nun s'atopó xorriso nin wodim. Instala unu de los dos.",
        "dvd_confirm": "ATENCIÓN: la ISO va grabase en",
        "usb_devices": "Preseos de bloque atopaos",
        "usb_device": "Escribi'l preséu exactu (por exemplu /dev/sdb)",
        "usb_warning": "PERRIGRU: VAN BORRASE TOLOS DATOS de",
        "usb_confirm": "Escribi la ruta del preséu pa confirmar",
        "usb_bad": "Esa ruta nun paez un discu completu; cancelo por seguridá.",
        "usb_missing": "Nun s'atopó dd. Nun se puen escribir la imaxe.",
        "done": "Terminó.",
        "error": "Error",
        "retry": "Repitiendo con un enllace nuevu",
        "check_ok": "ENLLACE OK",
        "no_items": "Nun s'atoparon imaxes disponibles.",
        "not_interactive": "--download rique --language o --all-languages.",
        "linux_only": "La grabación namás se sofita en Linux; usa Rufus o balenaEtcher n'otros sistemes.",
        "total_warning": "Vas baxar munches imaxes. El tamañu total pu pasar de 100 GB.",
        "confirm": "Escribi s/S pa confirmar",
        "cancelled": "Canceláu.",
        "hash": "SHA256",
        "categories": {"client": "Ediciones de veceru", "eval": "Ediciones d'evaluación"},
    },
}

UI_LANG = "es"


def t(key: str, **kwargs) -> str:
    text = STRINGS.get(UI_LANG, STRINGS["es"]).get(key, STRINGS["es"].get(key, key))
    return text.format(**kwargs) if kwargs else text


# --------------------------------------------------------------------------- #
# Catálogo de ediciones publicadas por Microsoft
# --------------------------------------------------------------------------- #

@dataclass(frozen=True)
class ConnectorEdition:
    """Edición obtenida a través de la API pública de software-download-connector."""

    key: str
    label: str
    page: str
    edition_id: int
    arch_hint: str
    category: str = "client"
    note: str = ""


@dataclass(frozen=True)
class EvalFamily:
    """Familia de ISOs de evaluación publicadas en el Evaluation Center."""

    key: str
    label: str
    page: str
    category: str = "eval"


CONNECTOR_EDITIONS: Tuple[ConnectorEdition, ...] = (
    ConnectorEdition("win11-x64", "Windows 11 26H2 (x64)",
                     "https://www.microsoft.com/en-us/software-download/windows11", 3813, "x64"),
    ConnectorEdition("win11-arm64", "Windows 11 26H2 (ARM64)",
                     "https://www.microsoft.com/en-us/software-download/windows11arm64", 3816, "arm64"),
    ConnectorEdition("win11-25h2-x64", "Windows 11 25H2 (x64, compilación anterior)",
                     "https://www.microsoft.com/en-us/software-download/windows11", 3321, "x64",
                     note="Compilación anterior; Microsoft sigue sirviéndola."),
    ConnectorEdition("win11-25h2-arm64", "Windows 11 25H2 (ARM64, compilación anterior)",
                     "https://www.microsoft.com/en-us/software-download/windows11arm64", 3324, "arm64",
                     note="Compilación anterior; Microsoft sigue sirviéndola."),
    ConnectorEdition("win11-cn-x64", "Windows 11 China Only (x64)",
                     "https://www.microsoft.com/en-us/software-download/windows11", 3814, "x64",
                     note="Edición exclusiva para China."),
    ConnectorEdition("win11-pro-cn-x64", "Windows 11 Pro China Only (x64)",
                     "https://www.microsoft.com/en-us/software-download/windows11", 3815, "x64",
                     note="Edición exclusiva para China."),
    ConnectorEdition("win11-insider-ent-x64", "Windows 11 Enterprise Insider Preview (x64)",
                     "https://www.microsoft.com/en-us/software-download/windows11", 3817, "x64",
                     note="Compilación Insider; puede requerir cuenta Windows Insider."),
    ConnectorEdition("win11-insider-cn-x64", "Windows 11 Insider China Only (x64)",
                     "https://www.microsoft.com/en-us/software-download/windows11", 3818, "x64",
                     note="Compilación Insider exclusiva para China."),
    ConnectorEdition("win10-x64", "Windows 10 22H2 (x64)",
                     "https://www.microsoft.com/en-us/software-download/windows10ISO", 2618, "x64"),
    ConnectorEdition("win10-cn-x64", "Windows 10 Home China (x64)",
                     "https://www.microsoft.com/en-us/software-download/windows10ISO", 2378, "x64",
                     note="Edición exclusiva para China."),
)

EVAL_FAMILIES: Tuple[EvalFamily, ...] = (
    EvalFamily("server2025-eval", "Windows Server 2025 (evaluación)",
               "https://www.microsoft.com/en-us/evalcenter/download-windows-server-2025"),
    EvalFamily("server2022-eval", "Windows Server 2022 (evaluación)",
               "https://www.microsoft.com/en-us/evalcenter/download-windows-server-2022"),
    EvalFamily("server2019-eval", "Windows Server 2019 (evaluación)",
               "https://www.microsoft.com/en-us/evalcenter/download-windows-server-2019"),
    EvalFamily("server2016-eval", "Windows Server 2016 (evaluación)",
               "https://www.microsoft.com/en-us/evalcenter/download-windows-server-2016"),
    EvalFamily("server2012r2-eval", "Windows Server 2012 R2 (evaluación)",
               "https://www.microsoft.com/en-us/evalcenter/download-windows-server-2012-r2"),
    EvalFamily("hyperv2019", "Hyper-V Server 2019",
               "https://www.microsoft.com/en-us/evalcenter/download-hyper-v-server-2019"),
    EvalFamily("w11-enterprise-eval", "Windows 11 Enterprise (evaluación)",
               "https://www.microsoft.com/en-us/evalcenter/download-windows-11-enterprise"),
    EvalFamily("w11-enterprise-ltsc-eval", "Windows 11 Enterprise LTSC (evaluación)",
               "https://www.microsoft.com/en-us/evalcenter/download-windows-11-enterprise"),
    EvalFamily("w11-iot-ltsc-eval", "Windows 11 IoT Enterprise LTSC (evaluación)",
               "https://www.microsoft.com/en-us/evalcenter/download-windows-11-iot-enterprise-ltsc-eval"),
)


class DownloadError(RuntimeError):
    """Error de red o respuesta inesperada de Microsoft."""


# --------------------------------------------------------------------------- #
# Utilidades HTTP
# --------------------------------------------------------------------------- #

class _RedirectPreservingMethod(urllib.request.HTTPRedirectHandler):
    """Mantiene HEAD en las redirecciones (urllib lo cambia a GET por defecto)."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if redirected is not None and req.get_method() == "HEAD":
            redirected.method = "HEAD"
        return redirected


_OPENER = urllib.request.build_opener(_RedirectPreservingMethod())


def fetch(url: str, referer: Optional[str] = None, method: str = "GET",
          headers: Optional[dict] = None, timeout: int = 30) -> Tuple[int, bytes, urllib.request.HTTPResponse]:
    hdrs = {"User-Agent": UA, "Accept": "*/*"}
    if referer:
        hdrs["Referer"] = referer
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs, method=method)
    with _OPENER.open(req, timeout=timeout) as response:
        return response.status, response.read(), response


def fetch_text(url: str, referer: Optional[str] = None, **kwargs) -> str:
    _, data, _ = fetch(url, referer, **kwargs)
    return data.decode("utf-8", "replace")


def cache_path(name: str) -> Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    return CACHE_DIR / name


def cache_read(name: str, ttl: int = CACHE_TTL):
    path = cache_path(name)
    if not path.exists() or time.time() - path.stat().st_mtime > ttl:
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return None


def cache_write(name: str, data) -> None:
    try:
        cache_path(name).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass


def new_session_id() -> str:
    """Registra una sesión como lo hace la página web de Microsoft."""
    sid = str(uuid.uuid4())
    try:
        fetch(VLS_URL.format(sid=sid))
    except Exception:
        pass
    try:
        script = fetch_text(OV_JS.format(sid=sid))
        token = re.search(r"[?&]w=([A-Fa-f0-9]+)", script)
        ticks = re.search(r'rticks="?\+?([0-9]+)', script)
        if token and ticks:
            time.sleep(0.2)
            url = OV_REPLY.format(sid=sid, token=token.group(1),
                                  mdt=int(time.time() * 1000), ticks=ticks.group(1))
            fetch(url)
    except Exception:
        pass
    return sid


def connector_request(action: str, sid: str, referer: str,
                      product_id: Optional[object] = None, sku: Optional[str] = None,
                      attempt: int = 0) -> dict:
    params = {
        "profile": API_PROFILE,
        "ProductEditionId": product_id if product_id is not None else "undefined",
        "SKU": sku if sku is not None else "undefined",
        "friendlyFileName": "undefined",
        "Locale": "en-US",
        "sessionID": sid,
    }
    url = API_BASE + action + "?" + urllib.parse.urlencode(params)
    try:
        raw = fetch_text(url, referer=referer)
    except urllib.error.HTTPError as exc:
        raise DownloadError("Microsoft devolvió HTTP %s en %s" % (exc.code, action)) from exc
    if "Sentinel marked this request as rejected" in raw or "unable to complete your request" in raw:
        # Un reintento único con sesión nueva absorte los rechazos transitorios.
        # No se intenta eludir un bloqueo persistente ni se usan proxies.
        if attempt < 2:
            time.sleep(3 * (attempt + 1))
            return connector_request(action, new_session_id(), referer, product_id, sku, attempt + 1)
        raise DownloadError("Microsoft rechazó la petición automatizada (protección anti-abuso). "
                            "Prueba más tarde o desde otra red.")
    try:
        return json.loads(raw)
    except ValueError as exc:
        raise DownloadError("Respuesta JSON inesperada de Microsoft: %s" % raw[:200]) from exc


def discover_edition_id(edition: ConnectorEdition) -> int:
    """Microsoft cambia los IDs de edición; los leemos de la página pública."""
    try:
        page = fetch_text(edition.page)
    except Exception:
        return edition.edition_id
    options = re.findall(r'<option[^>]*value=["\']?(\d+)["\']?[^>]*>([^<]{0,150})', page, re.I)
    for value, text in options:
        normalized = text.lower()
        if edition.arch_hint == "arm64" and ("arm" in normalized or "a64" in normalized):
            return int(value)
        if edition.arch_hint == "x64" and ("x64" in normalized or "intel" in normalized):
            return int(value)
    return edition.edition_id


def connector_languages(edition: ConnectorEdition, refresh: bool = False) -> List[dict]:
    key = "connector-skus-%s.json" % edition.key
    cached = None if refresh else cache_read(key)
    if cached:
        return cached
    sid = new_session_id()
    product_id = discover_edition_id(edition) if refresh else edition.edition_id
    data = connector_request("getskuinformationbyproductedition", sid, edition.page, product_id=product_id)
    skus = data.get("Skus") or []
    result = [{"id": str(s["Id"]), "language": s["Language"],
               "localized": s.get("LocalizedLanguage", s["Language"]),
               "display": s.get("ProductDisplayName", "")} for s in skus if s.get("Id")]
    if result:
        cache_write(key, result)
    return result


def official_hashes(page_url: str) -> Dict[str, str]:
    """Lee la tabla de SHA256 que Microsoft publica en sus páginas de ISO."""
    try:
        page = fetch_text(page_url)
    except Exception:
        return {}
    index = page.lower().find("hash values for the iso files")
    if index < 0:
        return {}
    result: Dict[str, str] = {}
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page[index:index + 8000], re.S | re.I):
        cells = [re.sub(r"<[^>]+>", "", c) for c in
                 re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S | re.I)]
        if len(cells) < 2:
            continue
        label = re.sub(r"\s+", " ", re.sub(r"&[^;]+;", " ", cells[0])).strip()
        label = re.sub(r"\s*(?:32|64)[- ]bit\s*$", "", label, flags=re.I).strip().lower()
        digest = re.sub(r"[^0-9a-fA-F]", "", cells[1]).lower()
        if label and len(digest) == 64:
            result[label] = digest
    return result


def verify_sha256(path: Path, expected: str) -> bool:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().lower() == expected.lower()


def connector_link(edition: ConnectorEdition, sku_id: str) -> Tuple[str, str]:
    """Devuelve (URL firmada, nombre descriptivo). La URL caduca en 24 h."""
    sid = new_session_id()
    product_id = discover_edition_id(edition)
    data = connector_request("GetProductDownloadLinksBySku", sid, edition.page, sku=sku_id)
    errors = (data.get("ValidationContainer") or {}).get("Errors") or []
    if errors:
        raise DownloadError("Microsoft respondió con errores: %s" % errors)
    options = data.get("ProductDownloadOptions") or []
    if not options:
        raise DownloadError("Microsoft no devolvió enlaces de descarga para %s." % edition.key)
    option = options[0]
    uri = option.get("Uri")
    if not uri:
        raise DownloadError("El enlace de descarga está vacío.")
    return uri, option.get("Name") or edition.label


# --------------------------------------------------------------------------- #
# Evaluation Center: descubrimiento dinámico de ISOs
# --------------------------------------------------------------------------- #

def resolve_fwlink(url: str) -> Optional[dict]:
    """Sigue las redirecciones de un fwlink sin descargar el archivo."""
    try:
        _, _, response = fetch(url, method="HEAD", timeout=25)
        final = response.geturl()
        name = urllib.parse.unquote(urllib.parse.urlsplit(final).path.rsplit("/", 1)[-1])
        if not name.lower().endswith(".iso"):
            return None
        length = response.headers.get("Content-Length")
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
        culture = (query.get("culture") or [""])[0]
        m = re.search(r"_([a-z]{2}-[a-z]{2,4})\.iso$", name, re.I)
        locale = (m.group(1) if m else culture or "en-us").lower()
        upper = name.upper()
        if "A64FRE" in upper or "ARM64" in upper:
            arch = "arm64"
        elif "X64FRE" in upper or "AMD64" in upper or "X64" in upper:
            arch = "x64"
        else:
            arch = "desconocida"
        if "CLIENTENTERPRISEEVAL" in upper:
            variant = "enterprise"
        elif "IOT_LTSC" in upper:
            variant = "iot-ltsc"
        elif "CLIENT_LTSC" in upper:
            variant = "ltsc"
        elif "SERVERHYPERCORE" in upper:
            variant = "hyper-v"
        elif "SERVER_EVAL" in upper or "SERVER" in upper:
            variant = "server"
        else:
            variant = "otro"
        return {"url": url, "final": final, "file": name, "size": int(length) if length and length.isdigit() else None,
                "locale": locale, "arch": arch, "variant": variant}
    except Exception:
        return None


def eval_images(refresh: bool = False) -> List[dict]:
    key = "eval-index.json"
    cached = None if refresh else cache_read(key)
    if cached:
        return cached
    families: Dict[str, str] = {f.key: f.label for f in EVAL_FAMILIES}
    result: List[dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for family in EVAL_FAMILIES:
            try:
                page = fetch_text(family.page, timeout=40)
            except Exception as exc:
                print("[!] %s: %s" % (family.key, exc), file=sys.stderr)
                continue
            page = page.replace("&amp;", "&").replace("&#38;", "&")
            links = list(dict.fromkeys(re.findall(
                r"https://go\.microsoft\.com/fwlink(?:/p)?/\?[^\"'<>\s]+", page, re.I)))
            for image in pool.map(resolve_fwlink, links):
                if not image or image["variant"] == "otro":
                    continue
                expected = {
                    "w11-enterprise-eval": "enterprise",
                    "w11-enterprise-ltsc-eval": "ltsc",
                    "w11-iot-ltsc-eval": "iot-ltsc",
                    "hyperv2019": "hyper-v",
                }.get(family.key, "server")
                if image["variant"] != expected:
                    continue
                item = dict(image)
                if item["arch"] == "desconocida" and family.key.startswith("server"):
                    item["arch"] = "x64"
                item["family"] = family.key
                item["label"] = families[family.key]
                result.append(item)
    # Un mismo fwlink puede aparecer en varias páginas; lo dejamos una sola vez.
    unique: Dict[str, dict] = {}
    for item in result:
        unique.setdefault(item["url"], item)
    result = sorted(unique.values(), key=lambda x: (x["family"], x["locale"], x["arch"]))
    if result:
        cache_write(key, result)
    return result


# --------------------------------------------------------------------------- #
# Descarga con reanudación y verificación
# --------------------------------------------------------------------------- #

def human_size(num: Optional[int]) -> str:
    if num is None:
        return t("unknown_size")
    value = float(num)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if value < 1024 or unit == "TiB":
            return "%.1f %s" % (value, unit)
        value /= 1024
    return str(num)


def download_image(url: str, destination: Path, expected_size: Optional[int] = None,
                   link_factory: Optional[Callable[[], str]] = None,
                   retries: int = 3, quiet: bool = False) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    existing = destination.stat().st_size if destination.exists() else 0
    if expected_size and existing == expected_size:
        if not quiet:
            print("  " + t("already") + " " + str(destination))
        return destination
    last_error: Optional[Exception] = None
    for attempt in range(retries + 1):
        current_url = url if attempt == 0 or not link_factory else link_factory()
        headers = {"User-Agent": UA}
        if existing:
            headers["Range"] = "bytes=%d-" % existing
        try:
            req = urllib.request.Request(current_url, headers=headers)
            with urllib.request.urlopen(req, timeout=60) as response:
                status = response.status
                total = response.headers.get("Content-Length")
                total_size = int(total) + existing if status == 206 and total else (
                    int(total) if total else expected_size)
                mode = "ab" if status == 206 else "wb"
                if mode == "wb":
                    existing = 0
                if not quiet:
                    print("  %s %s (%s%s)" % (t("downloading"), destination.name,
                                              human_size(total_size),
                                              (", " + t("resuming") + " " + human_size(existing)) if existing else ""))
                start = time.monotonic()
                counter = existing
                last_print = 0.0
                with destination.open(mode) as handle:
                    while True:
                        chunk = response.read(1024 * 1024)
                        if not chunk:
                            break
                        handle.write(chunk)
                        counter += len(chunk)
                        now = time.monotonic()
                        if not quiet and now - last_print > 0.5:
                            speed = (counter - existing) / max(now - start, 0.001)
                            pct = ("%.1f%%" % (100 * counter / total_size)) if total_size else ""
                            print("\r    %s / %s %s (%s/s)" % (human_size(counter), human_size(total_size),
                                                              pct, human_size(int(speed))), end="", flush=True)
                            last_print = now
                if not quiet:
                    print()
            final_size = destination.stat().st_size
            if expected_size and final_size != expected_size:
                raise DownloadError("Tamaño incorrecto: %s != %s" % (human_size(final_size), human_size(expected_size)))
            return destination
        except urllib.error.HTTPError as exc:
            if exc.code == 416:  # Intervalo ya satisfecho
                return destination
            if existing and exc.code in (500, 502, 503, 504):
                last_error = exc
        except Exception as exc:
            last_error = exc
        if attempt < retries:
            if not quiet:
                print("  " + t("retry") + " (%d/%d)" % (attempt + 1, retries))
            time.sleep(2 * (attempt + 1))
    raise DownloadError("%s: %s" % (t("error"), last_error))


# --------------------------------------------------------------------------- #
# Grabación en DVD / copia a USB (solo Linux, siempre con confirmación)
# --------------------------------------------------------------------------- #

def confirm_dvd(iso: Path) -> Optional[str]:
    if not shutil.which("xorriso") and not shutil.which("wodim"):
        print("  " + t("dvd_missing"))
        return None
    device = input("  %s [/dev/sr0]: " % t("dvd_device")).strip() or "/dev/sr0"
    if not device.startswith("/dev/") or device == "/dev/":
        print("  " + t("usb_bad"))
        return None
    print("  %s %s" % (t("dvd_confirm"), device))
    if input("  %s: " % t("confirm")).strip().lower() in ("s", "si", "sí", "y", "yes"):
        return device
    print("  " + t("cancelled"))
    return None


def burn_dvd(iso: Path) -> None:
    device = confirm_dvd(iso)
    if not device:
        return
    if shutil.which("xorriso"):
        command = ["xorriso", "-as", "cdrecord", "-v", "-eject", "dev=" + device, str(iso)]
    else:
        command = ["wodim", "dev=" + device, "-v", "-eject", str(iso)]
    print("  " + " ".join(command))
    subprocess.run(command, check=True)


def list_block_devices() -> List[str]:
    try:
        output = subprocess.check_output(["lsblk", "-dno", "NAME,TYPE,SIZE,MODEL"],
                                         text=True, stderr=subprocess.DEVNULL)
        return [line.strip() for line in output.splitlines() if line.strip()]
    except Exception:
        return []


def confirm_usb(iso: Path) -> Optional[str]:
    if not shutil.which("dd"):
        print("  " + t("usb_missing"))
        return None
    print("  " + t("usb_devices") + ":")
    for line in list_block_devices():
        print("    " + line)
    device = input("  %s: " % t("usb_device")).strip()
    # Rechazamos particiones (/dev/sdb1) y rutas que no sean dispositivos de bloque.
    if not re.fullmatch(r"/dev/(sd[a-z]|nvme\d+n\d+|vd[a-z]|mmcblk\d+|hd[a-z])", device):
        print("  " + t("usb_bad"))
        return None
    if not Path(device).exists():
        print("  " + t("usb_bad"))
        return None
    print("  %s %s. %s: %s" % (t("usb_warning"), device, t("usb_confirm"), device))
    if input("  %s: " % t("confirm")).strip().lower() in ("s", "si", "sí", "y", "yes"):
        return device
    print("  " + t("cancelled"))
    return None


def copy_usb(iso: Path) -> None:
    device = confirm_usb(iso)
    if not device:
        return
    # Desmontamos cualquier partición montada del dispositivo.
    try:
        subprocess.run(["sh", "-c", "umount %s* 2>/dev/null || true" % device], check=False)
    except Exception:
        pass
    command = ["dd", "if=%s" % iso, "of=%s" % device, "bs=4M", "status=progress", "conv=fsync"]
    print("  " + " ".join(command))
    subprocess.run(command, check=True)
    subprocess.run(["sync"], check=False)


def ask_burn(iso: Path) -> None:
    if sys.platform.startswith("linux") is False:
        print("  " + t("linux_only"))
        return
    print("\n" + t("burn_ask"))
    print("  [d] %s   [u] %s   [n] %s" % (t("burn_dvd"), t("burn_usb"), t("burn_no")))
    choice = input("  %s: " % t("burn_choice")).strip().lower()
    if choice in ("d", " DVD", "dvd"):
        try:
            burn_dvd(iso)
        except Exception as exc:
            print("  %s: %s" % (t("error"), exc))
    elif choice in ("u", "usb"):
        try:
            copy_usb(iso)
        except Exception as exc:
            print("  %s: %s" % (t("error"), exc))


# --------------------------------------------------------------------------- #
# Interfaz de línea de órdenes
# --------------------------------------------------------------------------- #

def menu_entries() -> List[Tuple[str, object]]:
    """Devuelve (tipo, objeto) en el mismo orden en que se muestra el menú."""
    return ([("edition", edition) for edition in CONNECTOR_EDITIONS] +
            [("family", family) for family in EVAL_FAMILIES])


def print_menu() -> None:
    print("\n=== %s ===\n" % t("app"))
    print("  " + t("legal") + "\n")
    index = 1
    print("[%d] %s" % (index, t("categories")["client"]))
    index += 1
    for kind, item in menu_entries():
        if kind == "edition" and item.category == "client":
            print("  [%d] %s" % (index, item.label))
            index += 1
    print("\n[%d] %s" % (index, t("categories")["eval"]))
    index += 1
    for kind, item in menu_entries():
        if kind == "family":
            print("  [%d] %s" % (index, item.label))
            index += 1
    print("\n[A] " + t("menu_all"))
    print("[C] " + t("menu_check"))
    print("[L] " + t("menu_lang"))
    print("[Q] " + t("menu_exit"))


def select_language(skus: List[dict]) -> Optional[dict]:
    print("\n" + t("choose_lang") + ":")
    for i, sku in enumerate(skus, 1):
        print("  [%d] %s%s" % (i, sku["localized"], (" — " + sku["display"]) if sku["display"] else ""))
    print("  [T] " + t("all_langs"))
    choice = input("  %s: " % t("prompt")).strip()
    if choice.lower() == "t":
        return {"all": True}
    if choice.isdigit() and 1 <= int(choice) <= len(skus):
        return skus[int(choice) - 1]
    return None


def select_eval_image(images: List[dict], family: str) -> Optional[dict]:
    options = [img for img in images if img["family"] == family]
    if not options:
        print("  " + t("no_items"))
        return None
    print("\n" + t("choose_lang") + " / " + t("size") + ":")
    for i, image in enumerate(options, 1):
        print("  [%d] %s | %s | %s | %s" % (i, image["locale"], image["arch"],
                                            image["variant"], human_size(image["size"])))
    choice = input("  %s: " % t("prompt")).strip()
    if choice.isdigit() and 1 <= int(choice) <= len(options):
        return options[int(choice) - 1]
    return None


def do_download(edition: ConnectorEdition, skus: List[dict], output: Path,
                language: Optional[str] = None, all_languages: bool = False,
                interactive: bool = True, burn: bool = True) -> None:
    if all_languages:
        selected = skus
    elif language:
        selected = [s for s in skus if language.lower() in (s["language"].lower(), s["localized"].lower())]
        if not selected:
            raise DownloadError("Idioma %r no disponible para %s." % (language, edition.key))
    elif interactive:
        chosen = select_language(skus)
        if not chosen:
            return
        selected = skus if chosen.get("all") else [chosen]
    else:
        raise DownloadError(t("not_interactive"))
    hashes = official_hashes(edition.page)
    for sku in selected:
        safe_lang = re.sub(r"[^A-Za-z0-9._-]+", "_", sku["localized"])
        name = "%s_%s.iso" % (edition.key, safe_lang)
        path = output / name
        link, _ = connector_link(edition, sku["id"])
        download_image(link, path, link_factory=lambda: connector_link(edition, sku["id"])[0])
        expected = hashes.get(sku["language"].strip().lower()) or hashes.get(sku["localized"].strip().lower())
        if expected:
            if verify_sha256(path, expected):
                print("  SHA256: OK")
            else:
                raise DownloadError("SHA256 no coincide con el publicado por Microsoft para %s." % sku["localized"])
        if interactive and burn:
            ask_burn(path)


def do_eval_download(image: dict, output: Path, interactive: bool = True, burn: bool = True) -> None:
    name = "%s_%s_%s_%s" % (image["family"], image["locale"], image["arch"], image["file"])
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", name)
    path = output / name
    download_image(image["url"], path, expected_size=image["size"])
    if interactive and burn:
        ask_burn(path)


def check_links(refresh: bool = False, target: str = "all") -> None:
    print("\n== " + t("menu_check") + " ==\n")
    for edition in CONNECTOR_EDITIONS:
        if target not in ("all", edition.key):
            continue
        try:
            skus = connector_languages(edition, refresh=refresh)
            if not skus:
                print("  [!] %s: sin idiomas" % edition.key)
                continue
            url, name = connector_link(edition, skus[0]["id"])
            _, _, response = fetch(url, method="HEAD", timeout=30)
            print("  %s %s | %s | %s" % (t("check_ok"), edition.key, name,
                                         human_size(int(response.headers.get("Content-Length", 0)))))
        except Exception as exc:
            print("  [!] %s: %s" % (edition.key, exc))
    for image in eval_images(refresh=refresh):
        if target not in ("all", image["family"]):
            continue
        print("  %s %s | %s | %s | %s" % (t("check_ok"), image["family"], image["locale"],
                                          image["arch"], human_size(image["size"])))


def list_all(refresh: bool = False) -> None:
    print("\n== %s ==\n" % t("menu_title"))
    for edition in CONNECTOR_EDITIONS:
        try:
            skus = connector_languages(edition, refresh=refresh)
            print("  %-24s %2d idiomas  %s" % (edition.key, len(skus), edition.label))
        except Exception as exc:
            print("  %-24s [!] %s" % (edition.key, exc))
    for family in EVAL_FAMILIES:
        images = [i for i in eval_images(refresh=refresh) if i["family"] == family.key]
        combos = sorted({"%s/%s" % (i["locale"], i["arch"]) for i in images})
        print("  %-24s %2d variantes  %s" % (family.key, len(combos), family.label))
        if combos:
            print("      " + ", ".join(combos))


def interactive(output: Path) -> None:
    images: Optional[List[dict]] = None
    while True:
        print_menu()
        choice = input("  %s: " % t("prompt")).strip()
        if choice.lower() in ("q", "quit", "salir", "colar", "exit"):
            break
        if choice.lower() == "l":
            print("  [es] Español  [en] English  [ast] Asturianu")
            new_lang = input("  %s: " % t("prompt")).strip().lower()
            if new_lang in STRINGS:
                global UI_LANG
                UI_LANG = new_lang
            continue
        if choice.lower() == "c":
            check_links()
            continue
        if choice.lower() == "a":
            if not input("  %s. %s? [s/N] " % (t("total_warning"), t("confirm"))).strip().lower().startswith("s"):
                continue
            for edition in CONNECTOR_EDITIONS:
                try:
                    skus = connector_languages(edition)
                    do_download(edition, skus, output, all_languages=True, interactive=False, burn=False)
                except Exception as exc:
                    print("  [!] %s: %s" % (edition.key, exc))
            for image in eval_images():
                try:
                    do_eval_download(image, output, interactive=False, burn=False)
                except Exception as exc:
                    print("  [!] %s: %s" % (exc, image["file"]))
            continue
        try:
            idx = int(choice)
        except ValueError:
            print("  " + t("error"))
            continue
        n_client = len([e for e in CONNECTOR_EDITIONS if e.category == "client"])
        edition_index = idx - 2
        family_index = idx - n_client - 3
        if 0 <= edition_index < len(CONNECTOR_EDITIONS) and CONNECTOR_EDITIONS[edition_index].category == "client":
            edition = CONNECTOR_EDITIONS[edition_index]
            try:
                skus = connector_languages(edition)
                do_download(edition, skus, output)
            except Exception as exc:
                print("  %s: %s" % (t("error"), exc))
            continue
        if 0 <= family_index < len(EVAL_FAMILIES):
            family = EVAL_FAMILIES[family_index]
            if images is None:
                images = eval_images()
            image = select_eval_image(images, family.key)
            if image:
                try:
                    do_eval_download(image, output)
                except Exception as exc:
                    print("  %s: %s" % (t("error"), exc))
            continue
        print("  " + t("error"))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=t("app"))
    parser.add_argument("--version", action="version", version=APP_NAME + " " + VERSION)
    parser.add_argument("--list", action="store_true", help="Lista todas las ediciones e idiomas disponibles")
    parser.add_argument("--check", nargs="?", const="all", metavar="ID",
                        help="Comprueba los enlaces sin descargar (ID opcional)")
    parser.add_argument("--download", metavar="ID", help="Descarga una edición (requiere --language)")
    parser.add_argument("--language", help="Idioma de la ISO, p. ej. Spanish, English, Español")
    parser.add_argument("--all-languages", action="store_true", help="Descarga todos los idiomas de la edición")
    parser.add_argument("--output", type=Path, default=Path("isos"), help="Directorio de destino (por defecto ./isos)")
    parser.add_argument("--ui-lang", choices=sorted(STRINGS), default="es", help="Idioma de la interfaz")
    parser.add_argument("--no-burn", action="store_true", help="No preguntar por DVD/USB tras la descarga")
    parser.add_argument("--refresh", action="store_true", help="Ignorar la caché de 6 horas")
    parser.add_argument("--hash", type=Path, metavar="ISO", help="Calcula el SHA256 de una ISO local")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    global UI_LANG
    args = build_parser().parse_args(argv)
    UI_LANG = args.ui_lang
    try:
        if args.hash:
            digest = hashlib.sha256()
            with args.hash.open("rb") as handle:
                for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                    digest.update(chunk)
            print("%s (%s) = %s" % (t("hash"), args.hash, digest.hexdigest()))
            return 0
        if args.list:
            list_all(refresh=args.refresh)
            return 0
        if args.check:
            check_links(refresh=args.refresh, target=args.check)
            return 0
        if args.download:
            key = args.download
            if key.startswith("eval:"):
                family = key.split(":", 1)[1]
                images = [i for i in eval_images(refresh=args.refresh) if i["family"] == family]
                if args.language:
                    images = [i for i in images if args.language.lower() in i["locale"].lower()]
                if not images:
                    raise DownloadError(t("no_items"))
                for image in images:
                    do_eval_download(image, args.output, interactive=False, burn=False)
                return 0
            edition = next((e for e in CONNECTOR_EDITIONS if e.key == key), None)
            if not edition:
                raise DownloadError("Edición desconocida: %s" % key)
            skus = connector_languages(edition, refresh=args.refresh)
            do_download(edition, skus, args.output, language=args.language,
                        all_languages=args.all_languages, interactive=False, burn=False)
            return 0
        interactive(args.output)
        return 0
    except KeyboardInterrupt:
        print("\n" + t("cancelled"))
        return 130
    except (DownloadError, OSError, subprocess.CalledProcessError) as exc:
        print("%s: %s" % (t("error"), exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
