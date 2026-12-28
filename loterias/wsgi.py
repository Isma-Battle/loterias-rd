"""Adapt the lottery web routes to WSGI hosting."""

from __future__ import annotations

from email.message import Message
from http import HTTPStatus
from io import BytesIO
from pathlib import Path
from types import MethodType
from typing import Callable

from . import db, web


class _SolicitudWSGI:
    def __init__(self, path: str, method: str, headers: Message, body: bytes):
        self.path = path
        self.command = method
        self.headers = headers
        self.rfile = BytesIO(body)
        self.wfile = BytesIO()
        self.status = 500
        self.response_headers: list[tuple[str, str]] = []

    def send_response(self, status: int, message: str | None = None):
        self.status = status

    def send_header(self, name: str, value: str):
        self.response_headers.append((name, value))

    def end_headers(self):
        pass


def crear_aplicacion_wsgi(
    ruta_db: Path = db.RUTA_DB,
    ruta_selecciones: Path = web.RUTA_SELECCIONES,
) -> Callable:
    manejador = web.crear_manejador(
        ruta_db,
        publico=True,
        usar_supabase=False,
        persistencia_archivo=True,
        ruta_selecciones=ruta_selecciones,
    )

    def application(environ, start_response):
        query = environ.get("QUERY_STRING", "")
        path = environ.get("PATH_INFO", "/")
        if query:
            path = f"{path}?{query}"
        headers = Message()
        if environ.get("CONTENT_LENGTH"):
            headers["Content-Length"] = environ["CONTENT_LENGTH"]
        if environ.get("CONTENT_TYPE"):
            headers["Content-Type"] = environ["CONTENT_TYPE"]
        longitud = int(environ.get("CONTENT_LENGTH") or 0)
        body = environ["wsgi.input"].read(longitud) if longitud else b""
        request = _SolicitudWSGI(path, environ.get("REQUEST_METHOD", "GET"), headers, body)
        request._responder = MethodType(manejador._responder, request)
        request._json = MethodType(manejador._json, request)

        if request.command in ("GET", "HEAD"):
            manejador.do_GET(request)
        elif request.command == "POST":
            manejador.do_POST(request)
        else:
            request._json({"error": "Método no permitido"}, 405)

        status_text = HTTPStatus(request.status).phrase
        start_response(f"{request.status} {status_text}", request.response_headers)
        response_body = request.wfile.getvalue()
        return [b"" if request.command == "HEAD" else response_body]

    return application


application = crear_aplicacion_wsgi()
