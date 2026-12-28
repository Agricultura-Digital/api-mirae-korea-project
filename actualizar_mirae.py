#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Diagnóstico de comunicación de las ocho estaciones MIRAE en Arduino Cloud.

Guarda este archivo en la raíz del repositorio. Requiere Python 3.10 o posterior.
Instalación en Windows (una vez): python -m pip install matplotlib tzdata
Uso normal:                        python actualizar_mirae_visor.py
Repetir cada hora hasta Ctrl+C:    python actualizar_mirae_visor.py --cada-minutos 60
Prueba sin conexión ni clave:      python actualizar_mirae_visor.py --demo

El Client ID se muestra en modo de solo lectura. Al iniciar, solo debes pegar
el Client Secret con el botón Pegar o Ctrl+V. La clave queda oculta y el
programa no la guarda. El contador confirma cuántos caracteres se pegaron.
Si tu cuenta requiere una organización, usa --pedir-org o MIRAE_ORG_ID.
Para ejecutar sin preguntas, usa --solo-guardadas con MIRAE_CLIENT_SECRET.
Ese modo también admite claves guardadas por versiones anteriores.
El diagnóstico utiliza las fechas de observación (times) en UTC.
Al terminar una ejecución individual, el gráfico se abre automáticamente.
Cierra la ventana con la X o Esc. El modo periódico sigue sin abrir el visor.
"""

from __future__ import annotations

import argparse
import getpass
import http.client
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import warnings
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

RAIZ = Path(__file__).resolve().parent
IMAGEN = RAIZ / "imagenes" / "estado-estaciones-mirae.png"
EJEMPLO = RAIZ / "ejemplo-mirae.png"
# Identificador de la aplicación MIRAE. La contraseña se solicita al iniciar.
CLIENT_ID_MIRAE = "ZovN5CYdhye8gmplW1wcMZKVGwE86U3g"

HOST_AUTH = "api2.arduino.cc"
RUTA_TOKEN = "/iot/v1/clients/token"
AUDIENCIA_AUTH = "https://api2.arduino.cc/iot"
RUTA_SERIES = "/iot/v2/series/batch_query_raw"
SERIE_LIMITE = 1000

ESTACIONES = {
    "Chile": {
        "predio": "Predio Santa Rosa",
        "thing_id": "7da1821a-77a6-4472-aab1-6f911dbdbee8",
        "properties": {
            "soil1_wet": "29c2006d-7d98-444a-b994-a02241ce4f09",
            "soil1_temp": "005ab522-76cb-4af4-ad23-e3ec8248566d",
            "soil1_ec": "bd7d7252-d73e-4c27-9a8c-88fc3ebbafe5",
            "air1_temp": "4be69490-6a80-4582-b88a-af6558c0a3e0",
            "air1_humi": "47d885da-1914-4e43-8de9-c81b1c5b1784",
            "non_temp": "e2fe95d7-baad-4759-9ea0-0213f03a18c7",
        },
    },
    "Chile2": {
        "predio": "Predio Los Peumos",
        "thing_id": "5695076e-0b98-43c6-ba10-42cf9c3fa9e6",
        "properties": {
            "soil1_wet": "c666ad35-392a-4810-94b1-de092210e362",
            "soil1_temp": "deaac57a-8606-417f-868b-5e5d0adefa9c",
            "soil1_ec": "78da68dd-6081-40cd-a327-e8fc05c87836",
            "air1_temp": "6ad15088-7049-4365-8ad7-417663e4c568",
            "air1_humi": "7cb1f99d-e2b6-4252-9727-64ed6e147254",
            "non_temp": "d7a2fe61-881e-468c-ae69-90a8993dfb52",
        },
    },
    "Chile3": {
        "predio": "Predio Las Nieves",
        "thing_id": "771a7700-e02c-4b41-9a5b-539ef583b21f",
        "properties": {
            "soil1_wet": "ad6f2633-f848-4885-9468-f3ecb1e44bb1",
            "soil1_temp": "cabfba63-60a1-4901-8ba3-d73422e410c8",
            "soil1_ec": "b976b81a-65bd-48ce-a575-48a14f6e9b45",
            "air1_temp": "ca6622f2-3f44-4735-a36e-be2a4c1f4ba7",
            "air1_humi": "db74762c-5a8c-40fa-b31b-6712e7747f1c",
            "non_temp": "46ad5ea2-9070-4689-b7be-af1ee8846374",
        },
    },
    "Chile4": {
        "predio": "Predio INDEF",
        "thing_id": "5aa359a2-52ad-483f-a730-d7655bfe798c",
        "properties": {
            "soil1_wet": "806c8bcc-34c5-4706-a2a2-be7fb8010ea4",
            "soil1_temp": "d481bcb0-20b5-4302-b857-1a8bb16ee135",
            "soil1_ec": "0fa5b613-a3f2-49fd-8f4a-47ad4b394424",
            "air1_temp": "9f128815-0b25-42f9-8e02-7f044e998a7c",
            "air1_humi": "4c2708c3-31d0-4a3b-b159-66db9812dc9d",
            "non_temp": "b6fa8f5b-6fb6-42d6-b4f8-da414f4cb476",
        },
    },
    "Chile5": {
        "predio": "Predio Los Peumos",
        "thing_id": "d405bc8c-f869-4eeb-83a1-06f2ae1be82c",
        "properties": {
            "soil1_wet": "f2a3f684-844c-47c4-8353-0fc475b98a2d",
            "soil1_temp": "c92a6021-7d9a-4161-941c-97cc9d74824f",
            "soil1_ec": "ed63cbc6-0dd8-41f6-8fe5-5517d8894a1e",
            "air1_temp": "2fed5fda-7f1d-406e-a342-20a1d6a5911f",
            "air1_humi": "286e55a7-232d-42ba-8c30-219ef28e0bdd",
            "non_temp": "cc9819d2-f7fa-4276-af1e-c07a112beddd",
        },
    },
    "Chile6": {
        "predio": "Predio Los Peumos",
        "thing_id": "5daaa681-939a-46b5-a89a-c542c0fc722c",
        "properties": {
            "soil1_wet": "44ab41cb-e55d-46d6-ba37-19f8909c1f25",
            "soil1_temp": "37c49ab4-efa9-4d3d-b502-75be91805614",
            "soil1_ec": "b65fe71d-e290-4e72-a1c8-4fba107d0637",
            "air1_temp": "6a3b13f3-2056-425a-89e4-f5313ef37985",
            "air1_humi": "9e6ffb31-be9c-483b-b9de-eb6cdc1ca8fe",
            "non_temp": "1313271c-9eb5-41e1-8ac4-dde85c750d17",
        },
    },
    "Chile7": {
        "predio": "Predio Las Nieves",
        "thing_id": "0046f3eb-1543-430c-9e53-b7041f580d62",
        "properties": {
            "soil1_wet": "72307351-9227-454e-ad4e-c4be9b05fa38",
            "soil1_temp": "231eeb55-e3f5-4f19-98e0-3a7274736c82",
            "soil1_ec": "897252fa-8d3c-4842-be0d-311e7decf828",
            "air1_temp": "2790a2a1-dd59-40a8-8020-d9f64485e95e",
            "air1_humi": "5040ba1d-2c34-4552-aaa2-e360d9e20b18",
            "non_temp": "ea266cca-d836-4ea6-a46a-d09efb0af9cf",
        },
    },
    "Chile8": {
        "predio": "Predio INDEF",
        "thing_id": "54ddf55b-a471-4df9-b759-2226cf0ab921",
        "properties": {
            "soil1_wet": "b856708b-04e8-4e13-9bb1-1e13eb4725ed",
            "soil1_temp": "3a4d374e-7102-4d47-bedd-f10e03528246",
            "soil1_ec": "fdff112a-b5ee-40ed-8a12-5697cbf47662",
            "air1_temp": "6378e36c-1d18-4bd8-9e3d-888c97e5a10d",
            "air1_humi": "1b1ab899-1737-41c1-b48c-b197cb2fec4c",
            "non_temp": "26957f6f-2077-4d3b-929d-1f096d1b8571",
        },
    },
}

VARIABLES = ("soil1_wet", "soil1_temp", "soil1_ec", "air1_temp", "air1_humi", "non_temp")
UTC = timezone.utc
VENTANA = timedelta(hours=168)
TOLERANCIA = timedelta(minutes=15)
DIAS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")
VERDE, ROJO, AMARILLO, GRIS = "#238565", "#D54F55", "#E5AD2F", "#E5E8EC"
TINTA, SECUNDARIO, OCRE = "#222A2B", "#566164", "#946704"


class ErrorConsulta(RuntimeError):
    """Un historial no pudo verificarse. No se publica un diagnóstico parcial."""


class GestorToken:
    """Gestiona el token OAuth2 client_credentials en memoria con margen de 60 s."""

    def __init__(self, client_id: str, client_secret: str, organization_id: str = ""):
        self.client_id = client_id
        self.client_secret = client_secret
        self.organization_id = organization_id.strip()
        self._token: str | None = None
        self._expira_en: float = 0.0

    def obtener(self) -> str:
        ahora = time.monotonic()
        if self._token and self._expira_en > ahora + 60.0:
            return self._token
        cuerpo = urlencode({
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "audience": AUDIENCIA_AUTH,
        }).encode("utf-8")
        cabeceras = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
        }
        for intento in range(3):
            conexion = http.client.HTTPSConnection(HOST_AUTH, timeout=25)
            try:
                conexion.request("POST", RUTA_TOKEN, body=cuerpo, headers=cabeceras)
                respuesta = conexion.getresponse()
                estado = respuesta.status
                raw = respuesta.read()
                if estado == 200:
                    try:
                        datos = json.loads(raw)
                    except ValueError:
                        raise ErrorConsulta("Arduino Cloud devolvió un JSON inválido al autenticar.") from None
                    token = datos.get("access_token") if isinstance(datos, dict) else None
                    if not isinstance(token, str) or not token.strip():
                        raise ErrorConsulta("La respuesta de autenticación no contiene access_token.")
                    segundos = float(datos.get("expires_in", 0) or 0)
                    self._token = token.strip()
                    self._expira_en = time.monotonic() + segundos if segundos > 0 else 0.0
                    return self._token
                if estado in (400, 401):
                    raise RuntimeError(f"Arduino Cloud rechazó las credenciales (HTTP {estado}).")
                if estado == 403:
                    raise RuntimeError("Acceso denegado en autenticación Arduino Cloud (HTTP 403).")
                if estado not in (408, 429, 500, 502, 503, 504):
                    raise ErrorConsulta(f"Error HTTP {estado} al solicitar token.")
                problema = f"HTTP {estado}"
            except (OSError, http.client.HTTPException):
                problema = "fallo de conexión al autenticar"
            finally:
                conexion.close()
            if intento < 2:
                time.sleep(2 ** intento)
        raise ErrorConsulta(f"No se pudo obtener token tras tres intentos ({problema}).")


def iso_utc(fecha: datetime) -> str:
    return fecha.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def consultar_lote(gestor: GestorToken, peticiones: list[dict]) -> dict:
    """POST a batch_query_raw en Arduino Cloud."""
    token = gestor.obtener()
    cuerpo = json.dumps({"resp_version": 1, "requests": peticiones}).encode("utf-8")
    cabeceras = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    if gestor.organization_id:
        cabeceras["X-Organization"] = gestor.organization_id
    for intento in range(3):
        conexion = http.client.HTTPSConnection(HOST_AUTH, timeout=30)
        try:
            conexion.request("POST", RUTA_SERIES, body=cuerpo, headers=cabeceras)
            respuesta = conexion.getresponse()
            estado = respuesta.status
            raw = respuesta.read()
            if estado == 200:
                try:
                    return json.loads(raw)
                except ValueError:
                    raise ErrorConsulta("Arduino Cloud devolvió un JSON inválido en batch_query_raw.") from None
            if estado == 401:
                gestor._expira_en = 0.0
                if intento < 2:
                    token = gestor.obtener()
                    cabeceras["Authorization"] = f"Bearer {token}"
                    continue
                raise RuntimeError("Token rechazado por Arduino Cloud (HTTP 401).")
            if estado == 403:
                raise RuntimeError("Acceso denegado en batch_query_raw (HTTP 403). Revisa permisos u organización.")
            if estado not in (408, 429, 500, 502, 503, 504):
                raise ErrorConsulta(f"Error HTTP {estado} en batch_query_raw.")
            problema = f"HTTP {estado}"
        except (OSError, http.client.HTTPException):
            problema = "fallo de conexión con Arduino Cloud"
        finally:
            conexion.close()
        if intento < 2:
            time.sleep(2 ** intento)
    raise ErrorConsulta(f"batch_query_raw sin respuesta válida tras tres intentos ({problema}).")


def _particionar_ventana(inicio: datetime, corte: datetime, tramos_n: int = 7) -> list[tuple[datetime, datetime]]:
    paso = (corte - inicio) / tramos_n
    bloques = []
    for k in range(tramos_n):
        a = inicio + paso * k
        b = corte if k == tramos_n - 1 else inicio + paso * (k + 1)
        if b > a:
            bloques.append((a, b))
    return bloques


def historial_propiedad(
    gestor: GestorToken,
    estacion: str,
    variable: str,
    prop_id: str,
    inicio: datetime,
    corte: datetime,
    nivel: int = 0,
) -> set[datetime]:
    """Recupera timestamps únicos de observación en UTC para una propiedad en [inicio, corte]."""
    subventanas = _particionar_ventana(inicio, corte, tramos_n=7 if nivel == 0 else 2)
    peticiones = [
        {
            "q": f"property.{prop_id}",
            "from": iso_utc(a),
            "to": iso_utc(b),
            "sort": "ASC",
            "series_limit": SERIE_LIMITE,
        }
        for a, b in subventanas
    ]
    datos = consultar_lote(gestor, peticiones)
    respuestas = datos.get("responses") if isinstance(datos, dict) else None
    if not isinstance(respuestas, list):
        raise ErrorConsulta(f"Respuesta inválida para {estacion} / {variable}.")

    fechas: set[datetime] = set()
    for idx, (a, b) in enumerate(subventanas):
        resp = respuestas[idx] if idx < len(respuestas) else None
        if not isinstance(resp, dict):
            raise ErrorConsulta(f"Falta respuesta de tramo para {estacion} / {variable}.")
        estado = str(resp.get("status", "ok")).lower()
        if estado not in ("ok", ""):
            raise ErrorConsulta(f"Estado '{estado}' en {estacion} / {variable}.")
        conteo = int(resp.get("count_values", 0) or 0)
        tiempos = resp.get("times") or []
        if not isinstance(tiempos, list):
            raise ErrorConsulta(f"Campo times inválido en {estacion} / {variable}.")
        if conteo >= SERIE_LIMITE and nivel < 5 and (b - a).total_seconds() > 120:
            medio = a + (b - a) / 2
            fechas.update(historial_propiedad(gestor, estacion, variable, prop_id, a, medio, nivel + 1))
            fechas.update(historial_propiedad(gestor, estacion, variable, prop_id, medio, b, nivel + 1))
            continue
        for ts in tiempos:
            try:
                dt = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
                if dt.tzinfo is None:
                    raise ValueError
                dt = dt.astimezone(UTC)
            except (ValueError, TypeError):
                raise ErrorConsulta(f"Fecha inválida '{ts}' en {estacion} / {variable}.") from None
            if inicio <= dt <= corte:
                fechas.add(dt)
    return fechas


def historial_estacion(gestor: GestorToken, estacion: str, inicio: datetime, corte: datetime) -> list[datetime]:
    """Une las lecturas únicas de las 6 variables MIRAE de una estación."""
    union: set[datetime] = set()
    for var in VARIABLES:
        prop_id = ESTACIONES[estacion]["properties"].get(var)
        if not prop_id:
            continue
        union.update(historial_propiedad(gestor, estacion, var, prop_id, inicio, corte))
        time.sleep(0.15)
    return sorted(union)


def tramos(fechas, inicio, corte):
    """Cada laguna abarca el intervalo completo. Exactamente 15 min aún es continuo."""
    if not fechas:
        return [(inicio, corte, GRIS)]
    resultado = [(inicio, fechas[0], GRIS)]
    desde = fechas[0]
    for anterior, actual in zip(fechas, fechas[1:]):
        if actual - anterior > TOLERANCIA:
            resultado.extend([(desde, anterior, VERDE), (anterior, actual, ROJO)])
            desde = actual
    ultima = fechas[-1]
    if corte - ultima > TOLERANCIA:
        resultado.extend([(desde, ultima, VERDE), (ultima, corte, AMARILLO)])
    else:
        resultado.append((desde, corte, VERDE))
    return [(a, b, color) for a, b, color in resultado if b > a]


def duracion(intervalo):
    minutos, segundos = divmod(int(intervalo.total_seconds()), 60)
    if minutos == 15 and segundos:
        return f"15 min {segundos} s"
    horas, m = divmod(minutos, 60)
    d, h = divmod(horas, 24)
    return " ".join(f"{n} {u}" for n, u in ((d, "d"), (h, "h"), (m, "min")) if n) or "0 min"


def desfase(fecha):
    horas = int(fecha.utcoffset().total_seconds() / 3600)
    return f"UTC{horas:+d}".replace("-", "−")


def generar_png(datos, inicio, corte, zona, demo=False):
    """Dibuja las barras sobre un eje de tiempo real y rotula las fechas en Chile."""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from matplotlib.patches import Rectangle

    n_est = len(ESTACIONES)
    y_base = 214
    paso_y = 80
    y_fin_barras = y_base + paso_y * (n_est - 1) + 40
    y_dias = y_fin_barras + 32
    y_leyenda = y_dias + 82
    y_nota1 = y_leyenda + 61
    y_nota2 = y_nota1 + 32
    y_nota3 = y_nota2 + 32

    ancho, alto = 2048, y_nota3 + 37
    izq, der, derecha = 415, 1732, 1893
    f = Figure(figsize=(ancho / 100, alto / 100), dpi=100, facecolor="white")
    lienzo = FigureCanvasAgg(f)
    ax = f.add_axes([0, 0, 1, 1], xlim=(0, ancho), ylim=(alto, 0))
    ax.set_axis_off()

    def texto(x, y, cadena, px=21, color=TINTA, alinear="left", negrita=False):
        ax.text(x, y, cadena, fontsize=px * 0.72, color=color, ha=alinear, va="center",
                fontfamily="DejaVu Sans", fontweight="bold" if negrita else "normal", zorder=4)

    def rect(x, y, w, h, color):
        ax.add_patch(Rectangle((x, y), w, h, facecolor=color, linewidth=0, antialiased=False))

    def posicion(momento):
        return izq + (der - izq) * ((momento - inicio) / (corte - inicio))

    local_a, local_b = inicio.astimezone(zona), corte.astimezone(zona)
    huso = desfase(local_b)
    if local_a.utcoffset() != local_b.utcoffset():
        huso = f"{desfase(local_a)} a {huso}"
    texto(izq, 47, "Continuidad de envíos por estación MIRAE y predio", 36, negrita=True)
    texto(izq, 93, f"Últimos 7 días   ·   {local_a:%d/%m/%Y %H:%M:%S}  →  {local_b:%d/%m/%Y %H:%M:%S}"
                    f"   ·   Hora de Chile ({huso})", 22, SECUNDARIO)
    if demo:
        rect(64, 29, 304, 48, "#FFF1D5")
        texto(216, 53, "DATOS SIMULADOS", 21, OCRE, "center", True)
    texto(izq - 18, 151, "EQUIPO   /   PREDIO", 17, SECUNDARIO, "right", True)
    texto(derecha, 151, "ÚLTIMA LECTURA", 17, SECUNDARIO, "center", True)

    dias = [inicio]
    fecha = local_a.date() + timedelta(days=1)
    while fecha <= local_b.date():
        medianoche = datetime.combine(fecha, datetime.min.time(), tzinfo=zona).astimezone(UTC)
        if inicio < medianoche < corte:
            dias.append(medianoche)
        fecha += timedelta(days=1)
    dias.append(corte)
    for a, b in zip(dias, dias[1:]):
        centro = (posicion(a) + posicion(b)) / 2
        ancho_dia = posicion(b) - posicion(a)
        dia = a.astimezone(zona)
        if ancho_dia >= 68:
            nombre = DIAS[dia.weekday()]
            texto(centro, y_dias, nombre if ancho_dia > 119 else nombre[:3], 19, SECUNDARIO, "center")
            texto(centro, y_dias + 27, dia.strftime("%d/%m"), 19, SECUNDARIO, "center")
    for instante in dias:
        x = posicion(instante)
        ax.plot([x, x], [175, y_fin_barras], color="#BCC5C9", linewidth=0.8, alpha=0.52, zorder=2)
    ax.plot([1760, 1760], [175, y_fin_barras], color="#D8DDDF", linewidth=0.8)

    for i, estacion in enumerate(ESTACIONES):
        y = y_base + paso_y * i
        fechas = datos[estacion]
        predio = ESTACIONES[estacion]["predio"].removeprefix("Predio ")
        texto(izq - 18, y, f"{estacion}   |   {predio}", 21, TINTA, "right", True)
        for a, b, color in tramos(fechas, inicio, corte):
            x0, x1 = posicion(a), posicion(b)
            rect(x0, y - 23, x1 - x0, 46, color)
        if not fechas:
            texto((izq + der) / 2, y, "Sin registros en los últimos 7 días", 19, SECUNDARIO, "center")
            texto(derecha, y, "Sin registros", 21, SECUNDARIO, "center", True)
            continue
        if posicion(fechas[0]) - izq > 405:
            primera = fechas[0].astimezone(zona)
            texto((izq + posicion(fechas[0])) / 2, y, f"Sin registros hasta el {primera:%d/%m, %H:%M:%S}",
                  18, SECUNDARIO, "center")
        ultima = fechas[-1].astimezone(zona)
        demora = corte - fechas[-1]
        atraso = demora > TOLERANCIA
        texto(derecha, y - (19 if atraso else 11), ultima.strftime("%H:%M:%S"), 23,
              OCRE if atraso else VERDE, "center", True)
        texto(derecha, y + (5 if atraso else 14), ultima.strftime("%d/%m/%Y"), 17, SECUNDARIO, "center")
        if atraso:
            texto(derecha, y + 27, "Sin retorno · " + duracion(demora), 16, OCRE, "center")

    for x, color, etiqueta in [(izq, VERDE, "Lecturas continuas"), (654, ROJO, "Laguna entre lecturas"),
                                (930, AMARILLO, "Sin retorno tras la última lectura"),
                                (1320, GRIS, "Antes del primer registro del período")]:
        rect(x, y_leyenda, 26, 13, color)
        texto(x + 37, y_leyenda + 6, etiqueta, 19)
    n = sum(map(len, datos.values()))
    texto(izq, y_nota1, "Se marca el intervalo completo cuando pasan más de 15 min entre lecturas o desde la última hasta el corte.",
          18, SECUNDARIO)
    texto(izq, y_nota2, "El gris indica que aún no hay lecturas en el período. La hora de corte es la misma para las ocho estaciones.",
          18, SECUNDARIO)
    fuente = "Ejemplo con datos simulados" if demo else "Fuente: API Arduino Cloud (MIRAE)"
    total = f"{n:,}".replace(",", ".")
    texto(izq, y_nota3, f"{fuente}   ·   {total} lecturas únicas   ·   {n_est} estaciones   ·   168 horas   ·   Corte: "
                    f"{DIAS[local_b.weekday()].lower()} {local_b:%d/%m/%Y, %H:%M:%S} h", 18, SECUNDARIO)
    salida = io.BytesIO()
    lienzo.print_png(salida)
    return salida.getvalue()


def guardar(ruta, contenido):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=ruta.parent, delete=False) as f:
        tmp = Path(f.name)
    try:
        tmp.write_bytes(contenido)
        tmp.chmod((ruta.stat().st_mode & 0o777) if ruta.exists() else 0o644)
        tmp.replace(ruta)
    finally:
        tmp.unlink(missing_ok=True)


def ejemplo(inicio):
    """Datos ficticios para comprobar los cuatro colores en las 8 estaciones MIRAE."""
    datos = {}
    for i, estacion in enumerate(ESTACIONES):
        fechas = []
        for m in range(3 + i, 7 * 1440, 10):
            dia, minuto = divmod(m, 1440)
            if ((i == 0 and m < 2800) or
                (i == 1 and 1600 < m < 2100) or
                (i == 2 and m > 7 * 1440 - 900) or
                (i == 4 and dia == 3 and 400 < minuto < 900) or
                (i == 6 and m < 7 * 1440 - 2000) or
                (i == 7 and m == 7 * 1440)):
                continue
            fechas.append(inicio + timedelta(minutes=m))
        datos[estacion] = fechas
    return datos


ARCHIVO_CREDENCIALES = RAIZ / ".mirae_credenciales.local.json"


def _contar_chars(valor: str) -> str:
    n = len(valor.strip())
    return f"{n} carácter" if n == 1 else f"{n} caracteres"


def _cargar_credenciales_locales() -> dict:
    if not ARCHIVO_CREDENCIALES.is_file():
        return {}
    try:
        data = json.loads(ARCHIVO_CREDENCIALES.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _guardar_organizacion(org_id: str) -> None:
    """Guarda la organización solo si el usuario lo solicita."""
    payload = {"organization_id": org_id.strip()}
    guardar(ARCHIVO_CREDENCIALES, json.dumps(payload, indent=2).encode("utf-8"))


def _clave_admisible(valor: str) -> bool:
    return bool(valor) and valor.isascii() and valor.isprintable()


def _pedir_credenciales_ventana(ventana, inicial_org: str, pedir_org: bool):
    """Muestra el Client ID fijo y solicita el Client Secret con entrada oculta."""
    import tkinter as tk
    from tkinter import simpledialog, ttk

    class AccesoMIRAE(simpledialog.Dialog):
        def body(self, master):
            self.resizable(False, False)
            caja = ttk.Frame(master, padding=(18, 14, 18, 6))
            caja.pack(fill="both", expand=True)

            ttk.Label(caja, text="Client ID (solo lectura)", font="TkHeadingFont").pack(anchor="w")
            self.var_id = tk.StringVar(master=self, value=CLIENT_ID_MIRAE)
            self.entrada_id = ttk.Entry(
                caja, textvariable=self.var_id, state="readonly", width=44,
                exportselection=False, font="TkFixedFont",
            )
            self.entrada_id.pack(fill="x", pady=(4, 12))

            ttk.Label(caja, text="Client Secret", font="TkHeadingFont").pack(anchor="w")
            ttk.Label(
                caja,
                text="Copia la clave y pulsa Pegar o Ctrl+V.",
                foreground=SECUNDARIO,
            ).pack(anchor="w", pady=(4, 12))

            self.var_secret = tk.StringVar(master=self)
            self.var_org = tk.StringVar(master=self, value=inicial_org)
            self.var_guardar = tk.BooleanVar(master=self, value=False)

            def fila_campo(etiqueta, var, es_secreto=False):
                if etiqueta:
                    ttk.Label(caja, text=etiqueta).pack(anchor="w", pady=(6, 2))
                fila = ttk.Frame(caja)
                fila.pack(fill="x")
                entrada = ttk.Entry(
                    fila,
                    textvariable=var,
                    show="*" if es_secreto else "",
                    width=44,
                    exportselection=False,
                    font="TkFixedFont",
                )
                entrada.pack(side="left", fill="x", expand=True)

                def pegar(_ev=None, v=var, e=entrada):
                    try:
                        texto = self.clipboard_get().strip()
                    except (tk.TclError, UnicodeError):
                        texto = ""
                    # Reemplazar la entrada evita duplicar la clave al pegar dos veces.
                    v.set(texto)
                    if es_secreto:
                        if not texto:
                            self.estado.configure(
                                text="No hay texto para pegar. Vuelve a copiar la clave.",
                                foreground="#AD352E",
                            )
                        elif _clave_admisible(texto):
                            self.estado.configure(text=f"Clave pegada · {_contar_chars(texto)}", foreground=VERDE)
                    e.icursor("end")
                    e.xview_moveto(1)
                    e.focus_set()
                    return "break"

                def borrar(v=var, e=entrada):
                    v.set("")
                    e.focus_set()

                ttk.Button(fila, text="Pegar", width=8, command=pegar).pack(side="left", padx=(6, 3))
                ttk.Button(fila, text="Borrar", width=8, command=borrar).pack(side="left")

                if es_secreto:
                    for ev in ("<<Paste>>", "<Control-v>", "<Control-V>", "<Shift-Insert>"):
                        entrada.bind(ev, pegar)
                    for ev in ("<<Copy>>", "<<Cut>>"):
                        entrada.bind(ev, lambda _evento: "break")
                return entrada

            self.entrada_secret = fila_campo("", self.var_secret, es_secreto=True)
            self.estado = ttk.Label(caja, text="0 caracteres", foreground=SECUNDARIO)
            self.estado.pack(anchor="w", pady=(6, 2))
            ttk.Label(caja, text="La clave permanece oculta y el programa no la guarda.",
                      foreground=SECUNDARIO).pack(anchor="w", pady=(0, 4))
            if pedir_org:
                fila_campo("Organization ID (opcional)", self.var_org)
                ttk.Checkbutton(
                    caja,
                    text="Recordar solo la organización en este equipo",
                    variable=self.var_guardar,
                ).pack(anchor="w", pady=(10, 4))

            self.traza = self.var_secret.trace_add("write", self._actualizar)
            return self.entrada_secret

        def buttonbox(self):
            botones = ttk.Frame(self, padding=(18, 4, 18, 14))
            botones.pack(fill="x")
            self.btn_ok = ttk.Button(botones, text="Consultar", command=self.ok, state="disabled")
            self.btn_ok.pack(side="right")
            self._actualizar()
            ttk.Button(botones, text="Cancelar", command=self.cancel).pack(side="right", padx=8)
            self.bind("<Return>", self.ok)
            self.bind("<Escape>", self.cancel)

        def _actualizar(self, *_):
            secreto = self.var_secret.get().strip()
            self.btn_ok.configure(state="normal" if self.validate() else "disabled")
            if secreto and not _clave_admisible(secreto):
                self.estado.configure(text="Revisa la clave. Debe estar en una sola línea.", foreground="#AD352E")
            else:
                self.estado.configure(text=_contar_chars(secreto), foreground=VERDE if secreto else SECUNDARIO)

        def validate(self):
            # Enter también llama a validate, incluso si Consultar está desactivado.
            return _clave_admisible(self.var_secret.get().strip())

        def apply(self):
            self.result = (
                self.var_secret.get().strip(),
                self.var_org.get().strip(),
                bool(self.var_guardar.get()),
            )

        def cancel(self, evento=None):
            self.var_secret.trace_remove("write", self.traza)
            self.var_secret.set("")
            super().cancel(evento)

    return AccesoMIRAE(ventana, "MIRAE · Comunicación de estaciones").result


def _clave_consola_windows() -> str | None:
    """Alternativa para Windows si no hay Tk o se usa --consola."""
    import msvcrt
    print("Pega tu Client Secret con Ctrl+V o clic derecho. Enter confirma y Esc cancela.")
    caracteres = []
    try:
        while True:
            valor = "".join(caracteres)
            mascara = "*" * min(len(caracteres), 24)
            print(f"\r{mascara:<24}  {_contar_chars(valor):<20}", end="", flush=True)
            tecla = msvcrt.getwch()  # Lee solo la consola activa, sin mostrar la entrada.
            if tecla in ("\r", "\n"):
                return valor.strip()
            if tecla == "\x1b":
                return None
            if tecla == "\x03":
                raise KeyboardInterrupt
            if tecla in ("\x00", "\xe0"):
                msvcrt.getwch()  # Segunda parte de una tecla de función.
            elif tecla == "\b":
                if caracteres:
                    caracteres.pop()
            elif tecla == "\x15":  # Ctrl+U
                caracteres.clear()
            elif tecla == "\x16":
                print("\nUsa clic derecho para pegar en esta consola.")
            elif tecla.isprintable():
                caracteres.append(tecla)
    finally:
        print()


def _pedir_clave_consola() -> str | None:
    print(f"Client ID de MIRAE: {CLIENT_ID_MIRAE}", flush=True)
    if os.name == "nt" and sys.stdin and sys.stdin.isatty() and sys.stdin is sys.__stdin__:
        clave = _clave_consola_windows()
    else:
        # No permitir que getpass recurra a lectura visible si falta una terminal.
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            try:
                clave = getpass.getpass("Pega tu Client Secret de MIRAE y pulsa Enter (entrada oculta): ")
            except (getpass.GetPassWarning, EOFError, OSError):
                raise RuntimeError("Abre el programa desde una terminal que admita entrada oculta.") from None
    if clave is None:
        return None
    clave = clave.strip()
    if not _clave_admisible(clave):
        raise RuntimeError("Ingresa un Client Secret válido de una sola línea.")
    print(f"Clave recibida · {_contar_chars(clave)}.")
    return clave


def pedir_credenciales(args, ventana=None):
    locales = _cargar_credenciales_locales()
    org_id = (os.environ.get("MIRAE_ORG_ID") or locales.get("organization_id") or "").strip()

    if args.solo_guardadas:
        # Una clave antigua vinculada a otra aplicación no sirve para este Client ID.
        client_secret = os.environ.get("MIRAE_CLIENT_SECRET", "").strip()
        if not client_secret and locales.get("client_id", CLIENT_ID_MIRAE) == CLIENT_ID_MIRAE:
            client_secret = (locales.get("client_secret") or "").strip()
        if not client_secret:
            raise RuntimeError("Define MIRAE_CLIENT_SECRET para usar --solo-guardadas.")
    elif ventana is not None and not args.consola:
        res = _pedir_credenciales_ventana(ventana, org_id, args.pedir_org)
        if res is None:
            return None
        client_secret, org_id, guardar_local = res
        if guardar_local:
            _guardar_organizacion(org_id)
    else:
        client_secret = _pedir_clave_consola()
        if client_secret is None:
            return None
        if not org_id and args.pedir_org:
            org_id = input("Organization ID (opcional, Enter para omitir): ").strip()

    return GestorToken(CLIENT_ID_MIRAE, client_secret, org_id)


def actualizar(args, zona, gestor):
    corte = datetime.now(UTC).replace(microsecond=0)
    inicio = corte - VENTANA
    destino = EJEMPLO if args.demo else IMAGEN
    if args.demo:
        datos = ejemplo(inicio)
    else:
        datos = {}
        for estacion in ESTACIONES:
            print(f"Consultando {estacion}...", flush=True)
            datos[estacion] = historial_estacion(gestor, estacion, inicio, corte)
            print(f"  {len(datos[estacion])} lecturas únicas.", flush=True)
    png = generar_png(datos, inicio, corte, zona, args.demo)
    guardar(destino, png)
    return destino


def ejecutar(args, ventana=None):
    try:
        zona = ZoneInfo("America/Santiago")
        import matplotlib
        matplotlib.use("Agg")
    except (ZoneInfoNotFoundError, ImportError):
        raise RuntimeError("Instala las dependencias con python -m pip install matplotlib tzdata") from None
    gestor = None if args.demo else pedir_credenciales(args, ventana)
    if not args.demo and gestor is None:
        return None
    if not args.cada_minutos:
        return actualizar(args, zona, gestor)
    while True:
        try:
            destino = actualizar(args, zona, gestor)
            print(f"Informe actualizado a las {datetime.now(zona):%H:%M:%S} en {destino}")
        except ErrorConsulta as exc:
            print(f"{exc} Se conserva el informe anterior.", file=sys.stderr)
        print(f"Próxima consulta en {args.cada_minutos} min. Para terminar, presiona Ctrl+C.", flush=True)
        time.sleep(args.cada_minutos * 60)


def abrir_ventana():
    try:
        import tkinter as tk
    except ImportError:
        return None
    try:
        raiz = tk.Tk()
        raiz.withdraw()
        return raiz
    except tk.TclError:
        return None


def mostrar_png(ventana, ruta):
    """Muestra el PNG completo y lo ajusta al tamaño de la ventana."""
    import tkinter as tk
    from PIL import Image, ImageTk

    with Image.open(ruta) as png:
        imagen = png.convert("RGB")

    ancho, alto = ventana.winfo_screenwidth(), ventana.winfo_screenheight()

    def ajustar(w, h):
        escala = min(w / imagen.width, h / imagen.height)
        return max(1, round(imagen.width * escala)), max(1, round(imagen.height * escala))

    w, h = ajustar(min(imagen.width, ancho * 0.94), alto * 0.85)
    ventana.title("MIRAE · Comunicación de estaciones")
    ventana.geometry(f"{w}x{h}+{(ancho - w) // 2}+{(alto - h) // 2}")
    cuadro = tk.Label(ventana, bg="white", bd=0, highlightthickness=0)
    cuadro.place(relwidth=1, relheight=1)

    def mostrar(tamano):
        if getattr(cuadro, "tamano", None) != tamano:
            foto = ImageTk.PhotoImage(imagen.resize(tamano), master=ventana)
            cuadro.configure(image=foto)
            cuadro.foto = foto  # Tk necesita conservar la referencia mientras se ve la imagen.
            cuadro.tamano = tamano

    mostrar((w, h))
    cuadro.bind("<Configure>", lambda evento: mostrar(ajustar(evento.width, evento.height)))
    ventana.protocol("WM_DELETE_WINDOW", ventana.quit)
    ventana.bind("<Escape>", lambda _evento: ventana.quit())
    ventana.deiconify()
    ventana.lift()
    ventana.attributes("-topmost", True)
    ventana.after(400, lambda: ventana.attributes("-topmost", False))
    ventana.mainloop()


def abrir_imagen(ruta, ventana=None):
    """Usa la ventana de MIRAE si está disponible y el visor del sistema como respaldo."""
    raiz = ventana if ventana is not None else abrir_ventana()
    if raiz is not None:
        import tkinter as tk
        try:
            mostrar_png(raiz, ruta)
            return
        except (ImportError, OSError, RuntimeError, ValueError, tk.TclError) as exc:
            print(f"Aviso: se usará el visor del sistema. {exc}", file=sys.stderr)
        finally:
            if ventana is None:
                raiz.destroy()

    try:
        if os.name == "nt":
            os.startfile(str(ruta))
        else:
            comando = "open" if sys.platform == "darwin" else "xdg-open"
            subprocess.Popen([comando, str(ruta)])
    except OSError as exc:
        print(f"Aviso: no se pudo abrir la imagen guardada. {exc}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="Continuidad de las ocho estaciones MIRAE en las últimas 168 horas.")
    parser.add_argument("--demo", action="store_true", help="Crea un ejemplo aparte sin acceso a Arduino Cloud.")
    parser.add_argument("--cada-minutos", type=int, metavar="N", help="Repite la actualización cada N minutos.")
    parser.add_argument("--consola", action="store_true", help="Pide el Client Secret en la consola, sin ventana.")
    parser.add_argument("--pedir-org", action="store_true", help="Permite ingresar el Organization ID opcional.")
    parser.add_argument("--solo-guardadas", action="store_true",
                        help="Usa el Client ID fijo y MIRAE_CLIENT_SECRET sin pedir credenciales.")
    parser.add_argument("--borrar-credenciales", action="store_true", help="Elimina el archivo local de credenciales y sale.")
    args = parser.parse_args()
    if args.cada_minutos is not None and (args.cada_minutos < 1 or args.demo):
        parser.error("--cada-minutos requiere un entero positivo y no se usa con --demo.")
    if args.borrar_credenciales:
        ARCHIVO_CREDENCIALES.unlink(missing_ok=True)
        print("Credenciales locales eliminadas.")
        return 0
    ventana = None
    usar_ventana = (os.name == "nt" or sys.platform == "darwin" or not sys.stdin or not sys.stdin.isatty())
    if usar_ventana and not (args.consola or args.demo or args.solo_guardadas):
        try:
            import tkinter as tk
            raiz = tk.Tk()
            raiz.withdraw()
            ventana = raiz
        except Exception:
            ventana = None
    try:
        destino = ejecutar(args, ventana)
        if destino is None:
            print("Consulta cancelada.")
            return 0
        print(f"Imagen guardada en\n{destino}")
        abrir_imagen(destino, ventana)
        return 0
    except (RuntimeError, OSError, ValueError, ImportError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nPrograma detenido.")
        return 0 if args.cada_minutos else 130
    finally:
        if ventana is not None:
            ventana.destroy()


if __name__ == "__main__":
    sys.exit(main())
