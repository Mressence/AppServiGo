#!/usr/bin/env python
"""AppServiGo development launcher.

`python manage.py runserver` starts HTTPS on 127.0.0.1:8000 because browsers
may have cached an HTTPS upgrade for this origin. Use `runserver_http` for
plain HTTP on 127.0.0.1:8001.
"""
import os
import sys
from pathlib import Path

def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    base_dir = Path(__file__).resolve().parent
    if len(sys.argv) > 1 and sys.argv[1] == "runserver":
        # Keep the familiar command but terminate TLS instead of feeding TLS
        # handshakes into Django's plain-HTTP development server.
        sys.argv[1] = "runserver_plus"
        if not any(arg.startswith("--cert-file") for arg in sys.argv[2:]):
            sys.argv[2:2] = ["--cert-file", str(base_dir / "cert.crt")]
        if not any(":" in arg and not arg.startswith("-") for arg in sys.argv[2:]):
            sys.argv.append("127.0.0.1:8000")
    elif len(sys.argv) > 1 and sys.argv[1] == "runserver_http":
        # Explicit HTTP companion server.
        sys.argv[1] = "runserver"
        if not any(":" in arg and not arg.startswith("-") for arg in sys.argv[2:]):
            sys.argv.append("127.0.0.1:8001")
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)

if __name__ == "__main__":
    main()
