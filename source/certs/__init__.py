import base64
import hashlib
import sys
from pathlib import Path

# Russian Trusted Root CA (Минцифры). Открытый корневой сертификат.
RUSSIAN_TRUSTED_ROOT_SHA256 = "d26d2d0231b7c39f92cc738512ba54103519e4405d68b5bd703e9788ca8ecf31"
_CERT_NAME = "russian_trusted_root_ca.pem"


def bundled_ca_bundle() -> str:
    """Путь к вшитому корневому сертификату Минцифры."""
    if getattr(sys, "frozen", False):
        path = Path(sys._MEIPASS) / "certs" / _CERT_NAME
    else:
        path = Path(__file__).resolve().parent / _CERT_NAME
    if not path.is_file():
        raise FileNotFoundError(f"Не найден вшитый сертификат Минцифры: {path}")
    return str(path)


def bundled_ca_sha256() -> str:
    """SHA-256 DER-содержимого вшитого корневого сертификата."""
    pem = Path(bundled_ca_bundle()).read_text(encoding="ascii")
    body = "".join(line for line in pem.splitlines() if not line.startswith("-----"))
    return hashlib.sha256(base64.b64decode(body)).hexdigest()
