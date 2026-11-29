import calendar
import csv
import math
import os
import re
import sys
from bisect import bisect_left, bisect_right
import tkinter as tk
from datetime import date, datetime, timedelta
from tkinter import ttk, messagebox, filedialog

import customtkinter as ctk

import db

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

CELESTE = "#00ABEC"
TURQUESA = "#00C2C7"
TURQUESA_HOVER = "#00A3A8"
AZUL_OSCURO = "#00608F"
CELESTE_CLARO = "#E0F6FD"
MENU_HOVER = "#0A7AB0"
BLANCO = "#FFFFFF"
GRIS = "#F3F8FB"
FILA_ALTERNA = "#F4FAFD"
BORDE = "#CFE3EE"
TEXTO = "#1F2D3D"
TEXTO2 = "#5F7385"
PLOMO = "#8A98A6"
VERDE = "#2EAA6B"
ROJO = "#E04F5F"
AMARILLO = "#D98E0B"

HOVER = {
    CELESTE: AZUL_OSCURO,
    TURQUESA: TURQUESA_HOVER,
    AZUL_OSCURO: TURQUESA,
    VERDE: "#23905A",
    ROJO: "#C23B4A",
    CELESTE_CLARO: "#C8EBF8"
}

FUENTE = "Arial"

TIPOS_DONANTE = ["Persona natural", "Empresa privada", "Institución pública"]
TIPOS_DONACION = ["Dinero", "Artículos"]
ESTADOS = ["En curso", "En sucursal", "Despachada"]
METODOS_PAGO = ["QR", "Efectivo"]
MONEDAS = ["Bolivianos", "Dólares", "Otros"]
UNIDADES = ["Unidad", "Caja", "Bolsa", "Kg", "Litro", "Paquete"]
CATEGORIAS = ["Víveres", "Ropa", "Medicamentos",
              "Juguetes", "Útiles escolares", "OTROS"]
PERIODOS = ["Todo el tiempo", "Hoy", "Últimos 7 días", "Este mes"]
SIN_SEDE = "(Sin sede)"

# Deben coincidir con el ENUM rol_permisos.permiso de schema.sql
PERMISOS = {
    "ver_reportes": "Ver reportes",
    "registrar_donacion": "Registrar donaciones",
    "ver_donaciones": "Ver donaciones",
    "editar_donacion": "Editar donaciones",
    "cambiar_estado": "Cambiar estado / despachar",
    "eliminar_donacion": "Eliminar donaciones",
    "ver_donantes": "Ver donantes",
    "editar_donante": "Editar donantes",
    "eliminar_donante": "Eliminar donantes",
    "ver_movimientos": "Ver movimientos",
    "exportar": "Exportar reportes y CSV",
    "configuracion": "Configuración de roles y usuarios",
}
ROL_ADMIN = 1  # tiene todos los permisos y no se puede modificar

NOMBRES_SEDES = ["La Paz", "Santa Cruz", "Cochabamba", "Oruro", "Sucre",
                 "Tarija", "Potosí", "El Alto"]

MOTIVO_MIN = 5
CLAVE_MIN = 8
MAX_FILAS = 100

# Tamaños máximos: deben coincidir con las columnas de la base de datos.
LARGOS = {
    "Nombre": 30,
    "Apellido paterno": 30,
    "Apellido materno": 30,
    "Teléfono": 20,
    "Correo": 120,
    "Dirección": 200,
    "Detalles de donación": 500,
    "Moneda": 40,
    "Producto": 120,
    "Observación": 500,
    "Destino": 500,
    "Motivo": 500,
    "Usuario": 20,
    "Nombre completo": 100,
    "Nombre del rol": 40,
    "Descripción": 200
}
MONTO_MAX = 999999999999.99
CANTIDAD_MAX = 4294967295

COLOR_ESTADO = {
    "En curso": AMARILLO,
    "En sucursal": AZUL_OSCURO,
    "Despachada": VERDE
}

COLUMNAS_DONACIONES = ("ID", "Comprobante", "Donante", "Fecha", "Hora",
                       "Tipo", "Detalle", "Estado", "ODS", "Editada")
COLUMNAS_MOVIMIENTOS = ("ID salida", "Comprobante", "Donante", "Tipo",
                        "Detalle", "Sede", "Destino", "Fecha", "Hora",
                        "Cantidad")

ODS = {
    1: ("Fin de la pobreza",
        "Poner fin a la pobreza en todas sus formas en todo el mundo.",
        "Las donaciones de dinero y de ropa ayudan a que los niños y "
        "las familias en situación vulnerable cubran sus necesidades "
        "básicas."),
    2: ("Hambre cero",
        "Poner fin al hambre, lograr la seguridad alimentaria y mejorar "
        "la nutrición.",
        "Las donaciones de víveres permiten que los niños reciban "
        "alimentación todos los días."),
    3: ("Salud y bienestar",
        "Garantizar una vida sana y promover el bienestar de todos "
        "en todas las edades.",
        "Los medicamentos y los juguetes donados ayudan a la salud "
        "física y emocional de los niños."),
    4: ("Educación de calidad",
        "Garantizar una educación inclusiva, equitativa y de calidad.",
        "Los útiles escolares donados ayudan a que los niños puedan "
        "estudiar y seguir en la escuela."),
    10: ("Reducción de las desigualdades",
         "Reducir la desigualdad dentro de los países y entre ellos.",
         "Aldeas Infantiles SOS apoya a niños y jóvenes que se quedaron "
         "sin cuidado familiar para que tengan las mismas "
         "oportunidades que los demás."),
    16: ("Paz, justicia e instituciones sólidas",
         "Promover sociedades pacíficas e instituciones eficaces y "
         "transparentes. La meta 16.2 busca poner fin al maltrato y a "
         "la explotación de la niñez.",
         "El sistema entrega comprobantes y guarda un registro de "
         "quién recibe y quién despacha cada donación (transparencia)."),
    17: ("Alianzas para lograr los objetivos",
         "Fortalecer las alianzas entre gobiernos, empresas y sociedad "
         "para cumplir los objetivos.",
         "Las empresas e instituciones que donan son aliados de "
         "Aldeas Infantiles SOS.")
}

ODS_POR_DONACION = [1, 2, 3, 4, 17]

CATEGORIA_ODS = {
    "Ropa": 1,
    "Víveres": 2,
    "Medicamentos": 3,
    "Juguetes": 3,
    "Útiles escolares": 4,
    "OTROS": 1
}

ODS_DINERO = 1

ETIQ_DONANTE = {
    "nombre": "Nombre",
    "apellido_paterno": "Apellido paterno",
    "apellido_materno": "Apellido materno",
    "tipo_donante": "Tipo de donante",
    "telefono": "Teléfono",
    "correo": "Correo",
    "direccion": "Dirección"
}

ETIQ_DINERO = {
    "monto": "Monto",
    "moneda": "Moneda",
    "metodo_pago": "Método de pago"
}

ETIQ_ARTICULO = {
    "producto": "Producto",
    "categoria": "Categoría",
    "cantidad": "Cantidad",
    "unidad": "Unidad",
    "observacion": "Observación"
}

MEDIDAS = {
    "peso": {
        "Kg": 1,
        "Gramo": 0.001,
        "Libra": 0.4536,
        "Arroba (11.5 kg)": 11.5,
        "Quintal (46 kg)": 46
    },
    "volumen": {
        "Litro": 1,
        "Mililitro": 0.001,
        "Galón": 3.785,
        "Botellón (20 L)": 20
    },
    "unidad": {
        "Unidad": 1,
        "Docena": 12
    }
}

BASE = {"peso": "kg", "volumen": "L", "unidad": "unid."}

VIVERES = {
    "Arroz": ("peso", 0.10),
    "Azúcar": ("peso", 0.03),
    "Fideo": ("peso", 0.08),
    "Harina": ("peso", 0.10),
    "Lentejas / menestras": ("peso", 0.04),
    "Avena": ("peso", 0.04),
    "Papa": ("peso", 0.25),
    "Sal": ("peso", 0.005),
    "Agua (beber y cocinar)": ("volumen", 3.0),
    "Aceite": ("volumen", 0.025),
    "Leche": ("volumen", 0.25),
    "Huevos": ("unidad", 0.5),
    "Atún / conserva (lata)": ("unidad", 0.5)
}

ROPA = {
    "Polera": 2,
    "Pantalón": 2,
    "Vestido / falda": 2,
    "Chompa / suéter": 1,
    "Chamarra": 1,
    "Zapatos (par)": 1,
    "Medias (par)": 3,
    "Ropa interior": 3,
    "Pijama": 1,
    "Frazada": 1,
    "Uniforme escolar (juego)": 1,
    "Gorro y guantes (juego)": 1
}

MEDICAMENTOS = {
    "Paracetamol (tableta)": 10,
    "Ibuprofeno (tableta)": 10,
    "Amoxicilina (cápsula)": 21,
    "Antigripal (tableta)": 12,
    "Antiparasitario (tableta)": 3,
    "Vitamina C (tableta)": 30,
    "Suero oral (sobre)": 3,
    "Jarabe para la tos (frasco)": 1,
    "Alcohol (frasco)": 1,
    "Gasas (unidad)": 10,
    "Vendas (unidad)": 3,
    "Curitas (unidad)": 10
}

CATEGORIAS_CATALOGO = ["Víveres", "Ropa", "Medicamentos"]
CATEGORIAS_ENTERAS = ("Ropa", "Medicamentos")


def productos_catalogo(categoria):
    if categoria == "Víveres":
        return list(dict.fromkeys([*VIVERES.keys(), "OTROS"]))
    if categoria == "Ropa":
        return list(dict.fromkeys([*ROPA.keys(), "OTROS"]))
    if categoria == "Medicamentos":
        return list(dict.fromkeys([*MEDICAMENTOS.keys(), "OTROS"]))
    return []


def tipo_medida(categoria, producto):
    if categoria == "Víveres":
        return VIVERES.get(producto, ("unidad", 0))[0]
    return "unidad"


def unidades_catalogo(categoria, producto):
    unidades = list(MEDIDAS[tipo_medida(categoria, producto)].keys())
    if "Unidad" not in unidades:
        unidades.append("Unidad")
    return unidades


# Cache en memoria: se llena al abrir la app desde MySQL (XAMPP) y se
# mantiene sincronizada con cada guardado. Empiezan vacías: no hay datos
# dentro del código.
donantes = []
donaciones = []
donaciones_dinero = []
donaciones_articulos = []
comprobantes = []
sedes = []
sedes_has_donaciones = []
salidas_donaciones = []
ediciones = []
USUARIOS = {}
roles = []


# ======================================================================
# Sesión actual y auditoría
# ======================================================================
SESION = {"usuario": "", "nombre": "", "rol": ""}

ACCIONES_AUDITORIA = ["Inicio de sesión", "Intento fallido",
                      "Cierre de sesión", "Creación", "Edición",
                      "Cambio de estado", "Eliminación", "Exportación"]
ACCION_EDICION = {"Edición": "Edición", "Edición automática": "Edición",
                  "Eliminación": "Eliminación",
                  "Cambio de estado": "Cambio de estado",
                  "Creación": "Creación"}
COLOR_ACCION = {"Inicio de sesión": VERDE, "Intento fallido": ROJO,
                "Cierre de sesión": PLOMO, "Creación": AZUL_OSCURO,
                "Edición": AMARILLO, "Cambio de estado": TURQUESA_HOVER,
                "Eliminación": ROJO, "Exportación": CELESTE}


def _auditar(cur, accion, modulo, detalle, usuario=None, nombre=None,
             rol=None):
    """Guarda un evento de auditoría dentro de la transacción en curso."""
    ahora = datetime.now()
    usuario = SESION["usuario"] if usuario is None else usuario
    nombre = SESION["nombre"] if not nombre else nombre
    rol = SESION["rol"] if rol is None else rol
    cur.execute(
        "INSERT INTO auditoria (usuario, nombre, rol, accion, modulo, "
        "detalle, fecha, hora) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
        (usuario[:20], (nombre or "")[:120], rol[:40], accion, modulo[:40],
         detalle, ahora.date(), ahora.strftime("%H:%M:%S")))


def registrar_auditoria(accion, modulo, detalle, usuario=None, nombre=None,
                        rol=None):
    """Registra un evento suelto (ingreso, salida, exportación...).
    Nunca interrumpe el programa si la base falla."""
    try:
        with db.transaccion() as cur:
            _auditar(cur, accion, modulo, detalle, usuario, nombre, rol)
    except (ValueError, db.ErrorConexion):
        pass


def consultar_auditoria(limite=5000):
    return db.consultar(
        "SELECT idauditoria, fecha, hora, usuario, nombre, rol, accion, "
        "modulo, detalle FROM auditoria ORDER BY idauditoria DESC "
        "LIMIT %s", (limite,))


# ======================================================================
# Filtros de escritura: cada campo solo acepta los caracteres que pide
# ======================================================================
LETRAS = "A-Za-zÁÉÍÓÚÜÑáéíóúüñ"
PATRONES = {
    # Solo letras (con tilde, ñ, ü) y espacios simples; sin espacio inicial
    "nombre": f"(?! )(?!.*  )[{LETRAS} ]*",
    "telefono": r"\d*",
    "correo": r"[A-Za-z0-9._%+@-]*",
    "direccion": f"(?! )(?!.*  )[{LETRAS}0-9 .,#/°-]*",
    "texto": f"(?! )(?!.*  )[{LETRAS}0-9 .,;:()/¡!¿?%#+&\"'°-]*",
    "monto": r"\d{0,12}(?:[.,]\d{0,2})?",
    "entero": r"\d*",
    "usuario": r"[A-Za-z0-9._-]*",
    "fecha": r"[0-9/]*",
}
MAXIMOS = {"nombre": 30, "telefono": 12, "correo": 120, "direccion": 200,
           "texto": 500, "monto": 15, "entero": 10, "usuario": 20,
           "fecha": 10}


def texto_permitido(tipo, texto, maximo=None):
    maximo = maximo or MAXIMOS.get(tipo)
    if maximo and len(texto) > maximo:
        return False
    if tipo == "correo" and texto.count("@") > 1:
        return False
    return re.fullmatch(PATRONES[tipo], texto) is not None


FILTRO_DONANTE = {"nombre": "nombre", "apellido_paterno": "nombre",
                  "apellido_materno": "nombre", "telefono": "telefono",
                  "correo": "correo", "direccion": "direccion"}


# ======================================================================
# Cálculos para el plano cartesiano de Reportes
# ======================================================================
MESES_CORTOS = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago",
                "Sep", "Oct", "Nov", "Dic"]
DIAS_CORTOS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
METRICAS = ["Cantidad de donaciones", "Dinero (Bs)", "Dinero (USD)",
            "Artículos recibidos"]
UNIDAD_METRICA = {"Cantidad de donaciones": "Donaciones",
                  "Dinero (Bs)": "Bolivianos (Bs)",
                  "Dinero (USD)": "Dólares (USD)",
                  "Artículos recibidos": "Artículos"}
RANGOS = ["Últimos 7 días", "Últimos 14 días", "Últimos 30 días",
          "Últimos 90 días", "Este mes", "Este año", "Últimos 12 meses",
          "Personalizado"]
AGRUPACIONES = ["Automático", "Día", "Semana", "15 días", "Mes", "Año"]
ORDEN_MODOS = ["Día", "Semana", "15 días", "Mes", "Año"]
COMPARACIONES = ["Sin comparación", "Periodo anterior",
                 "Mismo periodo del año anterior", "Fechas personalizadas"]
MAX_TRAMOS = 60


def sumar_meses(fecha, n):
    mes = fecha.month - 1 + n
    anio = fecha.year + mes // 12
    mes = mes % 12 + 1
    dia = min(fecha.day, calendar.monthrange(anio, mes)[1])
    return fecha.replace(year=anio, month=mes, day=dia)


def inicio_tramo(inicio, modo, k):
    if modo == "Día":
        return inicio + timedelta(days=k)
    if modo == "Semana":
        return inicio + timedelta(days=7 * k)
    if modo == "15 días":
        return inicio + timedelta(days=15 * k)
    if k == 0:
        return inicio
    if modo == "Mes":
        return sumar_meses(inicio.replace(day=1), k)
    return date(inicio.year + k, 1, 1)


def tramos_entre(inicio, fin, modo):
    """Divide [inicio, fin] en tramos consecutivos [(desde, hasta)]."""
    tramos, k = [], 0
    while inicio_tramo(inicio, modo, k) <= fin:
        a = inicio_tramo(inicio, modo, k)
        b = min(inicio_tramo(inicio, modo, k + 1) - timedelta(days=1), fin)
        tramos.append((a, b))
        k += 1
    return tramos


def tramos_desde(inicio, cantidad, modo):
    return [(inicio_tramo(inicio, modo, k),
             inicio_tramo(inicio, modo, k + 1) - timedelta(days=1))
            for k in range(cantidad)]


def rango_principal(opcion, hoy):
    if opcion.startswith("Últimos") and "días" in opcion:
        dias = int(opcion.split()[1])
        return hoy - timedelta(days=dias - 1), hoy
    if opcion == "Este mes":
        return hoy.replace(day=1), hoy
    if opcion == "Este año":
        return hoy.replace(month=1, day=1), hoy
    return sumar_meses(hoy, -12) + timedelta(days=1), hoy  # 12 meses


def modo_automatico(a, b):
    dias = (b - a).days + 1
    if dias <= 31:
        return "Día"
    if dias <= 120:
        return "Semana"
    if dias <= 800:
        return "Mes"
    return "Año"


def parse_fecha(texto):
    try:
        return datetime.strptime(texto.strip(), "%d/%m/%Y").date()
    except ValueError:
        return None


def fecha_texto(f):
    return f.strftime("%d/%m/%Y")


def etiqueta_rango(a, b):
    return f"{fecha_texto(a)} – {fecha_texto(b)}"


def etiqueta_tramo(a, b, modo):
    if modo == "Día":
        return fecha_texto(a)
    if modo == "Mes":
        return f"{MESES_CORTOS[a.month - 1]} {a.year}"
    if modo == "Año":
        return str(a.year)
    return f"{a.strftime('%d/%m')} – {b.strftime('%d/%m/%Y')}"


def etiqueta_eje(a, modo):
    if modo == "Mes":
        return f"{MESES_CORTOS[a.month - 1]} {a.year}"
    if modo == "Año":
        return str(a.year)
    return a.strftime("%d/%m")


def escala_bonita(maximo, entero=False, divisiones=5):
    """Devuelve (tope, paso) con números redondos para el eje Y."""
    if maximo <= 0:
        return (4, 1) if entero else (100, 25)
    bruto = maximo / divisiones
    mag = 10 ** math.floor(math.log10(bruto))
    paso = mag
    for m in (1, 2, 2.5, 5, 10):
        paso = m * mag
        if entero and (paso < 1 or paso != int(paso)):
            continue
        if paso >= bruto:
            break
    if entero:
        paso = max(1, int(round(paso)))
    tope = math.ceil(maximo / paso - 1e-9) * paso
    return tope, paso


def formato_corto(v):
    if abs(v) >= 1_000_000:
        return f"{v / 1_000_000:.1f}M"
    if abs(v) >= 10_000:
        return f"{v / 1000:.0f}k"
    if abs(v) >= 1000:
        return f"{v / 1000:.1f}k"
    return str(int(v)) if float(v).is_integer() else f"{v:.1f}"


def formato_valor(v, metrica):
    if metrica in ("Dinero (Bs)", "Dinero (USD)"):
        return f"{v:,.2f}"
    return f"{int(round(v)):,}"


def variacion(actual, previo):
    """(diferencia, porcentaje o None si el anterior era 0)."""
    dif = actual - previo
    return dif, (dif / previo * 100 if previo else None)


def texto_variacion(actual, previo):
    if previo is None:
        return "", TEXTO2
    if not previo and not actual:
        return "= sin cambios", TEXTO2
    if not previo:
        return "▲ nuevo (antes 0)", VERDE
    pct = (actual - previo) / previo * 100
    if abs(pct) < 0.05:
        return "= sin cambios", TEXTO2
    return (f"▲ {pct:.1f}% vs periodo anterior", VERDE) if pct > 0 else \
           (f"▼ {abs(pct):.1f}% vs periodo anterior", ROJO)


def agregador_metrica(metrica):
    """Devuelve f(desde, hasta) -> (valor de la métrica, nº de donaciones)."""
    dinero = {x["donaciones_iddonacion"]: x for x in donaciones_dinero}
    articulos = {x["donaciones_iddonacion"]: x for x in donaciones_articulos}
    pares = []
    for d in donaciones:
        i = d["iddonacion"]
        if metrica == "Cantidad de donaciones":
            v = 1
        elif metrica == "Dinero (Bs)":
            x = dinero.get(i)
            v = x["monto"] if x and x["moneda"] == "Bolivianos" else 0
        elif metrica == "Dinero (USD)":
            x = dinero.get(i)
            v = x["monto"] if x and x["moneda"] == "Dólares" else 0
        else:
            x = articulos.get(i)
            v = x["cantidad"] if x else 0
        pares.append((d["fecha"], v))
    pares.sort(key=lambda p: p[0])
    fechas = [p[0] for p in pares]
    acum = [0]
    for _, v in pares:
        acum.append(acum[-1] + v)

    def suma(a, b):
        i, j = bisect_left(fechas, a), bisect_right(fechas, b)
        return round(acum[j] - acum[i], 2), j - i
    return suma


def donaciones_entre(a, b):
    return [d for d in donaciones if a <= d["fecha"] <= b]


def periodo_anterior(periodo):
    """Donaciones del periodo equivalente anterior (None si no aplica)."""
    hoy = datetime.now().date()
    if periodo == "Hoy":
        ayer = hoy - timedelta(days=1)
        return donaciones_entre(ayer, ayer)
    if periodo == "Últimos 7 días":
        return donaciones_entre(hoy - timedelta(days=13),
                                hoy - timedelta(days=7))
    if periodo == "Este mes":
        ini = sumar_meses(hoy.replace(day=1), -1)
        fin = ini.replace(day=min(hoy.day,
                                  calendar.monthrange(ini.year,
                                                      ini.month)[1]))
        return donaciones_entre(ini, fin)
    return None


# ======================================================================
# Fondo del login: foto propia (fondo_login.jpg/png) o ilustración
# ======================================================================
_FONDO_BASE = {"img": None}


def _ilustracion_fondo():
    from PIL import Image, ImageDraw, ImageFilter
    W, H, K = 1600, 900, 2
    w, h = W * K, H * K

    def mezcla(c1, c2, t):
        return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))

    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    cielo = [(0.0, (30, 144, 214)), (0.45, (124, 203, 240)),
             (0.68, (255, 243, 209))]
    for y in range(h):
        t = y / h
        for (t1, c1), (t2, c2) in zip(cielo, cielo[1:]):
            if t1 <= t <= t2:
                color = mezcla(c1, c2, (t - t1) / (t2 - t1))
                break
        else:
            color = cielo[-1][1]
        d.line([(0, y), (w, y)], fill=color)

    # Sol con resplandor
    brillo = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(brillo)
    sx, sy, sr = int(w * 0.80), int(h * 0.27), int(h * 0.07)
    bd.ellipse([sx - sr * 3, sy - sr * 3, sx + sr * 3, sy + sr * 3],
               fill=(255, 236, 150, 120))
    brillo = brillo.filter(ImageFilter.GaussianBlur(sr))
    img = Image.alpha_composite(img.convert("RGBA"), brillo)
    d = ImageDraw.Draw(img)
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 226, 122))

    def nube(cx, cy, s):
        for dx, dy, r in ((-1.2, 0.2, 0.7), (-0.4, -0.3, 0.95),
                          (0.5, -0.1, 0.85), (1.3, 0.2, 0.65),
                          (0, 0.35, 1.0)):
            d.ellipse([cx + dx * s - r * s, cy + dy * s - r * s * 0.7,
                       cx + dx * s + r * s, cy + dy * s + r * s * 0.7],
                      fill=(255, 255, 255, 255))
    for cx, cy, s in ((0.12, 0.14, 55), (0.42, 0.09, 42), (0.62, 0.20, 60),
                      (0.93, 0.10, 38), (0.30, 0.30, 36)):
        nube(w * cx, h * cy, s * K)

    def colina(base, amp, fase, color, f1=1.0):
        pts = [(0, h)]
        for x in range(0, w + 8, 8):
            t = x / w
            y = base + amp * (math.sin(t * math.pi * 2 * f1 + fase)
                              + 0.5 * math.sin(t * math.pi * 5 * f1
                                               + fase * 2))
            pts.append((x, y))
        pts.append((w, h))
        d.polygon(pts, fill=color)
        return lambda x: base + amp * (
            math.sin(x / w * math.pi * 2 * f1 + fase)
            + 0.5 * math.sin(x / w * math.pi * 5 * f1 + fase * 2))

    colina(h * 0.62, h * 0.025, 0.5, (150, 214, 168))
    media = colina(h * 0.70, h * 0.03, 2.0, (93, 187, 130), 0.8)

    def casa(cx, base, s, pared, techo):
        d.rectangle([cx - s, base - s * 0.9, cx + s, base], fill=pared)
        d.polygon([(cx - s * 1.25, base - s * 0.9),
                   (cx, base - s * 1.9), (cx + s * 1.25, base - s * 0.9)],
                  fill=techo)
        d.rectangle([cx - s * 0.22, base - s * 0.55, cx + s * 0.22, base],
                    fill=(150, 98, 60))
        d.rectangle([cx + s * 0.4, base - s * 0.75, cx + s * 0.8,
                     base - s * 0.4], fill=(150, 215, 240))

    for fx, s, pared, techo in ((0.30, 34, (255, 250, 240), (232, 98, 80)),
                                (0.36, 28, (255, 240, 205), (0, 171, 236)),
                                (0.66, 32, (255, 250, 240), (244, 162, 97)),
                                (0.72, 38, (255, 236, 220), (0, 96, 143)),
                                (0.78, 26, (255, 250, 240), (232, 98, 80))):
        x = w * fx
        casa(x, media(x) + 6 * K, s * K, pared, techo)

    cerca = colina(h * 0.84, h * 0.025, 4.0, (63, 160, 102), 0.6)

    def arbol(cx, base, s):
        d.rectangle([cx - s * 0.12, base - s * 0.9, cx + s * 0.12, base],
                    fill=(120, 80, 50))
        for dx, dy, r in ((0, -1.3, 0.8), (-0.55, -0.95, 0.6),
                          (0.55, -0.95, 0.6)):
            d.ellipse([cx + dx * s - r * s, base + dy * s - r * s,
                       cx + dx * s + r * s, base + dy * s + r * s],
                      fill=(46, 140, 82))
    for fx, s in ((0.03, 70), (0.47, 46), (0.55, 52), (0.97, 74)):
        arbol(w * fx, cerca(w * fx) + 10 * K, s * K)

    def corazon(cx, cy, s, color):
        pts = []
        for i in range(0, 361, 6):
            t = math.radians(i)
            x = 16 * math.sin(t) ** 3
            y = -(13 * math.cos(t) - 5 * math.cos(2 * t)
                  - 2 * math.cos(3 * t) - math.cos(4 * t))
            pts.append((cx + x * s / 16, cy + y * s / 16))
        d.polygon(pts, fill=color)

    def nino(x, pies, alto, piel, ropa, pelo, vestido=False):
        r = alto * 0.13
        cy = pies - alto + r
        d.rectangle([x - alto * 0.05, pies - alto * 0.40, x - alto * 0.015,
                     pies], fill=piel)
        d.rectangle([x + alto * 0.015, pies - alto * 0.40, x + alto * 0.05,
                     pies], fill=piel)
        if vestido:
            d.polygon([(x - alto * 0.10, cy + r), (x + alto * 0.10, cy + r),
                       (x + alto * 0.20, pies - alto * 0.28),
                       (x - alto * 0.20, pies - alto * 0.28)], fill=ropa)
        else:
            d.rounded_rectangle([x - alto * 0.12, cy + r, x + alto * 0.12,
                                 pies - alto * 0.38], radius=alto * 0.04,
                                fill=ropa)
        d.ellipse([x - r, cy - r, x + r, cy + r], fill=piel)
        d.pieslice([x - r * 1.08, cy - r * 1.1, x + r * 1.08, cy + r * 0.9],
                   180, 360, fill=pelo)
        for ex in (-0.4, 0.4):
            d.ellipse([x + ex * r - r * 0.09, cy - r * 0.05,
                       x + ex * r + r * 0.09, cy + r * 0.13],
                      fill=(50, 40, 40))
        d.arc([x - r * 0.4, cy + r * 0.1, x + r * 0.4, cy + r * 0.6],
              20, 160, fill=(150, 60, 60), width=max(2, int(r * 0.08)))

    def grupo(cx, ancho_paso, pies_y, ninos):
        n = len(ninos)
        xs = [cx + (i - (n - 1) / 2) * ancho_paso for i in range(n)]
        for x, (alto, piel, ropa, pelo, vest) in zip(xs, ninos):
            nino(x, pies_y, alto, piel, ropa, pelo, vest)
        grosor = int(ninos[0][0] * 0.045)
        for i in range(n - 1):
            xm = (xs[i] + xs[i + 1]) / 2
            for j, lado in ((i, 1), (i + 1, -1)):
                alto, piel = ninos[j][0], ninos[j][1]
                hombro = (xs[j] + lado * alto * 0.12, pies_y - alto * 0.70)
                mano = (xm, pies_y - alto * 0.48)
                d.line([hombro, mano], fill=piel, width=grosor)
        for j, lado in ((0, -1), (n - 1, 1)):
            alto, piel = ninos[j][0], ninos[j][1]
            hombro = (xs[j] + lado * alto * 0.12, pies_y - alto * 0.70)
            mano = (xs[j] + lado * alto * 0.30, pies_y - alto * 0.95)
            d.line([hombro, mano], fill=piel, width=grosor)

    P1, P2, P3 = (255, 205, 170), (214, 160, 120), (150, 100, 70)
    izq = [(210 * K, P1, (232, 98, 80), (70, 45, 30), False),
           (185 * K, P3, (0, 171, 236), (30, 25, 25), True),
           (225 * K, P2, (255, 200, 60), (40, 30, 25), False),
           (180 * K, P1, (160, 100, 200), (140, 90, 40), True)]
    der = [(190 * K, P2, (46, 170, 107), (35, 28, 25), True),
           (225 * K, P1, (0, 96, 143), (110, 70, 35), False),
           (180 * K, P3, (240, 130, 160), (25, 20, 20), True),
           (215 * K, P2, (255, 140, 60), (45, 35, 30), False)]
    grupo(w * 0.17, 100 * K, cerca(w * 0.17) + 150 * K, izq)
    grupo(w * 0.83, 100 * K, cerca(w * 0.83) + 150 * K, der)

    for fx, fy, s, c in ((0.10, 0.52, 30, (255, 120, 140)),
                         (0.24, 0.45, 22, (255, 255, 255)),
                         (0.90, 0.50, 30, (255, 120, 140)),
                         (0.76, 0.42, 22, (255, 255, 255)),
                         (0.05, 0.38, 18, (255, 255, 255)),
                         (0.95, 0.36, 18, (255, 255, 255))):
        corazon(w * fx, h * fy, s * K, c)
    for fx, fy, color in ((0.14, 0.62, (255, 200, 60)),
                          (0.21, 0.58, (232, 98, 80)),
                          (0.86, 0.60, (0, 171, 236)),
                          (0.79, 0.56, (255, 140, 60))):
        x, y, rb = w * fx, h * fy, 26 * K
        d.line([(x, y + rb), (x, y + rb * 4)], fill=(255, 255, 255),
               width=2)
        d.ellipse([x - rb, y - rb * 1.2, x + rb, y + rb * 1.2], fill=color)
    for fx, fy in ((0.55, 0.20), (0.60, 0.16), (0.50, 0.15)):
        x, y = w * fx, h * fy
        d.arc([x - 14 * K, y - 8 * K, x, y + 8 * K], 200, 340,
              fill=(40, 70, 100), width=3)
        d.arc([x, y - 8 * K, x + 14 * K, y + 8 * K], 200, 340,
              fill=(40, 70, 100), width=3)

    return img.convert("RGB").resize((W, H), Image.LANCZOS)


def fondo_login_base():
    """Imagen base del login. Si junto al programa existe fondo_login.jpg,
    .png o .webp (una foto de niños), se usa esa foto."""
    if _FONDO_BASE["img"] is not None:
        return _FONDO_BASE["img"]
    from PIL import Image
    carpeta = os.path.dirname(os.path.abspath(__file__))
    for nombre in ("fondo_login.jpg", "fondo_login.jpeg",
                   "fondo_login.png", "fondo_login.webp"):
        ruta = os.path.join(carpeta, nombre)
        if os.path.exists(ruta):
            try:
                foto = Image.open(ruta).convert("RGB")
                velo = Image.new("RGB", foto.size, (0, 96, 143))
                _FONDO_BASE["img"] = Image.blend(foto, velo, 0.22)
                return _FONDO_BASE["img"]
            except OSError:
                pass
    _FONDO_BASE["img"] = _ilustracion_fondo()
    return _FONDO_BASE["img"]


FRASES_LOGIN = [
    "Cada aporte ayuda a la niñez de Bolivia",
    "Gracias a ti, un niño tiene hogar, comida y educación",
    "Juntos construimos un futuro con más oportunidades",
    "Tu generosidad transforma vidas",
    "Trabajamos con los ODS 1, 2, 3, 4, 10, 16 y 17",
]


def cargar_desde_bd():
    """Lee todas las tablas de MySQL y llena las listas de arriba."""
    sedes[:] = [dict(r, habilitada=bool(r["habilitada"]))
                for r in db.consultar(
                    "SELECT idsedes, nombre, habilitada FROM sedes "
                    "ORDER BY idsedes")]
    donantes[:] = db.consultar(
        "SELECT * FROM donante ORDER BY idtabla_donante")
    donaciones[:] = db.consultar(
        "SELECT * FROM donaciones ORDER BY iddonacion")
    donaciones_dinero[:] = [
        dict(r, monto=float(r["monto"])) for r in db.consultar(
            "SELECT * FROM donaciones_dinero ORDER BY iddonacion_dinero")]
    donaciones_articulos[:] = db.consultar(
        "SELECT * FROM donaciones_articulos ORDER BY iddonacion_articulo")
    comprobantes[:] = db.consultar(
        "SELECT * FROM comprobantes ORDER BY idcomprobante")
    sedes_has_donaciones[:] = db.consultar(
        "SELECT * FROM sedes_has_donaciones")
    salidas_donaciones[:] = [
        dict(r, cantidad=str(r["cantidad"])) for r in db.consultar(
            "SELECT * FROM salidas_donaciones ORDER BY idsalida_donaciones")]
    ediciones[:] = db.consultar("SELECT * FROM ediciones ORDER BY idedicion")
    USUARIOS.clear()
    for r in db.consultar("SELECT * FROM usuarios ORDER BY idusuario"):
        USUARIOS[r["usuario"]] = {"id": r["idusuario"],
                                  "nombre": r["nombre"],
                                  "clave": r["clave"],
                                  "rol": r["rol_idrol"],
                                  "activo": bool(r["activo"])}
    roles[:] = [dict(r, permisos=set()) for r in db.consultar(
        "SELECT idrol, nombre, descripcion FROM roles ORDER BY idrol")]
    for r in db.consultar("SELECT rol_idrol, permiso FROM rol_permisos"):
        rol = buscar_rol(r["rol_idrol"])
        if rol:
            rol["permisos"].add(r["permiso"])


def siguiente_id(tabla, campo):
    return max([x[campo] for x in tabla], default=0) + 1


def hora_actual():
    return datetime.now().strftime("%H:%M:%S")


def buscar_rol(idrol):
    for r in roles:
        if r["idrol"] == idrol:
            return r
    return None


def nombre_rol(idrol):
    rol = buscar_rol(idrol)
    return rol["nombre"] if rol else "Sin rol"


def permisos_de(usuario):
    datos = USUARIOS.get(usuario)
    if not datos or not datos["activo"]:
        return set()
    if datos["rol"] == ROL_ADMIN:
        return set(PERMISOS)
    rol = buscar_rol(datos["rol"])
    return set(rol["permisos"]) if rol else set()


def registrar_usuario(nombre, usuario, clave, idrol=ROL_ADMIN, admin=None):
    usuario = usuario.lower()
    validar_largos({"Usuario": usuario, "Nombre completo": nombre})
    if usuario in USUARIOS:
        raise ValueError("Ese usuario ya existe.")
    edicion = None
    try:
        with db.transaccion() as cur:
            cur.execute("INSERT INTO usuarios (usuario, nombre, clave, "
                        "rol_idrol) VALUES (%s, %s, %s, %s)",
                        (usuario, nombre, clave, idrol))
            nuevo_id = cur.lastrowid
            if admin:
                edicion = _insertar_edicion(
                    cur, "Usuario", nuevo_id, usuario, "Creación",
                    [f"Rol: {nombre_rol(idrol)}"], "Alta de usuario", admin)
    except db.Duplicado:
        raise ValueError("Ese usuario ya existe.")
    USUARIOS[usuario] = {"id": nuevo_id, "nombre": nombre,
                         "clave": clave, "rol": idrol, "activo": True}
    if edicion:
        ediciones.append(edicion)


def validar_usuario(usuario, clave):
    datos = USUARIOS.get(usuario.lower())
    return (datos is not None and datos["activo"]
            and datos["clave"] == clave)


def modificar_usuario(usuario, idrol, activo, actual, admin, motivo):
    """Cambia el rol o el estado (activo/inactivo) de un usuario."""
    validar_motivo(motivo)
    d = USUARIOS[usuario]
    if usuario == actual:
        raise ValueError("No puedes cambiar tu propio rol ni desactivarte.")

    quedan = [u for u, x in USUARIOS.items()
              if u != usuario and x["activo"] and x["rol"] == ROL_ADMIN]
    if not quedan and not (activo and idrol == ROL_ADMIN) \
            and d["rol"] == ROL_ADMIN and d["activo"]:
        raise ValueError("Debe quedar al menos un administrador activo.")

    cambios = []
    if idrol != d["rol"]:
        cambios.append(f"Rol: '{nombre_rol(d['rol'])}' → "
                       f"'{nombre_rol(idrol)}'")
    if activo != d["activo"]:
        cambios.append("Usuario activado" if activo
                       else "Usuario desactivado")
    if not cambios:
        raise ValueError("No hiciste ningún cambio.")

    with db.transaccion() as cur:
        cur.execute("UPDATE usuarios SET rol_idrol=%s, activo=%s "
                    "WHERE idusuario=%s", (idrol, int(activo), d["id"]))
        edicion = _insertar_edicion(cur, "Usuario", d["id"], usuario,
                                    "Edición", cambios, motivo, admin)
    d["rol"], d["activo"] = idrol, activo
    ediciones.append(edicion)


def guardar_rol(idrol, nombre, descripcion, permisos, admin, motivo):
    """Crea un rol (idrol=None) o actualiza uno existente."""
    validar_motivo(motivo)
    nombre, descripcion = nombre.strip(), descripcion.strip()
    if idrol == ROL_ADMIN:
        raise ValueError("El rol Administrador no se puede modificar.")
    if not nombre:
        raise ValueError("Escribe el nombre del rol.")
    validar_largos({"Nombre del rol": nombre, "Descripción": descripcion})
    # El permiso de configuración es exclusivo del Administrador.
    permisos = set(permisos) & (set(PERMISOS) - {"configuracion"})
    if not permisos:
        raise ValueError("Marca al menos un permiso.")
    if any(r["nombre"].lower() == nombre.lower() and r["idrol"] != idrol
           for r in roles):
        raise ValueError("Ya existe un rol con ese nombre.")

    rol = buscar_rol(idrol)
    if rol:
        cambios = comparar(rol, {"nombre": nombre,
                                 "descripcion": descripcion},
                           {"nombre": "Nombre", "descripcion": "Descripción"})
        cambios += [f"Se agregó: {PERMISOS[k]}"
                    for k in sorted(permisos - rol["permisos"])]
        cambios += [f"Se quitó: {PERMISOS[k]}"
                    for k in sorted(rol["permisos"] - permisos)]
        if not cambios:
            raise ValueError("No hiciste ningún cambio.")
    else:
        cambios = [f"Permisos: " + ", ".join(
            PERMISOS[k] for k in sorted(permisos))]

    with db.transaccion() as cur:
        if rol:
            cur.execute("UPDATE roles SET nombre=%s, descripcion=%s "
                        "WHERE idrol=%s", (nombre, descripcion, idrol))
            cur.execute("DELETE FROM rol_permisos WHERE rol_idrol=%s",
                        (idrol,))
        else:
            cur.execute("INSERT INTO roles (nombre, descripcion) "
                        "VALUES (%s, %s)", (nombre, descripcion))
            idrol = cur.lastrowid
        for k in sorted(permisos):
            cur.execute("INSERT INTO rol_permisos (rol_idrol, permiso) "
                        "VALUES (%s, %s)", (idrol, k))
        edicion = _insertar_edicion(
            cur, "Rol", idrol, nombre, "Edición" if rol else "Creación",
            cambios, motivo, admin)

    datos = {"idrol": idrol, "nombre": nombre, "descripcion": descripcion,
             "permisos": permisos}
    if rol:
        rol.update(datos)
    else:
        roles.append(datos)
    ediciones.append(edicion)


def validar_largos(campos):
    """campos = {etiqueta de LARGOS: texto}."""
    for etiqueta, texto in campos.items():
        if len(texto) > LARGOS[etiqueta]:
            raise ValueError(f"{etiqueta}: máximo {LARGOS[etiqueta]} "
                             f"caracteres.")


def validar_detalle(detalle):
    """Revisa los datos de dinero o artículos antes de guardarlos."""
    if "monto" in detalle:
        # La comparación encadenada también rechaza "nan" e "inf".
        if not 0.01 <= detalle["monto"] <= MONTO_MAX:
            raise ValueError("El monto está fuera del rango permitido.")
        if len(detalle["moneda"].strip()) < 2:
            raise ValueError("Especifica la moneda (es obligatoria).")
        validar_largos({"Moneda": detalle["moneda"]})
    else:
        if not 1 <= detalle["cantidad"] <= CANTIDAD_MAX:
            raise ValueError("La cantidad está fuera del rango permitido.")
        validar_largos({"Producto": detalle["producto"],
                        "Observación": detalle["observacion"]})


def validar_motivo(motivo):
    validar_largos({"Motivo": motivo.strip()})
    if len(motivo.strip()) < MOTIVO_MIN:
        raise ValueError(f"El motivo debe tener mínimo {MOTIVO_MIN} "
                         f"caracteres.")


def comparar(antes, despues, etiquetas):
    cambios = []
    for clave, valor_nuevo in despues.items():
        valor_viejo = antes.get(clave)
        if str(valor_viejo) != str(valor_nuevo):
            cambios.append(f"{etiquetas.get(clave, clave)}: "
                           f"'{valor_viejo}' → '{valor_nuevo}'")
    return cambios


def _insertar_edicion(cur, entidad, id_registro, referencia, accion,
                      cambios, motivo, admin):
    """Guarda la edición dentro de la transacción en curso y devuelve el
    diccionario; quien llama lo agrega a la lista `ediciones` DESPUÉS de
    que la transacción se confirme."""
    ahora = datetime.now()
    fila = {
        "entidad": entidad,
        "id_registro": id_registro,
        "referencia": referencia,
        "accion": accion,
        "fecha": ahora.date(),
        "hora": ahora.strftime("%H:%M:%S"),
        "admin": admin,
        "cambios": " | ".join(cambios),
        "motivo": motivo.strip()
    }
    cur.execute(
        "INSERT INTO ediciones (entidad, id_registro, referencia, accion, "
        "fecha, hora, admin, cambios, motivo) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
        (fila["entidad"], fila["id_registro"], fila["referencia"],
         fila["accion"], fila["fecha"], fila["hora"], fila["admin"],
         fila["cambios"], fila["motivo"]))
    fila["idedicion"] = cur.lastrowid
    detalle = f"{referencia}: {fila['cambios']} | Motivo: {fila['motivo']}"
    if accion == "Edición automática":
        detalle = "(Automática) " + detalle
    _auditar(cur, ACCION_EDICION[accion], entidad, detalle, nombre=admin)
    return fila


def ediciones_de(entidad, id_registro):
    return [e for e in ediciones
            if e["entidad"] == entidad and e["id_registro"] == id_registro]


def contar_ediciones(entidad, id_registro):
    return len(ediciones_de(entidad, id_registro))


def texto_editada(entidad, id_registro):
    total = contar_ediciones(entidad, id_registro)
    return "No" if total == 0 else f"Sí ({total})"


def texto_historial(lista):
    if not lista:
        return ["  Sin ediciones"]
    lineas = []
    for e in lista:
        lineas.append(f"  {e['fecha']} {e['hora']} · {e['accion']} · "
                      f"por {e['admin']}")
        lineas.append(f"    Cómo   : {e['cambios']}")
        lineas.append(f"    Por qué: {e['motivo']}")
    return lineas


def buscar_donante(correo):
    for d in donantes:
        if d["correo"].lower() == correo.strip().lower():
            return d
    return None


def buscar_donante_id(id_donante):
    for d in donantes:
        if d["idtabla_donante"] == id_donante:
            return d
    return None


def buscar_donacion(id_donacion):
    for d in donaciones:
        if d["iddonacion"] == id_donacion:
            return d
    return None


def buscar_sede_id(id_sede):
    for s in sedes:
        if s["idsedes"] == id_sede:
            return s
    return None


def texto_sede(sede):
    return f"Sede {sede['nombre']}"


def buscar_sede_por_texto(texto):
    for s in sedes:
        if texto_sede(s) == texto:
            return s
    return None


def obtener_donante(donacion):
    return buscar_donante_id(donacion["donante_idtabla_donante"])


def obtener_sede_de_donacion(id_donacion):
    for r in sedes_has_donaciones:
        if r["donaciones_iddonacion"] == id_donacion:
            for s in sedes:
                if s["idsedes"] == r["sedes_idsedes"]:
                    return s
    return None


def obtener_comprobante(id_donacion):
    for c in comprobantes:
        if c["donacion_iddonacion"] == id_donacion:
            return c["numero_comprobante"]
    return "Sin comprobante"


def obtener_registro_detalle(id_donacion):
    for d in donaciones_dinero:
        if d["donaciones_iddonacion"] == id_donacion:
            return d
    for d in donaciones_articulos:
        if d["donaciones_iddonacion"] == id_donacion:
            return d
    return None


def obtener_detalle(donacion):
    id_donacion = donacion["iddonacion"]

    for d in donaciones_dinero:
        if d["donaciones_iddonacion"] == id_donacion:
            simbolos = {"Bolivianos": "Bs", "Dólares": "USD"}
            simbolo = simbolos.get(d["moneda"], d["moneda"])
            return f"{simbolo} {d['monto']:.2f} · {d['metodo_pago']}"

    for d in donaciones_articulos:
        if d["donaciones_iddonacion"] == id_donacion:
            return f"{d['producto']} · {d['cantidad']} {d['unidad']}"

    return donacion["descripcion"]


def obtener_cantidad(id_donacion):
    for d in donaciones_articulos:
        if d["donaciones_iddonacion"] == id_donacion:
            return str(d["cantidad"])
    return "1"


def nombre_completo(donante):
    if not donante:
        return "Anónimo"
    partes = [donante["nombre"], donante["apellido_paterno"],
              donante["apellido_materno"]]
    return " ".join(p for p in partes if p).strip()


def contar_donaciones(id_donante):
    total = 0
    for d in donaciones:
        if d["donante_idtabla_donante"] == id_donante:
            total += 1
    return total


def ods_de_donacion(donacion):
    resultado = []
    id_donacion = donacion["iddonacion"]

    if donacion["tipo_donacion"] == "Dinero":
        resultado.append(ODS_DINERO)
    else:
        for d in donaciones_articulos:
            if d["donaciones_iddonacion"] == id_donacion:
                resultado.append(CATEGORIA_ODS.get(d["categoria"], 1))

    donante = obtener_donante(donacion)
    if donante and donante["tipo_donante"] in ("Empresa privada", "Institución pública"):
        resultado.append(17)

    return resultado


def texto_ods_donacion(donacion):
    numeros = ods_de_donacion(donacion)
    if not numeros:
        return "-"
    return ", ".join(f"ODS {n}" for n in numeros)


def contar_ods(lista):
    resultado = {}
    for n in ODS_POR_DONACION:
        resultado[n] = 0

    for d in lista:
        for n in ods_de_donacion(d):
            resultado[n] += 1

    return resultado


def correo_valido(correo):
    if "@" not in correo or " " in correo:
        return False
    parte_final = correo.split("@")[-1]
    return "." in parte_final


def telefono_valido(telefono):
    return telefono.isdigit() and 7 <= len(telefono) <= 12


def registrar_donante(nombre, paterno, materno, tipo,
                      telefono, correo, direccion, admin):
    existente = buscar_donante(correo)

    if existente:
        nuevos = {"telefono": telefono, "direccion": direccion,
                  "tipo_donante": tipo}
        cambios = comparar(existente, nuevos, ETIQ_DONANTE)
        if cambios:
            with db.transaccion() as cur:
                cur.execute(
                    "UPDATE donante SET telefono=%s, direccion=%s, "
                    "tipo_donante=%s WHERE idtabla_donante=%s",
                    (telefono, direccion, tipo,
                     existente["idtabla_donante"]))
                edicion = _insertar_edicion(
                    cur, "Donante", existente["idtabla_donante"],
                    nombre_completo(existente), "Edición automática",
                    cambios,
                    "Datos actualizados al registrar una nueva donación",
                    admin)
            existente.update(nuevos)
            ediciones.append(edicion)
        return existente

    with db.transaccion() as cur:
        cur.execute(
            "INSERT INTO donante (nombre, apellido_paterno, "
            "apellido_materno, tipo_donante, telefono, correo, direccion) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (nombre, paterno, materno, tipo, telefono, correo, direccion))
        nuevo_id = cur.lastrowid
        _auditar(cur, "Creación", "Donante",
                 "Nuevo donante: " + " ".join(
                     p for p in (nombre, paterno, materno) if p)
                 + f" ({correo})", nombre=admin)

    nuevo = {
        "idtabla_donante": nuevo_id,
        "nombre": nombre,
        "apellido_paterno": paterno,
        "apellido_materno": materno,
        "tipo_donante": tipo,
        "telefono": telefono,
        "correo": correo,
        "direccion": direccion
    }
    donantes.append(nuevo)
    return nuevo


def actualizar_donante(id_donante, nombre, paterno, materno, tipo,
                       telefono, correo, direccion, admin, motivo):
    validar_motivo(motivo)
    validar_largos({"Nombre": nombre, "Apellido paterno": paterno,
                    "Apellido materno": materno, "Teléfono": telefono,
                    "Correo": correo, "Dirección": direccion})

    for otro in donantes:
        if (otro["idtabla_donante"] != id_donante and
                otro["correo"].lower() == correo.lower()):
            raise ValueError("Ese correo ya pertenece a otro donante.")

    d = buscar_donante_id(id_donante)
    nuevos = {
        "nombre": nombre,
        "apellido_paterno": paterno,
        "apellido_materno": materno,
        "tipo_donante": tipo,
        "telefono": telefono,
        "correo": correo,
        "direccion": direccion
    }

    cambios = comparar(d, nuevos, ETIQ_DONANTE)
    if not cambios:
        raise ValueError("No hiciste ningún cambio.")

    try:
        with db.transaccion() as cur:
            cur.execute(
                "UPDATE donante SET nombre=%s, apellido_paterno=%s, "
                "apellido_materno=%s, tipo_donante=%s, telefono=%s, "
                "correo=%s, direccion=%s WHERE idtabla_donante=%s",
                (nombre, paterno, materno, tipo, telefono, correo,
                 direccion, id_donante))
            edicion = _insertar_edicion(
                cur, "Donante", id_donante,
                nombre_completo({**d, **nuevos}), "Edición", cambios,
                motivo, admin)
    except db.Duplicado:
        raise ValueError("Ese correo ya pertenece a otro donante.")

    d.update(nuevos)
    ediciones.append(edicion)


def eliminar_donante(id_donante, admin, motivo):
    validar_motivo(motivo)

    if contar_donaciones(id_donante) > 0:
        raise ValueError("No se puede eliminar: el donante tiene "
                         "donaciones registradas.")

    d = buscar_donante_id(id_donante)
    edicion = None
    with db.transaccion() as cur:
        if d:
            edicion = _insertar_edicion(
                cur, "Donante", id_donante, nombre_completo(d),
                "Eliminación",
                [f"Se eliminó al donante ({d['correo']})"], motivo, admin)
        cur.execute("DELETE FROM donante WHERE idtabla_donante=%s",
                    (id_donante,))

    if edicion:
        ediciones.append(edicion)
    donantes[:] = [x for x in donantes
                   if x["idtabla_donante"] != id_donante]


def registrar_donacion(donante, tipo, descripcion, detalle_tipo,
                       sede_id, registrado_por):
    ahora = datetime.now()
    fecha = ahora.date()
    hora = ahora.strftime("%H:%M:%S")

    with db.transaccion() as cur:
        cur.execute(
            "INSERT INTO donaciones (donante_idtabla_donante, fecha, hora, "
            "tipo_donacion, descripcion, estado, registrado_por) "
            "VALUES (%s, %s, %s, %s, %s, 'En curso', %s)",
            (donante["idtabla_donante"], fecha, hora, tipo, descripcion,
             registrado_por))
        id_donacion = cur.lastrowid

        if tipo == "Dinero":
            cur.execute(
                "INSERT INTO donaciones_dinero (donaciones_iddonacion, "
                "nombre, monto, moneda, metodo_pago) "
                "VALUES (%s, %s, %s, %s, %s)",
                (id_donacion, detalle_tipo["nombre"], detalle_tipo["monto"],
                 detalle_tipo["moneda"], detalle_tipo["metodo_pago"]))
        else:
            cur.execute(
                "INSERT INTO donaciones_articulos (donaciones_iddonacion, "
                "producto, categoria, cantidad, unidad, observacion) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (id_donacion, detalle_tipo["producto"],
                 detalle_tipo["categoria"], detalle_tipo["cantidad"],
                 detalle_tipo["unidad"], detalle_tipo["observacion"]))
        id_detalle = cur.lastrowid

        numero = f"DON-{id_donacion:05d}"
        cur.execute(
            "INSERT INTO comprobantes (donacion_iddonacion, "
            "numero_comprobante) VALUES (%s, %s)", (id_donacion, numero))
        id_comprobante = cur.lastrowid

        if tipo == "Dinero":
            texto_aud = (f"{detalle_tipo['monto']:.2f} "
                         f"{detalle_tipo['moneda']} "
                         f"({detalle_tipo['metodo_pago']})")
        else:
            texto_aud = (f"{detalle_tipo['cantidad']} "
                         f"{detalle_tipo['unidad']} de "
                         f"{detalle_tipo['producto']} "
                         f"({detalle_tipo['categoria']})")
        _auditar(cur, "Creación", "Donación",
                 f"{numero} de {nombre_completo(donante)}: {texto_aud}",
                 nombre=registrado_por)

        if sede_id:
            cur.execute(
                "INSERT INTO sedes_has_donaciones (sedes_idsedes, "
                "donaciones_iddonacion) VALUES (%s, %s)",
                (sede_id, id_donacion))

    # La base ya confirmó: ahora se actualiza la copia en memoria.
    nueva = {
        "iddonacion": id_donacion,
        "donante_idtabla_donante": donante["idtabla_donante"],
        "fecha": fecha,
        "hora": hora,
        "tipo_donacion": tipo,
        "descripcion": descripcion,
        "estado": "En curso",
        "registrado_por": registrado_por
    }
    donaciones.append(nueva)

    if tipo == "Dinero":
        donaciones_dinero.append({
            "iddonacion_dinero": id_detalle,
            "donaciones_iddonacion": id_donacion,
            "nombre": detalle_tipo["nombre"],
            "monto": float(detalle_tipo["monto"]),
            "moneda": detalle_tipo["moneda"],
            "metodo_pago": detalle_tipo["metodo_pago"]
        })
    else:
        donaciones_articulos.append({
            "iddonacion_articulo": id_detalle,
            "donaciones_iddonacion": id_donacion,
            "producto": detalle_tipo["producto"],
            "categoria": detalle_tipo["categoria"],
            "cantidad": detalle_tipo["cantidad"],
            "unidad": detalle_tipo["unidad"],
            "observacion": detalle_tipo["observacion"]
        })

    comprobantes.append({
        "idcomprobante": id_comprobante,
        "donacion_iddonacion": id_donacion,
        "numero_comprobante": numero
    })

    if sede_id:
        sedes_has_donaciones.append({
            "sedes_idsedes": sede_id,
            "donaciones_iddonacion": id_donacion
        })

    return nueva


def editar_donacion(id_donacion, descripcion, sede_id, detalle,
                    admin, motivo):
    validar_motivo(motivo)
    validar_largos({"Detalles de donación": descripcion})
    validar_detalle(detalle)

    d = buscar_donacion(id_donacion)
    if not d:
        raise ValueError("La donación no existe.")

    cambios = []

    if d["descripcion"] != descripcion:
        cambios.append(f"Detalles de donación: '{d['descripcion']}' → "
                       f"'{descripcion}'")

    sede_vieja = obtener_sede_de_donacion(id_donacion)
    id_viejo = sede_vieja["idsedes"] if sede_vieja else None
    if id_viejo != sede_id:
        sede_nueva = buscar_sede_id(sede_id)
        antes = texto_sede(sede_vieja) if sede_vieja else "Sin sede"
        despues = texto_sede(sede_nueva) if sede_nueva else "Sin sede"
        cambios.append(f"Sede: '{antes}' → '{despues}'")

    registro = obtener_registro_detalle(id_donacion)
    if d["tipo_donacion"] == "Dinero":
        cambios += comparar(registro, detalle, ETIQ_DINERO)
    else:
        cambios += comparar(registro, detalle, ETIQ_ARTICULO)

    if not cambios:
        raise ValueError("No hiciste ningún cambio.")

    with db.transaccion() as cur:
        cur.execute("UPDATE donaciones SET descripcion=%s "
                    "WHERE iddonacion=%s", (descripcion, id_donacion))

        cur.execute("DELETE FROM sedes_has_donaciones "
                    "WHERE donaciones_iddonacion=%s", (id_donacion,))
        if sede_id:
            cur.execute(
                "INSERT INTO sedes_has_donaciones (sedes_idsedes, "
                "donaciones_iddonacion) VALUES (%s, %s)",
                (sede_id, id_donacion))

        if d["tipo_donacion"] == "Dinero":
            cur.execute(
                "UPDATE donaciones_dinero SET monto=%s, moneda=%s, "
                "metodo_pago=%s WHERE donaciones_iddonacion=%s",
                (detalle["monto"], detalle["moneda"],
                 detalle["metodo_pago"], id_donacion))
            cur.execute(
                "UPDATE donaciones_dinero SET nombre=%s "
                "WHERE donaciones_iddonacion=%s",
                (descripcion or "Donación monetaria", id_donacion))
        else:
            cur.execute(
                "UPDATE donaciones_articulos SET producto=%s, "
                "categoria=%s, cantidad=%s, unidad=%s, observacion=%s "
                "WHERE donaciones_iddonacion=%s",
                (detalle["producto"], detalle["categoria"],
                 detalle["cantidad"], detalle["unidad"],
                 detalle["observacion"], id_donacion))
            cur.execute(
                "UPDATE salidas_donaciones SET cantidad=%s "
                "WHERE donacion_iddonacion=%s",
                (str(detalle["cantidad"]), id_donacion))

        cur.execute(
            "UPDATE salidas_donaciones SET sedes_idsedes=%s "
            "WHERE donacion_iddonacion=%s", (sede_id, id_donacion))

        edicion = _insertar_edicion(
            cur, "Donación", id_donacion, obtener_comprobante(id_donacion),
            "Edición", cambios, motivo, admin)

    # Base confirmada: se actualiza la copia en memoria.
    d["descripcion"] = descripcion

    sedes_has_donaciones[:] = [x for x in sedes_has_donaciones
                               if x["donaciones_iddonacion"] != id_donacion]
    if sede_id:
        sedes_has_donaciones.append({
            "sedes_idsedes": sede_id,
            "donaciones_iddonacion": id_donacion
        })

    registro.update(detalle)
    if d["tipo_donacion"] == "Dinero":
        registro["monto"] = float(registro["monto"])
        registro["nombre"] = descripcion or "Donación monetaria"

    for s in salidas_donaciones:
        if s["donacion_iddonacion"] == id_donacion:
            s["sedes_idsedes"] = sede_id

    if d["tipo_donacion"] == "Artículos":
        for s in salidas_donaciones:
            if s["donacion_iddonacion"] == id_donacion:
                s["cantidad"] = str(detalle["cantidad"])

    ediciones.append(edicion)


def cambiar_estado(id_donacion, nuevo_estado, destino, admin, motivo):
    validar_motivo(motivo)
    validar_largos({"Destino": destino.strip()})

    d = buscar_donacion(id_donacion)

    if not d:
        raise ValueError("La donación no existe.")

    estado_viejo = d["estado"]

    salida = None
    for s in salidas_donaciones:
        if s["donacion_iddonacion"] == id_donacion:
            salida = s
    destino_viejo = salida["observacion"] if salida else ""

    if nuevo_estado == "Despachada" and not destino.strip():
        raise ValueError("Debes indicar el destino.")

    if (nuevo_estado == estado_viejo and
            (nuevo_estado != "Despachada" or
             destino.strip() == destino_viejo)):
        raise ValueError("No hiciste ningún cambio.")

    cambios = []
    if nuevo_estado != estado_viejo:
        cambios.append(f"Estado: '{estado_viejo}' → '{nuevo_estado}'")

    nueva_salida = None
    with db.transaccion() as cur:
        if nuevo_estado == "Despachada":
            if destino.strip() != destino_viejo:
                cambios.append(f"Destino: '{destino_viejo or '-'}' → "
                               f"'{destino.strip()}'")

            if salida:
                cur.execute(
                    "UPDATE salidas_donaciones SET observacion=%s "
                    "WHERE idsalida_donaciones=%s",
                    (destino.strip(), salida["idsalida_donaciones"]))
            else:
                sede = obtener_sede_de_donacion(id_donacion)
                ahora = datetime.now()
                nueva_salida = {
                    "donacion_iddonacion": id_donacion,
                    "sedes_idsedes": sede["idsedes"] if sede else None,
                    "fecha": ahora.date(),
                    "hora": ahora.strftime("%H:%M:%S"),
                    "cantidad": obtener_cantidad(id_donacion),
                    "observacion": destino.strip()
                }
                cur.execute(
                    "INSERT INTO salidas_donaciones (donacion_iddonacion, "
                    "sedes_idsedes, fecha, hora, cantidad, observacion) "
                    "VALUES (%s, %s, %s, %s, %s, %s)",
                    (id_donacion, nueva_salida["sedes_idsedes"],
                     nueva_salida["fecha"], nueva_salida["hora"],
                     nueva_salida["cantidad"],
                     nueva_salida["observacion"]))
                nueva_salida["idsalida_donaciones"] = cur.lastrowid
        else:
            cur.execute("DELETE FROM salidas_donaciones "
                        "WHERE donacion_iddonacion=%s", (id_donacion,))

        cur.execute("UPDATE donaciones SET estado=%s WHERE iddonacion=%s",
                    (nuevo_estado, id_donacion))
        edicion = _insertar_edicion(
            cur, "Donación", id_donacion, obtener_comprobante(id_donacion),
            "Cambio de estado", cambios, motivo, admin)

    # Base confirmada: se actualiza la copia en memoria.
    if nuevo_estado == "Despachada":
        if salida:
            salida["observacion"] = destino.strip()
        else:
            salidas_donaciones.append(nueva_salida)
    else:
        salidas_donaciones[:] = [
            s for s in salidas_donaciones
            if s["donacion_iddonacion"] != id_donacion
        ]

    d["estado"] = nuevo_estado
    ediciones.append(edicion)


def eliminar_donacion(codigo, admin, motivo):
    validar_motivo(motivo)

    d = buscar_donacion(codigo)
    edicion = None
    with db.transaccion() as cur:
        if d:
            edicion = _insertar_edicion(
                cur, "Donación", codigo, obtener_comprobante(codigo),
                "Eliminación",
                [f"Se eliminó la donación: {obtener_detalle(d)}"],
                motivo, admin)
        # Las tablas hijas se borran solas (ON DELETE CASCADE).
        cur.execute("DELETE FROM donaciones WHERE iddonacion=%s", (codigo,))

    if edicion:
        ediciones.append(edicion)

    donaciones[:] = [x for x in donaciones if x["iddonacion"] != codigo]
    donaciones_dinero[:] = [x for x in donaciones_dinero
                            if x["donaciones_iddonacion"] != codigo]
    donaciones_articulos[:] = [x for x in donaciones_articulos
                               if x["donaciones_iddonacion"] != codigo]
    sedes_has_donaciones[:] = [x for x in sedes_has_donaciones
                               if x["donaciones_iddonacion"] != codigo]
    salidas_donaciones[:] = [x for x in salidas_donaciones
                             if x["donacion_iddonacion"] != codigo]
    comprobantes[:] = [c for c in comprobantes
                       if c["donacion_iddonacion"] != codigo]


def donaciones_del_periodo(periodo):
    hoy = datetime.now().date()
    resultado = []

    for d in donaciones:
        dias = (hoy - d["fecha"]).days

        if periodo == "Hoy" and dias != 0:
            continue
        if periodo == "Últimos 7 días" and dias > 6:
            continue
        if periodo == "Este mes" and (d["fecha"].month != hoy.month or
                                      d["fecha"].year != hoy.year):
            continue

        resultado.append(d)

    return resultado


def calcular_resumen(lista):
    ids = [d["iddonacion"] for d in lista]

    dinero = [x for x in donaciones_dinero
              if x["donaciones_iddonacion"] in ids]
    articulos = [x for x in donaciones_articulos
                 if x["donaciones_iddonacion"] in ids]

    por_metodo = {}
    for x in dinero:
        if x["moneda"] == "Bolivianos":
            por_metodo[x["metodo_pago"]] = \
                por_metodo.get(x["metodo_pago"], 0) + x["monto"]

    por_categoria = {}
    for x in articulos:
        por_categoria[x["categoria"]] = \
            por_categoria.get(x["categoria"], 0) + x["cantidad"]

    por_estado = {}
    for e in ESTADOS:
        por_estado[e] = sum(1 for d in lista if d["estado"] == e)

    por_tipo = {}
    for t in TIPOS_DONACION:
        por_tipo[t] = sum(1 for d in lista if d["tipo_donacion"] == t)

    ids_donantes = set(d["donante_idtabla_donante"] for d in lista)

    montos_bs = [x["monto"] for x in dinero if x["moneda"] == "Bolivianos"]
    total_bs = sum(montos_bs)
    total_usd = sum(x["monto"] for x in dinero if x["moneda"] == "Dólares")
    promedio = total_bs / len(montos_bs) if montos_bs else 0

    return {
        "donaciones": len(lista),
        "donantes": len(ids_donantes),
        "sedes": len(sedes),
        "bs": total_bs,
        "usd": total_usd,
        "articulos": sum(x["cantidad"] for x in articulos),
        "promedio": promedio,
        "por_estado": por_estado,
        "por_tipo": por_tipo,
        "por_metodo": por_metodo,
        "por_categoria": por_categoria,
        "por_ods": contar_ods(lista)
    }


def texto_comprobante(donacion):
    donante = obtener_donante(donacion)
    sede = obtener_sede_de_donacion(donacion["iddonacion"])

    lineas = [
        "ALDEAS INFANTILES SOS - COMPROBANTE DE DONACION",
        "-" * 48,
        f"Comprobante   : {obtener_comprobante(donacion['iddonacion'])}",
        f"Fecha         : {donacion['fecha']}",
        f"Hora          : {donacion['hora']}",
        f"Donante       : {nombre_completo(donante)}",
        f"Correo        : {donante['correo'] if donante else '-'}",
        f"Tipo          : {donacion['tipo_donacion']}",
        f"Detalle       : {obtener_detalle(donacion)}",
        f"Sede          : {texto_sede(sede) if sede else 'Sin sede'}",
        f"Estado        : {donacion['estado']}",
        f"ODS           : {texto_ods_donacion(donacion)}",
        f"Registrado por: {donacion['registrado_por']}",
        "",
        "HISTORIAL DE EDICIONES"
    ]
    lineas += texto_historial(ediciones_de("Donación",
                                           donacion["iddonacion"]))
    return "\n".join(lineas)


def texto_reporte(periodo, r, admin):
    lineas = [
        "ALDEAS INFANTILES SOS - REPORTE DE DONACIONES",
        "=" * 50,
        f"Generado por : {admin}",
        f"Fecha        : {datetime.now().strftime('%d/%m/%Y %H:%M')}",
        f"Periodo      : {periodo}",
        "",
        "RESUMEN GENERAL",
        f"  Donaciones totales     : {r['donaciones']}",
        f"  Donantes activos       : {r['donantes']}",
        f"  Dinero recibido (Bs)   : {r['bs']:.2f}",
        f"  Dinero recibido (USD)  : {r['usd']:.2f}",
        f"  Promedio por donacion  : Bs {r['promedio']:.2f}",
        f"  Articulos recibidos    : {r['articulos']}",
        "",
        "DONACIONES POR ESTADO"
    ]
    for estado, total in r["por_estado"].items():
        lineas.append(f"  {estado:<14}: {total}")

    lineas.append("")
    lineas.append("DINERO POR METODO DE PAGO (Bs)")
    if not r["por_metodo"]:
        lineas.append("  Sin datos")
    for metodo, total in r["por_metodo"].items():
        lineas.append(f"  {metodo:<14}: {total:.2f}")

    lineas.append("")
    lineas.append("ARTICULOS POR CATEGORIA")
    if not r["por_categoria"]:
        lineas.append("  Sin datos")
    for categoria, total in r["por_categoria"].items():
        lineas.append(f"  {categoria:<18}: {total}")

    lineas.append("")
    lineas.append("DONACIONES POR ODS")
    for numero, total in r["por_ods"].items():
        lineas.append(f"  ODS {numero:<3}{ODS[numero][0]:<38}: {total}")

    return "\n".join(lineas)


def fila_donacion(d):
    return [
        d["iddonacion"],
        obtener_comprobante(d["iddonacion"]),
        nombre_completo(obtener_donante(d)),
        d["fecha"], d["hora"], d["tipo_donacion"],
        obtener_detalle(d), d["estado"],
        texto_ods_donacion(d),
        texto_editada("Donación", d["iddonacion"])
    ]


def filas_donaciones(lista=None):
    if lista is None:
        lista = donaciones
    return [fila_donacion(d) for d in lista]


def filas_donantes():
    filas = []
    for d in donantes:
        filas.append([
            d["idtabla_donante"], nombre_completo(d), d["tipo_donante"],
            d["telefono"], d["correo"], d["direccion"],
            contar_donaciones(d["idtabla_donante"]),
            texto_editada("Donante", d["idtabla_donante"])
        ])
    return filas


def filas_movimientos():
    filas = []
    for s in reversed(salidas_donaciones):
        d = buscar_donacion(s["donacion_iddonacion"])
        sede = buscar_sede_id(s["sedes_idsedes"]) \
            if s.get("sedes_idsedes") else None
        filas.append([
            s["idsalida_donaciones"],
            obtener_comprobante(s["donacion_iddonacion"]),
            nombre_completo(obtener_donante(d)) if d else "-",
            d["tipo_donacion"] if d else "-",
            obtener_detalle(d) if d else "-",
            texto_sede(sede) if sede else "Sin sede",
            s["observacion"], s["fecha"], s.get("hora", ""), s["cantidad"]
        ])
    return filas


def filas_ediciones(lista=None):
    if lista is None:
        lista = ediciones
    filas = []
    for e in lista:
        filas.append([
            e["idedicion"], e["entidad"], e["referencia"], e["accion"],
            e["fecha"], e["hora"], e["admin"], e["cambios"], e["motivo"]
        ])
    return filas


class Tabla(ctk.CTkFrame):
    """Tabla nativa (Treeview): un solo componente, sin parpadeos."""

    def __init__(self, padre, columnas, pesos=None, scroll=True, alto=300):
        super().__init__(padre, fg_color=BLANCO, border_width=1,
                         border_color=BORDE, corner_radius=12)
        self.columnas = list(columnas)
        self.con_scroll = scroll
        self.contador = 0
        self.funcion_doble = None
        pesos = pesos or [1] * len(self.columnas)
        px = self._apply_widget_scaling

        estilo = ttk.Style(self)
        estilo.theme_use("clam")
        estilo.layout("SOS.Treeview",
                      [("Treeview.treearea", {"sticky": "nswe"})])
        estilo.configure("SOS.Treeview", background=BLANCO,
                         fieldbackground=BLANCO, foreground=TEXTO,
                         borderwidth=0, rowheight=int(px(32)),
                         font=(FUENTE, -int(px(13))))
        estilo.map("SOS.Treeview",
                   background=[("selected", CELESTE_CLARO)],
                   foreground=[("selected", TEXTO)])
        estilo.configure("SOS.Treeview.Heading", background=AZUL_OSCURO,
                         foreground=BLANCO, relief="flat", borderwidth=0,
                         lightcolor=AZUL_OSCURO, darkcolor=AZUL_OSCURO,
                         bordercolor=AZUL_OSCURO,
                         padding=(int(px(8)), int(px(7))),
                         font=(FUENTE, -int(px(13)), "bold"))
        estilo.map("SOS.Treeview.Heading",
                   background=[("active", AZUL_OSCURO)])

        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        ids = [f"c{i}" for i in range(len(self.columnas))]
        self.arbol = ttk.Treeview(self, columns=ids, show="headings",
                                  style="SOS.Treeview",
                                  selectmode="browse",
                                  height=10 if scroll else 1)
        self.arbol.grid(row=0, column=0, sticky="nsew", padx=(8, 0),
                        pady=(8, 0))

        for cid, nombre, peso in zip(ids, self.columnas, pesos):
            ancho = int(px(max(70, peso * 55)))
            self.arbol.heading(cid, text=nombre, anchor="w")
            self.arbol.column(cid, width=ancho, minwidth=ancho,
                              stretch=True, anchor="w")

        if scroll:
            vertical = ctk.CTkScrollbar(self, command=self.arbol.yview,
                                        button_color=BORDE,
                                        button_hover_color=CELESTE)
            vertical.grid(row=0, column=1, sticky="ns", padx=(2, 4),
                          pady=(8, 0))
            horizontal = ctk.CTkScrollbar(self, orientation="horizontal",
                                          command=self.arbol.xview,
                                          button_color=BORDE,
                                          button_hover_color=CELESTE)
            horizontal.grid(row=1, column=0, sticky="ew", padx=8,
                            pady=(2, 6))
            self.arbol.configure(yscrollcommand=vertical.set,
                                 xscrollcommand=horizontal.set)
        else:
            self.arbol.grid_configure(padx=8, pady=8)

        self.arbol.tag_configure("par", background=BLANCO)
        self.arbol.tag_configure("impar", background=FILA_ALTERNA)
        for estado, color in COLOR_ESTADO.items():
            self.arbol.tag_configure(estado, foreground=color)
        for accion, color in COLOR_ACCION.items():
            self.arbol.tag_configure("a_" + accion, foreground=color)

        self.vacio = ctk.CTkLabel(self, text="No hay registros para mostrar.",
                                  text_color=TEXTO2, fg_color=BLANCO,
                                  height=24)
        self.arbol.bind("<Double-1>", self._doble_clic)

    def limpiar(self):
        self.arbol.delete(*self.arbol.get_children())
        self.contador = 0
        self.vacio.place_forget()

    def agregar(self, valores, iid=None):
        valores = [str(v) for v in valores]
        etiquetas = ["par" if self.contador % 2 == 0 else "impar"]
        if "Estado" in self.columnas:
            etiquetas.append(valores[self.columnas.index("Estado")])
        if "Acción" in self.columnas:
            etiquetas.append("a_" + valores[self.columnas.index("Acción")])
        iid = str(iid) if iid is not None else str(self.contador)
        self.arbol.insert("", "end", iid=iid, values=valores,
                          tags=etiquetas)
        self.contador += 1
        if not self.con_scroll:
            self.arbol.configure(height=self.contador)

    def terminar(self):
        if self.contador == 0:
            self.vacio.place(relx=0.5, rely=0.65, anchor="center")
            if not self.con_scroll:
                self.arbol.configure(height=2)

    def _doble_clic(self, evento):
        fila = self.arbol.identify_row(evento.y)
        if fila and self.funcion_doble:
            self.arbol.selection_set(fila)
            self.funcion_doble()

    def al_doble_clic(self, funcion):
        self.funcion_doble = funcion

    def seleccion(self):
        elegida = self.arbol.selection()
        return elegida[0] if elegida else None


class SistemaDonaciones(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Aldeas Infantiles SOS - Sistema de Donaciones")
        self.configure(fg_color=GRIS)
        self.geometry("1100x640+0+0")
        self.minsize(960, 560)

        self._pantalla_completa = False

        self.bind("<F11>", self.alternar_pantalla_completa)
        self.bind("<Escape>", self.salir_pantalla_completa)
        self.protocol("WM_DELETE_WINDOW", self._cerrar_app)

        self.usuario = ""
        self.nombre_admin = ""
        self.historial = []
        self.menu_botones = {}
        self.pantalla_actual = None
        self.periodo = PERIODOS[0]
        self.fuentes = {}
        self.cfg_grafica = {"metrica": METRICAS[0], "rango": "Últimos 30 días",
                            "agrupar": "Automático", "tipo": "Líneas",
                            "comparar": "Periodo anterior", "desde": "",
                            "hasta": "", "comp_desde": ""}
        self.vista_don = "Donaciones"
        self._rotar_id = None
        self._chips_fn = None

        if USUARIOS:
            self.pantalla_login()
        else:
            self.pantalla_crear_admin()

        # CustomTkinter termina de preparar la ventana después de abrirla;
        # por eso se maximiza con una pequeña espera.
        self.after(200, self.maximizar)

    # ------------------------------------------------ pantalla / tamaño

    def maximizar(self):
        try:
            self.state("zoomed")                  # Windows
        except tk.TclError:
            try:
                self.attributes("-zoomed", True)  # Linux
            except tk.TclError:
                pass

    def alternar_pantalla_completa(self, _evento=None):
        self._pantalla_completa = not self._pantalla_completa
        self.attributes("-fullscreen", self._pantalla_completa)

    def salir_pantalla_completa(self, _evento=None):
        if self._pantalla_completa:
            self.alternar_pantalla_completa()

    def _cerrar_app(self):
        if self.usuario:
            registrar_auditoria("Cierre de sesión", "Sistema",
                                "Salió del sistema (cerró la aplicación)")
        db.cerrar()
        self.destroy()

    def mostrar(self, pantalla):
        if not self.historial or self.historial[-1] != pantalla:
            self.historial.append(pantalla)
        self.abrir(pantalla)

    def atras(self):
        if len(self.historial) > 1:
            self.historial.pop()
            self.abrir(self.historial[-1])

    def abrir(self, pantalla):
        self.pantalla_actual = pantalla
        pantalla()
        for funcion, boton in self.menu_botones.items():
            if funcion == pantalla:
                boton.configure(fg_color=TURQUESA,
                                hover_color=TURQUESA_HOVER)
            else:
                boton.configure(fg_color=AZUL_OSCURO,
                                hover_color=MENU_HOVER)

    def fuente(self, tam=10, negrita=False):
        clave = (tam, negrita)
        if clave not in self.fuentes:
            self.fuentes[clave] = ctk.CTkFont(
                family=FUENTE, size=tam + 2,
                weight="bold" if negrita else "normal")
        return self.fuentes[clave]

    def limpiar(self):
        for widget in self.winfo_children():
            widget.destroy()

    def limpiar_contenido(self):
        for w in self.contenido.winfo_children():
            w.destroy()

    def etiqueta(self, padre, texto, tam=10, color=TEXTO, negrita=False,
                 **extra):
        return ctk.CTkLabel(padre, text=texto, text_color=color,
                            font=self.fuente(tam, negrita),
                            fg_color="transparent", **extra)

    def boton(self, padre, texto, comando, color=CELESTE, fg=BLANCO):
        ancho = max(110, len(texto) * 9 + 32)
        return ctk.CTkButton(padre, text=texto, command=comando,
                             fg_color=color,
                             hover_color=HOVER.get(color, AZUL_OSCURO),
                             text_color=fg, font=self.fuente(10, True),
                             corner_radius=8, height=36, width=ancho)

    def boton_menu(self, padre, texto, funcion):
        b = ctk.CTkButton(padre, text=texto,
                          command=lambda: self.mostrar(funcion),
                          fg_color=AZUL_OSCURO, hover_color=MENU_HOVER,
                          text_color=BLANCO, font=self.fuente(10, True),
                          corner_radius=8, height=36,
                          width=len(texto) * 9 + 36)
        b.pack(side="left", padx=(10, 0), pady=8)
        self.menu_botones[funcion] = b

    def entrada(self, padre, variable, ancho=250, **extra):
        return ctk.CTkEntry(padre, textvariable=variable, width=ancho,
                            height=34, fg_color=BLANCO, border_color=BORDE,
                            text_color=TEXTO, font=self.fuente(10), **extra)

    def lista(self, padre, variable, valores, ancho=250, comando=None):
        return ctk.CTkComboBox(
            padre, variable=variable, values=valores, width=ancho,
            height=34, state="readonly", fg_color=BLANCO,
            border_color=BORDE, button_color=CELESTE,
            button_hover_color=AZUL_OSCURO, text_color=TEXTO,
            dropdown_fg_color=BLANCO, dropdown_text_color=TEXTO,
            dropdown_hover_color=CELESTE_CLARO, font=self.fuente(10),
            dropdown_font=self.fuente(10), command=comando)

    def restringir(self, widget, tipo, maximo=None):
        """Hace que el campo solo acepte los caracteres de su tipo."""
        interno = getattr(widget, "_entry", None)
        if interno is None:
            return widget

        def validar(propuesto):
            if propuesto == getattr(widget, "_placeholder_text", None):
                return True
            return texto_permitido(tipo, propuesto, maximo)

        interno.configure(validate="key",
                          validatecommand=(self.register(validar), "%P"))
        return widget

    def marca(self, padre, nota="", requerido=True, variable=None,
              widget=None):
        marco = ctk.CTkFrame(padre, fg_color="transparent",
                             width=0, height=0)
        asterisco = None
        if requerido:
            asterisco = ctk.CTkLabel(marco, text="*", text_color=ROJO,
                                     font=self.fuente(12, True))
            asterisco.pack(side="left")
        if nota:
            ctk.CTkLabel(marco, text=nota, text_color=TEXTO2,
                         font=self.fuente(8)).pack(side="left", padx=(4, 0))
        if requerido and variable is not None:
            self.vincular_obligatorio(variable, widget, asterisco)
        return marco

    def vincular_obligatorio(self, variable, widget, asterisco):
        """El asterisco rojo desaparece cuando el dato ya está lleno, y el
        borde rojo de «falta este dato» se quita al escribir."""
        if widget is None:
            widgets = []
        elif isinstance(widget, (list, tuple)):
            widgets = list(widget)
        else:
            widgets = [widget]

        def actualizar(*_):
            lleno = bool(variable.get().strip())
            try:
                asterisco.configure(text="" if lleno else "*")
                if lleno:
                    for w in widgets:
                        w.configure(border_color=BORDE)
            except Exception:
                pass  # la pantalla ya fue cerrada

        variable.trace_add("write", actualizar)
        actualizar()

    def resaltar_falta(self, widget):
        for w in (widget if isinstance(widget, (list, tuple))
                  else [widget]):
            try:
                w.configure(border_color=ROJO, border_width=2)
            except Exception:
                pass

    def faltantes(self, pares):
        """pares = [(variable, widget), ...]. Pone borde rojo a los que
        están vacíos y enfoca el primero. Devuelve True si falta alguno."""
        primero = None
        for variable, widget in pares:
            if not variable.get().strip():
                self.resaltar_falta(widget)
                if primero is None:
                    primero = widget
        if primero is not None:
            if isinstance(primero, (list, tuple)):
                primero = primero[0]
            try:
                primero.focus()
            except Exception:
                pass
            return True
        return False

    def leyenda(self, padre):
        self.etiqueta(padre, "* Campo obligatorio", 9, ROJO, True).pack(
            anchor="w", padx=22, pady=(0, 6))

    def campo_vertical(self, padre, texto, variable, ancho=340, nota="",
                       valores=None, requerido=True, show=None, margen=0,
                       comando=None, filtro=None, maximo=None):
        self.etiqueta(padre, texto, 10, TEXTO2, True).pack(
            anchor="w", padx=margen, pady=(8, 0))

        fila = ctk.CTkFrame(padre, fg_color="transparent")
        fila.pack(anchor="w", padx=margen, pady=(2, 4))

        if valores is not None:
            w = self.lista(fila, variable, valores, ancho, comando)
        else:
            extra = {}
            if show:
                extra["show"] = show
            w = self.entrada(fila, variable, ancho, **extra)
            if filtro is None and (texto.startswith("Motivo")
                                   or texto == "Destino"):
                filtro = "texto"
            if filtro:
                self.restringir(w, filtro, maximo)
        w.pack(side="left")

        self.marca(fila, nota, requerido, variable, w).pack(
            side="left", padx=(6, 0))
        return w

    def enlazar_catalogo(self, categoria, producto, unidad, entrada_prod,
                         combo_prod, combo_uni):
        def aplicar(reiniciar=True):
            cat = categoria.get()
            if cat in CATEGORIAS_CATALOGO:
                nombres = productos_catalogo(cat)
                entrada_prod.pack_forget()
                combo_prod.configure(values=nombres)
                combo_prod.pack()
                if reiniciar or producto.get() not in nombres:
                    producto.set(nombres[0])
                unidades = unidades_catalogo(cat, producto.get())
            else:
                combo_prod.pack_forget()
                entrada_prod.pack()
                if reiniciar:
                    producto.set("")
                unidades = UNIDADES
            combo_uni.configure(values=unidades)
            if reiniciar or unidad.get() not in unidades:
                unidad.set(unidades[0])

        combo_prod.configure(command=lambda valor: aplicar(False))
        return aplicar

    def encabezado(self, padre, titulo, subtitulo=""):
        self.etiqueta(padre, titulo, 20, AZUL_OSCURO, True).pack(
            anchor="w", padx=22, pady=(18, 3))
        self.etiqueta(padre, subtitulo, 10, TEXTO2).pack(
            anchor="w", padx=22, pady=(0, 12))

    def crear_tabla(self, padre, columnas, pesos=None, scroll=True,
                    alto=300, margen=20):
        tabla = Tabla(padre, columnas, pesos, scroll, alto)
        tabla.pack(fill="both", expand=True, padx=margen, pady=8)
        return tabla

    def barra_busqueda(self, padre, comando):
        marco = ctk.CTkFrame(padre, fg_color="transparent")
        marco.pack(fill="x", padx=20, pady=(0, 5))

        self.etiqueta(marco, "Buscar:", 10, TEXTO2, True).pack(side="left")

        var = tk.StringVar()
        var.trace_add("write", lambda *args: comando())
        self.entrada(marco, var, 260,
                     placeholder_text="Escribe para buscar...").pack(
            side="left", padx=8)
        return marco, var

    def crear_ventana(self, titulo, ancho, alto):
        v = ctk.CTkToplevel(self)
        v.title(titulo)
        escala = self._get_window_scaling()
        ancho = min(ancho, int(self.winfo_screenwidth() / escala * 0.92))
        alto = min(alto, int(self.winfo_screenheight() / escala * 0.85))
        v.geometry(f"{ancho}x{alto}")
        v.configure(fg_color=BLANCO)
        v.transient(self)

        def tomar_foco():
            try:
                v.grab_set()
                v.focus()
            except tk.TclError:
                pass

        v.after(200, tomar_foco)
        return v

    def ventana_scroll(self, titulo, ancho, alto):
        v = self.crear_ventana(titulo, ancho, alto)
        zona = ctk.CTkScrollableFrame(v, fg_color=BLANCO, corner_radius=0)
        zona.pack(fill="both", expand=True)
        return v, zona

    def ventana_motivo(self, titulo, mensaje, al_confirmar,
                       texto_boton="Confirmar", color=VERDE):
        v = self.crear_ventana(titulo, 460, 340)

        self.etiqueta(v, mensaje, 10, TEXTO, wraplength=400,
                      justify="left").pack(anchor="w", padx=30,
                                           pady=(25, 5))
        self.etiqueta(v, "* Campo obligatorio", 9, ROJO, True).pack(
            anchor="w", padx=30)

        motivo = tk.StringVar()
        entrada = self.campo_vertical(
            v, "Motivo", motivo, 390, f"(mín. {MOTIVO_MIN} caracteres)",
            margen=30)
        entrada.focus()

        def confirmar():
            if len(motivo.get().strip()) < MOTIVO_MIN:
                self.resaltar_falta(entrada)
                entrada.focus()
                return
            texto = motivo.get().strip()
            v.destroy()
            al_confirmar(texto)

        botones = ctk.CTkFrame(v, fg_color=BLANCO)
        botones.pack(pady=20)
        self.boton(botones, "Cancelar", v.destroy,
                   CELESTE_CLARO, AZUL_OSCURO).pack(side="left", padx=5)
        self.boton(botones, texto_boton, confirmar, color).pack(
            side="left", padx=5)

    def exportar_csv(self, nombre, encabezados, filas):
        ruta = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Archivo CSV", "*.csv")],
            initialfile=nombre)

        if not ruta:
            return

        try:
            with open(ruta, "w", newline="", encoding="utf-8-sig") as f:
                escritor = csv.writer(f)
                escritor.writerow(encabezados)
                escritor.writerows(filas)
        except OSError as error:
            messagebox.showerror("Error", f"No se pudo guardar:\n{error}")
            return

        registrar_auditoria("Exportación", "Archivos",
                            f"Exportó «{os.path.basename(ruta)}» "
                            f"({len(filas)} filas)")
        messagebox.showinfo("Exportación", "Archivo exportado correctamente.")

    def guardar_texto(self, nombre, texto):
        ruta = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Texto", "*.txt")],
            initialfile=nombre)

        if not ruta:
            return

        try:
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(texto)
        except OSError as error:
            messagebox.showerror("Error", f"No se pudo guardar:\n{error}")
            return

        registrar_auditoria("Exportación", "Archivos",
                            f"Guardó el archivo «{os.path.basename(ruta)}»")
        messagebox.showinfo("Guardado", "Archivo guardado correctamente.")

    def dibujar_ediciones(self, padre, lista, ancho=900):
        if not lista:
            self.etiqueta(padre, "Todavía no hay ediciones registradas.",
                          10, TEXTO2).pack(pady=20)
            return

        for e in reversed(lista[-MAX_FILAS:]):
            caja = ctk.CTkFrame(padre, fg_color=BLANCO, border_width=1,
                                border_color=BORDE, corner_radius=10)
            caja.pack(fill="x", padx=12, pady=4)

            self.etiqueta(caja, f"{e['entidad']} {e['referencia']}  ·  "
                                f"{e['accion']}", 11, AZUL_OSCURO,
                          True).pack(anchor="w", padx=14, pady=(10, 0))
            self.etiqueta(caja, f"Cuándo: {e['fecha']} a las {e['hora']}"
                                f"   ·   Editado por: {e['admin']}",
                          10, TEXTO2).pack(anchor="w", padx=14, pady=(2, 0))
            self.etiqueta(caja, "Cómo: " + e["cambios"], 10, TEXTO,
                          wraplength=ancho, justify="left").pack(
                anchor="w", padx=14, pady=(2, 0))
            self.etiqueta(caja, "Por qué: " + e["motivo"], 10, TEXTO,
                          wraplength=ancho, justify="left").pack(
                anchor="w", padx=14, pady=(2, 10))

    def ventana_ediciones(self, entidad, id_registro, titulo):
        v, zona = self.ventana_scroll(titulo, 680, 600)
        self.etiqueta(zona, titulo, 14, AZUL_OSCURO, True).pack(
            anchor="w", padx=14, pady=(15, 8))
        self.dibujar_ediciones(zona, ediciones_de(entidad, id_registro),
                               560)

    def base_acceso(self, titulo, subtitulo, estadisticas=False):
        self.limpiar()
        self.historial = []
        self.menu_botones = {}
        if self._rotar_id:
            try:
                self.after_cancel(self._rotar_id)
            except tk.TclError:
                pass
            self._rotar_id = None

        # Fondo a pantalla completa (foto o ilustración de niños)
        fondo = ctk.CTkLabel(self, text="", fg_color=AZUL_OSCURO)
        fondo.place(x=0, y=0, relwidth=1, relheight=1)

        # Cabecera con frases positivas
        banner = ctk.CTkFrame(self, fg_color=BLANCO, corner_radius=16,
                              border_width=1, border_color=BORDE)
        self.etiqueta(banner, "ALDEAS INFANTILES SOS", 16, CELESTE,
                      True).pack(padx=34, pady=(10, 0))
        frase = self.etiqueta(banner, FRASES_LOGIN[0], 11, TEXTO2)
        frase.pack(padx=34, pady=(0, 10))

        def rotar(i=0):
            try:
                frase.configure(text=FRASES_LOGIN[i % len(FRASES_LOGIN)])
                self._rotar_id = self.after(5000, lambda: rotar(i + 1))
            except tk.TclError:
                self._rotar_id = None
        rotar()

        # Tarjeta central con el formulario
        exterior = ctk.CTkFrame(self, fg_color=BLANCO, corner_radius=20,
                                border_width=1, border_color=BORDE)
        exterior.place(relx=0.5, rely=0.5 if not estadisticas else 0.47,
                       anchor="center")
        tarjeta = ctk.CTkFrame(exterior, fg_color=BLANCO)
        tarjeta.pack(padx=40, pady=30)

        self.etiqueta(tarjeta, titulo, 22, AZUL_OSCURO, True).pack(
            pady=(0, 5))
        self.etiqueta(tarjeta, subtitulo, 10, TEXTO2,
                      justify="center").pack(pady=(0, 10))
        self.etiqueta(tarjeta, "* Campo obligatorio", 9, ROJO, True).pack(
            anchor="w")

        # Panel de datos positivos
        panel = None
        if estadisticas:
            r = calcular_resumen(donaciones)
            panel = ctk.CTkFrame(self, fg_color=BLANCO, corner_radius=16,
                                 border_width=1, border_color=BORDE)
            if r["donaciones"] == 0:
                self.etiqueta(
                    panel, "Cada donación se convierte en alimento, salud y "
                           "educación para la niñez.", 11, AZUL_OSCURO,
                    True).pack(padx=30, pady=16)
            else:
                self.etiqueta(panel, "Lo que juntos hemos logrado", 11,
                              TEXTO2, True).pack(pady=(10, 0))
                fila = ctk.CTkFrame(panel, fg_color="transparent")
                fila.pack(padx=24, pady=(0, 10))
                datos = [
                    (f"{r['donaciones']:,}", "donaciones recibidas", CELESTE),
                    (f"{r['donantes']:,}", "personas y empresas solidarias",
                     TURQUESA_HOVER),
                    (f"{r['por_estado']['Despachada']:,}",
                     "donaciones ya entregadas", VERDE),
                    (f"Bs {r['bs']:,.0f}", "recaudados en bolivianos",
                     AZUL_OSCURO),
                    (f"{r['articulos']:,}", "artículos donados", AMARILLO),
                ]
                for i, (num, texto, color) in enumerate(datos):
                    col = ctk.CTkFrame(fila, fg_color="transparent")
                    col.grid(row=0, column=i, padx=16)
                    self.etiqueta(col, num, 20, color, True).pack()
                    self.etiqueta(col, texto, 9, TEXTO2).pack()

        pendiente = {"tarea": None, "tam": None}

        def pintar():
            pendiente["tarea"] = None
            try:
                w, h = fondo.winfo_width(), fondo.winfo_height()
                if w < 50 or h < 50:
                    return
                if pendiente["tam"] != (w, h):
                    pendiente["tam"] = (w, h)
                    from PIL import Image, ImageOps
                    esc = self._get_window_scaling()
                    img = ImageOps.fit(
                        fondo_login_base(),
                        (max(1, int(w * esc)), max(1, int(h * esc))),
                        Image.LANCZOS)
                    self._fondo_img = ctk.CTkImage(
                        light_image=img, dark_image=img, size=(w, h))
                    fondo.configure(image=self._fondo_img)
                # En ventanas bajas se ocultan los adornos para que el
                # formulario siempre quede completo.
                if h >= 700:
                    banner.place(relx=0.5, rely=0.03, anchor="n")
                else:
                    banner.place_forget()
                if panel is not None:
                    if h >= 800:
                        panel.place(relx=0.5, rely=0.97, anchor="s")
                    else:
                        panel.place_forget()
            except tk.TclError:
                pass

        def programar(_evento=None):
            if pendiente["tarea"] is not None:
                try:
                    fondo.after_cancel(pendiente["tarea"])
                except tk.TclError:
                    pass
            pendiente["tarea"] = fondo.after(120, pintar)

        fondo.bind("<Configure>", programar)
        self.after(60, pintar)
        return tarjeta

    def pantalla_crear_admin(self):
        tarjeta = self.base_acceso(
            "Crear administrador",
            "Es la primera vez que se abre el sistema.\n"
            "Registra la cuenta que administrará las donaciones.")

        nombre = tk.StringVar()
        usuario = tk.StringVar()
        clave = tk.StringVar()
        confirmar = tk.StringVar()
        entradas = []
        guardando = {"activo": False}

        entrada_nombre = self.campo_vertical(tarjeta, "Nombre completo",
                                             nombre, 340, filtro="nombre",
                                             maximo=100)
        entradas.append(entrada_nombre)
        entrada_usuario = self.campo_vertical(
            tarjeta, "Usuario", usuario, 340, "(mín. 4 caracteres)",
            filtro="usuario")
        entradas.append(entrada_usuario)
        entrada_clave = self.campo_vertical(
            tarjeta, "Contraseña", clave, 340,
            f"(mín. {CLAVE_MIN} caracteres)", show="*")
        entradas.append(entrada_clave)
        aviso_largo = self.etiqueta(tarjeta, " ", 9, ROJO, True)
        aviso_largo.pack(anchor="w")
        entrada_confirmar = self.campo_vertical(
            tarjeta, "Confirmar contraseña", confirmar, 340, show="*")
        entradas.append(entrada_confirmar)
        aviso_coincide = self.etiqueta(tarjeta, " ", 9, VERDE, True)
        aviso_coincide.pack(anchor="w")

        def revisar(*_):
            c, k = clave.get(), confirmar.get()
            if c and len(c) < CLAVE_MIN:
                aviso_largo.configure(
                    text=f"Faltan {CLAVE_MIN - len(c)} caracteres "
                         f"(mínimo {CLAVE_MIN}).", text_color=ROJO)
            else:
                aviso_largo.configure(text=" ")
            if not k:
                aviso_coincide.configure(text=" ")
            elif c == k:
                aviso_coincide.configure(text="Las contraseñas coinciden",
                                         text_color=VERDE)
            else:
                aviso_coincide.configure(
                    text="Las contraseñas no coinciden", text_color=ROJO)

        clave.trace_add("write", revisar)
        confirmar.trace_add("write", revisar)

        for i in range(len(entradas) - 1):
            entradas[i].bind(
                "<Return>", lambda e, sig=entradas[i + 1]: sig.focus())
        entradas[-1].bind("<Return>", lambda e: guardar())
        entradas[0].focus()

        ver = tk.BooleanVar()

        def alternar():
            simbolo = "" if ver.get() else "*"
            entrada_clave.configure(show=simbolo)
            entrada_confirmar.configure(show=simbolo)

        ctk.CTkCheckBox(tarjeta, text="Mostrar contraseña", variable=ver,
                        command=alternar, text_color=TEXTO2,
                        fg_color=CELESTE, hover_color=AZUL_OSCURO,
                        font=self.fuente(9), checkbox_width=20,
                        checkbox_height=20).pack(anchor="w", pady=(8, 0))

        def guardar():
            if guardando["activo"]:
                return

            if self.faltantes([(nombre, entrada_nombre),
                               (usuario, entrada_usuario),
                               (clave, entrada_clave),
                               (confirmar, entrada_confirmar)]):
                return

            if " " in usuario.get().strip() or len(usuario.get().strip()) < 4:
                self.resaltar_falta(entrada_usuario)
                entrada_usuario.focus()
                messagebox.showwarning(
                    "Usuario inválido",
                    "El usuario debe tener mínimo 4 caracteres y "
                    "no llevar espacios.")
                return

            if len(clave.get()) < CLAVE_MIN:
                self.resaltar_falta(entrada_clave)
                entrada_clave.focus()
                return

            if clave.get() != confirmar.get():
                self.resaltar_falta([entrada_clave, entrada_confirmar])
                entrada_confirmar.focus()
                return

            guardando["activo"] = True
            boton_guardar.configure(state="disabled")
            try:
                registrar_usuario(nombre.get().strip(),
                                  usuario.get().strip(), clave.get())
            except ValueError as error:
                guardando["activo"] = False
                boton_guardar.configure(state="normal")
                messagebox.showwarning("Atención", str(error))
                return

            usuario_creado = usuario.get().strip().lower()
            messagebox.showinfo("Cuenta creada",
                                "El administrador fue creado correctamente.")
            self.iniciar_sesion(usuario_creado)

        boton_guardar = self.boton(tarjeta, "Crear cuenta y entrar", guardar,
                                   CELESTE)
        boton_guardar.pack(fill="x", pady=(18, 0))

    def pantalla_login(self):
        tarjeta = self.base_acceso(
            "Acceso al sistema",
            "Ingresa tus credenciales para continuar.", estadisticas=True)

        usuario = tk.StringVar()
        clave = tk.StringVar()

        entrada_usuario = self.campo_vertical(tarjeta, "Usuario",
                                              usuario, 340)
        entrada_clave = self.campo_vertical(tarjeta, "Contraseña",
                                            clave, 340, show="*")

        entrada_usuario.bind("<Return>", lambda e: entrada_clave.focus())
        entrada_clave.bind("<Return>", lambda e: ingresar())
        entrada_usuario.focus()

        ver = tk.BooleanVar()

        def alternar():
            entrada_clave.configure(show="" if ver.get() else "*")

        ctk.CTkCheckBox(tarjeta, text="Mostrar contraseña", variable=ver,
                        command=alternar, text_color=TEXTO2,
                        fg_color=CELESTE, hover_color=AZUL_OSCURO,
                        font=self.fuente(9), checkbox_width=20,
                        checkbox_height=20).pack(anchor="w", pady=(8, 0))

        def ingresar():
            if self.faltantes([(usuario, entrada_usuario),
                               (clave, entrada_clave)]):
                return
            if validar_usuario(usuario.get().strip(), clave.get()):
                self.iniciar_sesion(usuario.get().strip().lower())
            else:
                registrar_auditoria(
                    "Intento fallido", "Sistema",
                    "Usuario o contraseña incorrectos (o usuario inactivo)",
                    usuario=usuario.get().strip().lower(), nombre="",
                    rol="")
                clave.set("")
                messagebox.showerror("Acceso denegado",
                                     "Usuario o contraseña incorrectos.")

        self.boton(tarjeta, "Ingresar", ingresar, CELESTE).pack(
            fill="x", pady=(18, 0))

    def iniciar_sesion(self, usuario):
        self.usuario = usuario
        self.nombre_admin = USUARIOS[usuario]["nombre"]
        if not permisos_de(usuario):
            messagebox.showwarning(
                "Sin permisos", "Tu rol no tiene permisos asignados.")
            self.pantalla_login()
            return
        SESION.update(usuario=usuario, nombre=self.nombre_admin,
                      rol=nombre_rol(USUARIOS[usuario]["rol"]))
        registrar_auditoria("Inicio de sesión", "Sistema",
                            "Ingresó al sistema")
        self.panel_admin()

    def puede(self, permiso):
        return permiso in permisos_de(self.usuario)

    def panel_admin(self):
        self.limpiar()
        self.menu_botones = {}

        barra = ctk.CTkFrame(self, fg_color=CELESTE, corner_radius=0,
                             height=64)
        barra.pack(fill="x")
        barra.pack_propagate(False)

        self.boton(barra, "←  Atrás", self.atras, AZUL_OSCURO).pack(
            side="left", padx=(15, 5))

        ctk.CTkLabel(barra, text="ALDEAS INFANTILES SOS", text_color=BLANCO,
                     font=self.fuente(15, True)).pack(side="left", padx=15)

        # Los elementos de la derecha se colocan antes de que falte espacio
        self.boton(barra, "Cerrar sesión", self.cerrar_sesion, ROJO).pack(
            side="right", padx=15)

        ctk.CTkLabel(barra, text=f"{nombre_rol(USUARIOS[self.usuario]['rol'])}: "
                          f"{self.nombre_admin}",
                     text_color=BLANCO,
                     font=self.fuente(10, True)).pack(side="right", padx=10)

        menu = ctk.CTkFrame(self, fg_color=AZUL_OSCURO, corner_radius=0,
                            height=52)
        menu.pack(fill="x")
        menu.pack_propagate(False)

        opciones = [
            ("Reportes", self.reportes, ("ver_reportes",)),
            ("Nueva donación", self.nuevo_donador, ("registrar_donacion",)),
            ("Donaciones", self.lista_donaciones,
             ("ver_donaciones", "ver_movimientos")),
            ("Donantes", self.lista_donantes, ("ver_donantes",)),
            ("Auditoría", self.auditoria, ("__admin__",)),
            ("Configuración", self.configuracion, ("configuracion",)),
        ]

        permitidas = [(n, f) for n, f, ps in opciones
                      if (self.es_admin() if ps == ("__admin__",)
                          else any(self.puede(p) for p in ps))]
        for nombre, funcion in permitidas:
            self.boton_menu(menu, nombre, funcion)

        self.contenido = ctk.CTkFrame(self, fg_color=GRIS, corner_radius=0)
        self.contenido.pack(fill="both", expand=True)

        self.historial = []
        self.mostrar(permitidas[0][1])

    def cerrar_sesion(self):
        if messagebox.askyesno("Cerrar sesión", "¿Seguro que deseas salir?"):
            registrar_auditoria("Cierre de sesión", "Sistema",
                                "Cerró sesión")
            SESION.update(usuario="", nombre="", rol="")
            self.usuario = ""
            self.nombre_admin = ""
            self.pantalla_login()

    def seccion_titulo(self, padre, texto, detalle=""):
        marco = ctk.CTkFrame(padre, fg_color="transparent")
        marco.pack(fill="x", padx=22, pady=(18, 4))
        self.etiqueta(marco, texto, 14, AZUL_OSCURO, True).pack(side="left")
        if detalle:
            self.etiqueta(marco, detalle, 10, TEXTO2).pack(
                side="left", padx=(12, 0))

    def tarjeta_kpi(self, padre, fila, col, titulo, valor, color,
                    variacion_texto=("", TEXTO2)):
        caja = ctk.CTkFrame(padre, fg_color=BLANCO, border_width=1,
                            border_color=BORDE, corner_radius=12)
        caja.grid(row=fila, column=col, padx=5, pady=5, sticky="nsew")
        ctk.CTkFrame(caja, fg_color=color, width=6, height=10,
                     corner_radius=3).pack(side="left", fill="y",
                                           padx=(8, 0), pady=10)
        cuerpo = ctk.CTkFrame(caja, fg_color="transparent")
        cuerpo.pack(side="left", fill="both", expand=True)
        self.etiqueta(cuerpo, titulo, 10, TEXTO2).pack(
            anchor="w", padx=12, pady=(10, 0))
        self.etiqueta(cuerpo, str(valor), 20, AZUL_OSCURO, True).pack(
            anchor="w", padx=12)
        self.etiqueta(cuerpo, variacion_texto[0] or " ", 9,
                      variacion_texto[1], True).pack(
            anchor="w", padx=12, pady=(0, 10))

    def tarjeta_barras(self, padre, fila, col, titulo, datos, sufijo=""):
        """datos = [(etiqueta, valor, color)]; barras horizontales."""
        caja = ctk.CTkFrame(padre, fg_color=BLANCO, border_width=1,
                            border_color=BORDE, corner_radius=12)
        caja.grid(row=fila, column=col, padx=5, pady=5, sticky="nsew")
        self.etiqueta(caja, titulo, 11, AZUL_OSCURO, True).pack(
            anchor="w", padx=16, pady=(12, 6))
        total = sum(v for _, v, _ in datos)
        if total <= 0:
            self.etiqueta(caja, "Sin datos en este periodo.", 10,
                          TEXTO2).pack(anchor="w", padx=16, pady=(0, 14))
            return
        maximo = max(v for _, v, _ in datos)
        cuerpo = ctk.CTkFrame(caja, fg_color="transparent")
        cuerpo.pack(fill="x", padx=16, pady=(0, 12))
        cuerpo.columnconfigure(1, weight=1)
        for i, (etiqueta, valor, color) in enumerate(datos):
            self.etiqueta(cuerpo, etiqueta, 10, TEXTO).grid(
                row=i, column=0, sticky="w", pady=4, padx=(0, 10))
            barra = ctk.CTkProgressBar(cuerpo, height=12, corner_radius=6,
                                       fg_color=GRIS, progress_color=color)
            barra.set(valor / maximo if maximo else 0)
            barra.grid(row=i, column=1, sticky="ew", pady=4)
            texto = (f"{valor:,.2f}" if isinstance(valor, float)
                     else f"{valor:,}")
            self.etiqueta(cuerpo, f"{texto}{sufijo}  ·  "
                                  f"{valor / total * 100:.0f}%", 10,
                          TEXTO2, True).grid(row=i, column=2, sticky="e",
                                             pady=4, padx=(10, 0))

    def reportes(self):
        self.limpiar_contenido()

        p = ctk.CTkScrollableFrame(self.contenido, fg_color=GRIS,
                                   corner_radius=0)
        p.pack(fill="both", expand=True)

        lista = donaciones_del_periodo(self.periodo)
        r = calcular_resumen(lista)
        previas = periodo_anterior(self.periodo)
        ra = calcular_resumen(previas) if previas is not None else None

        self.encabezado(p, "Reportes",
                        "Evolución, comparaciones y resumen de las "
                        "donaciones registradas.")

        # El plano cartesiano va primero, encima de todo lo demás
        self.grafica_donaciones(p)

        self.seccion_titulo(p, "Resumen del periodo")

        barra = ctk.CTkFrame(p, fg_color="transparent")
        barra.pack(fill="x", padx=20, pady=(0, 4))

        self.etiqueta(barra, "Periodo del resumen:", 10, TEXTO2,
                      True).pack(side="left")

        periodo_var = tk.StringVar(value=self.periodo)

        def cambiar_periodo(valor=None):
            self.periodo = periodo_var.get()
            self.reportes()

        self.lista(barra, periodo_var, PERIODOS, 160,
                   cambiar_periodo).pack(side="left", padx=8)

        encabezados_dnt = ["ID", "Nombre", "Tipo", "Teléfono", "Correo",
                           "Dirección", "Donaciones", "Editado"]

        if self.puede("exportar"):
            self.boton(barra, "Reporte (.txt)",
                       lambda: self.guardar_texto(
                           "reporte_donaciones.txt",
                           texto_reporte(self.periodo, r, self.nombre_admin)),
                       AZUL_OSCURO).pack(side="right", padx=4)
            self.boton(barra, "Donantes (CSV)",
                       lambda: self.exportar_csv("donantes.csv", encabezados_dnt,
                                                 filas_donantes()),
                       AZUL_OSCURO).pack(side="right", padx=4)
            self.boton(barra, "Donaciones (CSV)",
                       lambda: self.exportar_csv("donaciones.csv",
                                                 COLUMNAS_DONACIONES,
                                                 filas_donaciones(lista)),
                       CELESTE).pack(side="right", padx=4)

        tarjetas = ctk.CTkFrame(p, fg_color="transparent")
        tarjetas.pack(fill="x", padx=15, pady=4)
        tarjetas.columnconfigure((0, 1, 2), weight=1, uniform="kpi")

        def delta(clave):
            if ra is None:
                return ("", TEXTO2)
            return texto_variacion(r[clave], ra[clave])

        datos = [
            ("Donaciones totales", r["donaciones"], CELESTE,
             delta("donaciones")),
            ("Donantes activos", r["donantes"], TURQUESA, delta("donantes")),
            ("Sedes", r["sedes"], AZUL_OSCURO, ("", TEXTO2)),
            ("Dinero recibido (Bs)", f"{r['bs']:,.2f}", VERDE, delta("bs")),
            ("Dinero recibido (USD)", f"{r['usd']:,.2f}", AMARILLO,
             delta("usd")),
            ("Artículos recibidos", f"{r['articulos']:,}", ROJO,
             delta("articulos")),
        ]
        for i, (titulo, valor, color, var) in enumerate(datos):
            self.tarjeta_kpi(tarjetas, i // 3, i % 3, titulo, valor, color,
                             var)

        self.etiqueta(p, f"Promedio por donación en bolivianos: "
                         f"Bs {r['promedio']:.2f}", 10, TEXTO2).pack(
            anchor="w", padx=22, pady=(2, 0))

        self.seccion_titulo(p, "Distribución", f"({self.periodo.lower()})")
        dist = ctk.CTkFrame(p, fg_color="transparent")
        dist.pack(fill="x", padx=15)
        dist.columnconfigure((0, 1), weight=1, uniform="dist")
        self.tarjeta_barras(dist, 0, 0, "Donaciones por estado",
                            [(e, r["por_estado"][e], COLOR_ESTADO[e])
                             for e in ESTADOS])
        self.tarjeta_barras(dist, 0, 1, "Donaciones por tipo",
                            [("Dinero", r["por_tipo"]["Dinero"], CELESTE),
                             ("Artículos", r["por_tipo"]["Artículos"],
                              TURQUESA)])
        self.tarjeta_barras(
            dist, 1, 0, "Dinero por método de pago (Bs)",
            [(m, float(r["por_metodo"].get(m, 0)), c)
             for m, c in (("QR", VERDE), ("Efectivo", AMARILLO))])
        colores_cat = [CELESTE, TURQUESA, VERDE, AMARILLO, ROJO, PLOMO]
        self.tarjeta_barras(
            dist, 1, 1, "Artículos por categoría",
            [(c, r["por_categoria"].get(c, 0), colores_cat[i])
             for i, c in enumerate(CATEGORIAS)])

        self.seccion_titulo(p, "Donaciones por ODS")

        tabla_ods = self.crear_tabla(p, ("ODS", "Nombre", "Donaciones"),
                                     [2, 6, 2], scroll=False)
        for numero, total in r["por_ods"].items():
            tabla_ods.agregar((f"ODS {numero}", ODS[numero][0], total))
        tabla_ods.terminar()

        self.seccion_titulo(p, "Últimas 5 donaciones")

        ultimas = self.crear_tabla(
            p, ("ID", "Donante", "Tipo", "Fecha", "Hora", "Estado"),
            [1, 4, 2, 2, 2, 2], scroll=False)
        for d in reversed(lista[-5:]):
            ultimas.agregar((d["iddonacion"],
                             nombre_completo(obtener_donante(d)),
                             d["tipo_donacion"], d["fecha"], d["hora"],
                             d["estado"]))
        ultimas.terminar()

    def grafica_donaciones(self, padre):
        """Plano cartesiano con métricas, rangos, agrupación y comparación
        contra fechas anteriores."""
        cfg = self.cfg_grafica
        marco = ctk.CTkFrame(padre, fg_color=BLANCO, border_width=1,
                             border_color=BORDE, corner_radius=12)
        marco.pack(fill="x", padx=20, pady=(0, 4))

        self.etiqueta(marco, "Evolución de las donaciones", 14, AZUL_OSCURO,
                      True).pack(anchor="w", padx=16, pady=(12, 0))
        subtitulo = self.etiqueta(marco, "", 10, TEXTO2, wraplength=1000,
                                  justify="left")
        subtitulo.pack(anchor="w", padx=16, pady=(0, 6))

        v = {k: tk.StringVar(value=cfg[k]) for k in cfg}

        def guardar_cfg(*_):
            for k in v:
                cfg[k] = v[k].get()

        for var in v.values():
            var.trace_add("write", guardar_cfg)

        def grupo(padre_, titulo):
            g = ctk.CTkFrame(padre_, fg_color="transparent")
            g.pack(side="left", padx=(0, 12))
            self.etiqueta(g, titulo, 9, TEXTO2, True).pack(anchor="w")
            return g

        fila1 = ctk.CTkFrame(marco, fg_color="transparent")
        fila1.pack(fill="x", padx=16, pady=(0, 2))
        self.lista(grupo(fila1, "Qué medir"), v["metrica"], METRICAS, 200,
                   lambda x: dibujar()).pack()
        self.lista(grupo(fila1, "Rango de fechas"), v["rango"], RANGOS, 170,
                   lambda x: cambio_rango()).pack()
        self.lista(grupo(fila1, "Agrupar por"), v["agrupar"], AGRUPACIONES,
                   130, lambda x: dibujar()).pack()
        ctk.CTkSegmentedButton(
            grupo(fila1, "Tipo de gráfico"), values=["Líneas", "Barras"],
            variable=v["tipo"], command=lambda x: dibujar(),
            font=self.fuente(10, True), selected_color=AZUL_OSCURO,
            selected_hover_color=MENU_HOVER).pack()

        fila2 = ctk.CTkFrame(marco, fg_color="transparent")
        fila2.pack(fill="x", padx=16, pady=(4, 2))
        self.lista(grupo(fila2, "Comparar con"), v["comparar"],
                   COMPARACIONES, 250, lambda x: cambio_rango()).pack()
        g_desde = grupo(fila2, "Desde (dd/mm/aaaa)")
        e1 = self.entrada(g_desde, v["desde"], 120)
        e1.pack()
        g_hasta = grupo(fila2, "Hasta (dd/mm/aaaa)")
        e2 = self.entrada(g_hasta, v["hasta"], 120)
        e2.pack()
        g_comp = grupo(fila2, "Comparar desde (dd/mm/aaaa)")
        e3 = self.entrada(g_comp, v["comp_desde"], 120)
        e3.pack()
        g_aplicar = grupo(fila2, " ")
        self.boton(g_aplicar, "Aplicar", lambda: dibujar(), CELESTE).pack()
        for e in (e1, e2, e3):
            self.restringir(e, "fecha")
            e.bind("<Return>", lambda ev: dibujar())

        aviso = self.etiqueta(marco, "", 10, ROJO, True)
        aviso.pack(anchor="w", padx=16)

        def cambio_rango():
            hoy = datetime.now().date()
            for g in (g_desde, g_hasta, g_comp):
                g.pack_forget()
            if v["rango"].get() == "Personalizado":
                if not v["desde"].get():
                    v["desde"].set(fecha_texto(hoy - timedelta(days=29)))
                if not v["hasta"].get():
                    v["hasta"].set(fecha_texto(hoy))
                g_desde.pack(side="left", padx=(0, 12), before=g_aplicar)
                g_hasta.pack(side="left", padx=(0, 12), before=g_aplicar)
            if v["comparar"].get() == "Fechas personalizadas":
                if not v["comp_desde"].get():
                    v["comp_desde"].set(fecha_texto(hoy - timedelta(days=59)))
                g_comp.pack(side="left", padx=(0, 12), before=g_aplicar)
            dibujar()

        # Tarjetas de resumen del gráfico
        kpis = ctk.CTkFrame(marco, fg_color="transparent")
        kpis.pack(fill="x", padx=12, pady=(6, 0))
        kpis.columnconfigure((0, 1, 2, 3, 4), weight=1, uniform="gk")
        etiquetas_kpi = []
        for i in range(5):
            caja = ctk.CTkFrame(kpis, fg_color=GRIS, corner_radius=10)
            caja.grid(row=0, column=i, padx=4, pady=4, sticky="nsew")
            t = self.etiqueta(caja, "", 9, TEXTO2, True)
            t.pack(anchor="w", padx=10, pady=(6, 0))
            val = self.etiqueta(caja, "", 15, AZUL_OSCURO, True)
            val.pack(anchor="w", padx=10)
            det = self.etiqueta(caja, "", 9, TEXTO2)
            det.pack(anchor="w", padx=10, pady=(0, 6))
            etiquetas_kpi.append((t, val, det))

        escala = marco._apply_widget_scaling(1.0)

        def px(n):
            return int(n * escala)

        def letra(n, *estilo):
            return (FUENTE, -px(n), *estilo)

        lienzo = tk.Canvas(marco, height=px(410), width=1, bg=BLANCO,
                           highlightthickness=0, bd=0)
        lienzo.pack(fill="x", padx=12, pady=(2, 12))
        pendiente = {"tarea": None}
        est = {}

        def calcular():
            hoy = datetime.now().date()
            rango = v["rango"].get()
            if rango == "Personalizado":
                a, b = parse_fecha(v["desde"].get()), \
                    parse_fecha(v["hasta"].get())
                if not a or not b:
                    raise ValueError("Escribe «Desde» y «Hasta» con el "
                                     "formato dd/mm/aaaa.")
                if a > b:
                    raise ValueError("«Desde» no puede ser mayor que "
                                     "«Hasta».")
                if (b - a).days > 3660:
                    raise ValueError("El rango máximo es de 10 años.")
            else:
                a, b = rango_principal(rango, hoy)

            modo = v["agrupar"].get()
            if modo == "Automático":
                modo = modo_automatico(a, b)
            tramos = tramos_entre(a, b, modo)
            nota = ""
            while len(tramos) > MAX_TRAMOS and modo != "Año":
                modo = ORDEN_MODOS[ORDEN_MODOS.index(modo) + 1]
                tramos = tramos_entre(a, b, modo)
                nota = f" (se agrupó por {modo.lower()} para que se vea bien)"

            comp, tramos_c = v["comparar"].get(), None
            if comp == "Periodo anterior":
                c = a - timedelta(days=(b - a).days + 1)
            elif comp == "Mismo periodo del año anterior":
                c = sumar_meses(a, -12)
            elif comp == "Fechas personalizadas":
                c = parse_fecha(v["comp_desde"].get())
                if not c:
                    raise ValueError("Escribe la fecha de comparación con "
                                     "el formato dd/mm/aaaa.")
            else:
                c = None
            if c:
                tramos_c = tramos_desde(c, len(tramos), modo)

            metrica = v["metrica"].get()
            agg = agregador_metrica(metrica)
            act = [agg(x, y) for x, y in tramos]
            cmp_ = [agg(x, y) for x, y in tramos_c] if tramos_c else None
            return {"metrica": metrica, "modo": modo, "a": a, "b": b,
                    "tramos": tramos, "tramos_c": tramos_c, "nota": nota,
                    "vals": [x[0] for x in act], "ns": [x[1] for x in act],
                    "valc": [x[0] for x in cmp_] if cmp_ else None,
                    "nsc": [x[1] for x in cmp_] if cmp_ else None}

        def resumir(dt):
            m, modo, vals, valc = dt["metrica"], dt["modo"], dt["vals"], \
                dt["valc"]
            fv = lambda x: formato_valor(x, m)
            total, n = sum(vals), len(vals)
            txt = (f"{m}  ·  {etiqueta_rango(dt['a'], dt['b'])}  ·  "
                   f"agrupado por {modo.lower()}")
            if dt["tramos_c"]:
                txt += (f"  ·  comparado con "
                        f"{etiqueta_rango(dt['tramos_c'][0][0], dt['tramos_c'][-1][1])}")
            subtitulo.configure(text=txt + dt["nota"])

            k = etiquetas_kpi
            k[0][0].configure(text="TOTAL DEL RANGO")
            k[0][1].configure(text=fv(total))
            k[0][2].configure(text=f"{sum(dt['ns'])} donaciones")
            if valc is not None:
                tc = sum(valc)
                dif, pct = variacion(total, tc)
                k[1][0].configure(text="TOTAL DE LA COMPARACIÓN")
                k[1][1].configure(text=fv(tc))
                k[1][2].configure(text=f"{sum(dt['nsc'])} donaciones")
                color = VERDE if dif > 0 else ROJO if dif < 0 else TEXTO2
                flecha = "▲" if dif > 0 else "▼" if dif < 0 else "="
                k[2][0].configure(text="VARIACIÓN")
                k[2][1].configure(
                    text=f"{flecha} {'+' if dif > 0 else ''}{fv(dif)}",
                    text_color=color)
                k[2][2].configure(
                    text=(f"{pct:+.1f}% respecto a la comparación"
                          if pct is not None else "Antes no había datos"),
                    text_color=color)
            else:
                for i, t in ((1, "TOTAL DE LA COMPARACIÓN"),
                             (2, "VARIACIÓN")):
                    k[i][0].configure(text=t)
                    k[i][1].configure(text="—", text_color=TEXTO2)
                    k[i][2].configure(text="Elige «Comparar con»",
                                      text_color=TEXTO2)
            k[3][0].configure(text=f"PROMEDIO POR {modo.upper()}")
            k[3][1].configure(text=fv(total / n if n else 0))
            k[3][2].configure(text=f"en {n} tramos")
            mejor = max(range(n), key=lambda i: vals[i]) if n else 0
            k[4][0].configure(text=f"MEJOR {modo.upper()}")
            k[4][1].configure(text=fv(vals[mejor]) if n else "—")
            k[4][2].configure(
                text=etiqueta_tramo(*dt["tramos"][mejor], modo)
                if n and vals[mejor] else "Sin datos")

        def dibujar():
            pendiente["tarea"] = None
            try:
                dt = calcular()
                aviso.configure(text="")
            except ValueError as error:
                aviso.configure(text=str(error))
                return
            resumir(dt)
            ancho, alto = lienzo.winfo_width(), px(410)
            if ancho < 300:
                return
            lienzo.delete("all")

            m, modo = dt["metrica"], dt["modo"]
            vals, valc, tramos = dt["vals"], dt["valc"], dt["tramos"]
            n = len(vals)
            entero = m in ("Cantidad de donaciones", "Artículos recibidos")
            maximo = max(vals + (valc or [0]))
            tope, paso_y = escala_bonita(maximo, entero)
            nt = int(round(tope / paso_y))
            izq, der = px(74), ancho - px(26)
            arriba, abajo = px(62), alto - px(70)
            paso = (der - izq) / n
            barras = v["tipo"].get() == "Barras" or n == 1

            def xc(i):
                return izq + paso * (i + 0.5)

            def yv(valor):
                return abajo - valor / tope * (abajo - arriba)

            fv = lambda x: formato_valor(x, m)
            puntos = [(xc(i), yv(x)) for i, x in enumerate(vals)]
            puntos_c = ([(xc(i), yv(x)) for i, x in enumerate(valc)]
                        if valc else None)

            # Relleno suave bajo la línea principal
            if not barras:
                lienzo.create_polygon(
                    [(xc(0), abajo)] + puntos + [(xc(n - 1), abajo)],
                    fill="#E3F4FB", outline="")

            for i in range(nt + 1):
                y = yv(i * paso_y)
                lienzo.create_line(izq, y, der, y,
                                   fill="#E5EDF2" if i else TEXTO2)
                lienzo.create_text(izq - px(8), y,
                                   text=formato_corto(i * paso_y),
                                   anchor="e", fill=TEXTO2, font=letra(12))
            lienzo.create_line(izq, abajo, der, abajo, fill=TEXTO2,
                               arrow="last")
            lienzo.create_line(izq, abajo, izq, arriba - px(16), fill=TEXTO2,
                               arrow="last")
            lienzo.create_text(px(14), (arriba + abajo) / 2,
                               text=UNIDAD_METRICA[m], angle=90,
                               fill=TEXTO2, font=letra(12, "bold"))
            lienzo.create_text((izq + der) / 2, alto - px(10),
                               text=f"Periodo (agrupado por {modo.lower()})",
                               fill=TEXTO2, font=letra(12, "bold"))

            # Eje X: etiquetas de fecha (y día de la semana si es por día)
            salto = max(1, math.ceil(px(64) / paso))
            for i, (ini, _) in enumerate(tramos):
                lienzo.create_line(xc(i), abajo, xc(i), abajo + px(4),
                                   fill=TEXTO2)
                if (n - 1 - i) % salto:
                    continue
                lienzo.create_text(xc(i), abajo + px(17),
                                   text=etiqueta_eje(ini, modo),
                                   fill=TEXTO2, font=letra(11))
                if modo == "Día" and paso >= px(30):
                    lienzo.create_text(xc(i), abajo + px(31),
                                       text=DIAS_CORTOS[ini.weekday()],
                                       fill=PLOMO, font=letra(10))

            # Leyenda
            x = izq
            leyendas = [(CELESTE, "Actual: " + etiqueta_rango(dt["a"],
                                                              dt["b"]))]
            if valc:
                leyendas.append((AMARILLO, "Comparación: " + etiqueta_rango(
                    dt["tramos_c"][0][0], dt["tramos_c"][-1][1])))
            for color, texto in leyendas:
                lienzo.create_rectangle(x, px(8), x + px(12), px(20),
                                        fill=color, outline=color)
                t = lienzo.create_text(x + px(18), px(14), text=texto,
                                       anchor="w", fill=TEXTO,
                                       font=letra(12))
                x = lienzo.bbox(t)[2] + px(24)

            hay = maximo > 0
            if not hay:
                lienzo.create_text((izq + der) / 2, (arriba + abajo) / 2,
                                   text="No hay donaciones en este rango "
                                        "de fechas.", fill=PLOMO,
                                   font=letra(14, "bold"))

            # Promedio
            prom = sum(vals) / n
            if hay and n >= 3 and prom > 0:
                lienzo.create_line(izq, yv(prom), der, yv(prom), fill=VERDE,
                                   dash=(5, 4), width=px(1))
                lienzo.create_text(der - px(2), yv(prom) - px(9), anchor="e",
                                   text=f"Promedio: {formato_corto(prom)}",
                                   fill=VERDE, font=letra(11, "bold"))

            # Series
            if barras:
                ancho_g = paso * 0.72
                ancho_b = ancho_g / (2 if valc else 1)
                for i in range(n):
                    x0 = xc(i) - ancho_g / 2
                    for j, (serie, color) in enumerate(
                            ((vals, CELESTE), (valc, AMARILLO))):
                        if serie is None or serie[i] <= 0:
                            continue
                        lienzo.create_rectangle(
                            x0 + j * ancho_b, yv(serie[i]),
                            x0 + (j + 1) * ancho_b - px(1), abajo,
                            fill=color, outline=color)
            else:
                if puntos_c:
                    lienzo.create_line(*[c for xy in puntos_c for c in xy],
                                       fill=AMARILLO, width=px(2),
                                       dash=(7, 4))
                    for (x, y) in puntos_c:
                        lienzo.create_oval(x - px(4), y - px(4), x + px(4),
                                           y + px(4), fill=BLANCO,
                                           outline=AMARILLO, width=px(2))
                lienzo.create_line(*[c for xy in puntos for c in xy],
                                   fill=CELESTE, width=px(3),
                                   capstyle="round", joinstyle="round")
                for (x, y) in puntos:
                    lienzo.create_oval(x - px(5), y - px(5), x + px(5),
                                       y + px(5), fill=CELESTE,
                                       outline=BLANCO, width=px(2))

            # Etiquetas de valor
            mejor = max(range(n), key=lambda i: vals[i])
            if hay and n <= (14 if barras else 16):
                for i, x in enumerate(vals):
                    if x > 0 and i != mejor:
                        dx = (-ancho_b / 2 if barras and valc else 0) \
                            if barras else 0
                        lienzo.create_text(
                            xc(i) + dx, yv(x) - px(11),
                            text=formato_corto(x), fill=AZUL_OSCURO,
                            font=letra(11, "bold"))
                if valc and barras and n <= 10:
                    for i, x in enumerate(valc):
                        if x > 0:
                            lienzo.create_text(
                                xc(i) + ancho_b / 2, yv(x) - px(11),
                                text=formato_corto(x), fill=AMARILLO,
                                font=letra(11, "bold"))
            if hay and vals[mejor] > 0:
                x, y = xc(mejor), yv(vals[mejor])
                if not barras:
                    lienzo.create_oval(x - px(10), y - px(10), x + px(10),
                                       y + px(10), outline=AZUL_OSCURO,
                                       width=px(2))
                t = lienzo.create_text(x, y - px(24),
                                       text=f"Máx. {formato_corto(vals[mejor])}",
                                       fill=BLANCO, font=letra(11, "bold"))
                bb = lienzo.bbox(t)
                caja = lienzo.create_rectangle(
                    bb[0] - px(6), bb[1] - px(3), bb[2] + px(6),
                    bb[3] + px(3), fill=AZUL_OSCURO, outline=AZUL_OSCURO)
                lienzo.tag_lower(caja, t)

            est.clear()
            est.update(dt=dt, izq=izq, der=der, arriba=arriba, abajo=abajo,
                       paso=paso, n=n, xc=xc, yv=yv, ancho=ancho,
                       barras=barras)

        def mover(e):
            lienzo.delete("hover")
            if not est or not (est["izq"] <= e.x <= est["der"]):
                return
            dt, n = est["dt"], est["n"]
            i = min(n - 1, max(0, int((e.x - est["izq"]) / est["paso"])))
            m, modo = dt["metrica"], dt["modo"]
            fv = lambda x: formato_valor(x, m)
            xi = est["xc"](i)
            lienzo.create_line(xi, est["arriba"], xi, est["abajo"],
                               fill=PLOMO, dash=(3, 3), tags="hover")
            lineas = [etiqueta_tramo(*dt["tramos"][i], modo)]
            lineas.append(f"Actual: {fv(dt['vals'][i])}   "
                          f"({dt['ns'][i]} donaciones)")
            if not est["barras"]:
                y = est["yv"](dt["vals"][i])
                lienzo.create_oval(xi - px(8), y - px(8), xi + px(8),
                                   y + px(8), outline=CELESTE,
                                   width=px(2), tags="hover")
            if dt["valc"] is not None:
                vc = dt["valc"][i]
                lineas.append("Comparación ("
                              + etiqueta_tramo(*dt["tramos_c"][i], modo)
                              + f"): {fv(vc)}")
                dif, pct = variacion(dt["vals"][i], vc)
                lineas.append(
                    f"Diferencia: {'+' if dif > 0 else ''}{fv(dif)}"
                    + (f"  ({pct:+.1f}%)" if pct is not None else ""))
            t = lienzo.create_text(xi + px(14), est["arriba"] + px(6),
                                   text="\n".join(lineas), anchor="nw",
                                   justify="left", fill=TEXTO,
                                   font=letra(12), tags="hover")
            bb = lienzo.bbox(t)
            if bb[2] > est["ancho"] - px(6):
                lienzo.move(t, -(bb[2] - bb[0]) - px(28), 0)
                bb = lienzo.bbox(t)
            caja = lienzo.create_rectangle(
                bb[0] - px(8), bb[1] - px(6), bb[2] + px(8), bb[3] + px(6),
                fill=BLANCO, outline=CELESTE, width=px(2), tags="hover")
            lienzo.tag_lower(caja, t)

        def cancelar(_evento=None):
            if pendiente["tarea"] is not None:
                lienzo.after_cancel(pendiente["tarea"])
                pendiente["tarea"] = None

        def programar(_evento=None):
            cancelar()
            pendiente["tarea"] = lienzo.after(80, dibujar)

        lienzo.bind("<Configure>", programar)
        lienzo.bind("<Motion>", mover)
        lienzo.bind("<Leave>", lambda e: lienzo.delete("hover"))
        lienzo.bind("<Destroy>", cancelar)
        for g in (g_desde, g_hasta, g_comp):
            g.pack_forget()
        # Muestra los campos de fecha que correspondan a lo guardado
        if v["rango"].get() == "Personalizado":
            g_desde.pack(side="left", padx=(0, 12), before=g_aplicar)
            g_hasta.pack(side="left", padx=(0, 12), before=g_aplicar)
        if v["comparar"].get() == "Fechas personalizadas":
            g_comp.pack(side="left", padx=(0, 12), before=g_aplicar)
        try:
            resumir(calcular())
        except ValueError as error:
            aviso.configure(text=str(error))

    def nuevo_donador(self):
        self.formulario()

    def formulario(self):
        self.limpiar_contenido()

        zona = ctk.CTkScrollableFrame(self.contenido, fg_color=GRIS,
                                      corner_radius=0)
        zona.pack(fill="both", expand=True)

        self.encabezado(zona, "Nueva donación",
                        "Registra los datos del donador y su aporte. "
                        "Si el correo ya existe, se agrega la donación "
                        "a ese donador.")
        self.leyenda(zona)

        f = ctk.CTkFrame(zona, fg_color=BLANCO, border_width=1,
                         border_color=BORDE, corner_radius=14)
        f.pack(fill="x", padx=25, pady=5)

        reg = {}  # campo -> (variable, widget), para validar al guardar

        def campo(padre, texto, var, fila, col, valores=None, comando=None,
                  requerido=True, nota="", filtro=None, maximo=None):
            self.etiqueta(padre, texto, 10, TEXTO2, True).grid(
                row=fila, column=col * 3, sticky="w", padx=(14, 6), pady=6)
            if valores is None:
                w = self.entrada(padre, var, 260)
                if filtro:
                    self.restringir(w, filtro, maximo)
            else:
                w = self.lista(padre, var, valores, 260, comando)
            w.grid(row=fila, column=col * 3 + 1, sticky="w",
                   padx=(0, 4), pady=6)
            self.marca(padre, nota, requerido, var, w).grid(
                row=fila, column=col * 3 + 2, sticky="w",
                padx=(0, 14), pady=6)
            reg[texto] = (var, w)
            return w

        def seccion(texto, fila):
            self.etiqueta(f, texto, 11, TURQUESA, True).grid(
                row=fila, column=0, columnspan=6, sticky="w",
                padx=14, pady=(14, 0))

        v = {}
        for nombre in ["nombre", "paterno", "materno", "telefono",
                       "correo", "direccion", "descripcion", "monto",
                       "producto", "cantidad", "observacion"]:
            v[nombre] = tk.StringVar()

        tipo_donante = tk.StringVar(value=TIPOS_DONANTE[0])
        tipo = tk.StringVar(value="Dinero")
        categoria = tk.StringVar(value=METODOS_PAGO[0])
        moneda = tk.StringVar(value="Bolivianos")
        moneda_otro = tk.StringVar()
        unidad = tk.StringVar(value=UNIDADES[0])
        sede = tk.StringVar(value="Sede La Paz")
        texto_ods = tk.StringVar()

        fila = 0

        seccion("Datos del donante", fila)
        campo(f, "Nombre", v["nombre"], fila + 1, 0, filtro="nombre")
        campo(f, "Teléfono", v["telefono"], fila + 1, 1,
              nota="(mín. 7 dígitos)", filtro="telefono")
        campo(f, "Apellido paterno", v["paterno"], fila + 2, 0,
              requerido=False, filtro="nombre")
        campo(f, "Correo", v["correo"], fila + 2, 1, filtro="correo")
        campo(f, "Apellido materno", v["materno"], fila + 3, 0,
              filtro="nombre")
        campo(f, "Dirección", v["direccion"], fila + 3, 1,
              filtro="direccion")
        campo(f, "Tipo de donante", tipo_donante, fila + 4, 0,
              TIPOS_DONANTE)
        fila += 5

        seccion("Datos de la donación", fila)
        fila += 1

        campo(f, "Tipo de donación", tipo, fila, 0, TIPOS_DONACION,
              lambda valor: actualizar_tipo())
        combo_categoria = campo(f, "Método / categoría", categoria, fila, 1,
                                METODOS_PAGO,
                                lambda valor: cambio_categoria())
        fila += 1

        marco_dinero = ctk.CTkFrame(f, fg_color=BLANCO)
        marco_dinero.grid(row=fila, column=0, columnspan=6, sticky="w")
        campo(marco_dinero, "Monto", v["monto"], 0, 0, nota="(mín. 0.01)",
              filtro="monto")
        combo_moneda = campo(marco_dinero, "Moneda", moneda, 0, 1,
                             ["Bolivianos"])
        etiqueta_otra_moneda = self.etiqueta(
            marco_dinero, "Especifica la moneda", 10, TEXTO2, True)
        etiqueta_otra_moneda.grid(row=1, column=0, sticky="w",
                                  padx=(14, 6), pady=6)
        entrada_otra_moneda = self.entrada(
            marco_dinero, moneda_otro, 260,
            placeholder_text="Ej.: Euros, pesos, etc.")
        entrada_otra_moneda.grid(row=1, column=1, sticky="w",
                                 padx=(0, 4), pady=6)
        self.restringir(entrada_otra_moneda, "nombre", 40)
        marca_otra = self.marca(marco_dinero, "(obligatoria)", True,
                                moneda_otro, entrada_otra_moneda)
        marca_otra.grid(row=1, column=2, sticky="w", padx=(0, 14), pady=6)
        etiqueta_otra_moneda.grid_remove()
        entrada_otra_moneda.grid_remove()
        marca_otra.grid_remove()
        marca_otra.grid_remove()
        moneda_otro.trace_add(
            "write",
            lambda *a: entrada_otra_moneda.configure(border_color=BORDE))

        marco_art = ctk.CTkFrame(f, fg_color=BLANCO)
        marco_art.grid(row=fila, column=0, columnspan=6, sticky="w")

        self.etiqueta(marco_art, "Producto", 10, TEXTO2, True).grid(
            row=0, column=0, sticky="w", padx=(14, 6), pady=6)
        celda_producto = ctk.CTkFrame(marco_art, fg_color=BLANCO)
        celda_producto.grid(row=0, column=1, sticky="w", padx=(0, 4),
                            pady=6)
        entrada_producto = self.entrada(celda_producto, v["producto"], 260,
                                         placeholder_text="Especifica el producto")
        self.restringir(entrada_producto, "texto", 120)
        combo_producto = self.lista(celda_producto, v["producto"], [], 260)
        self.marca(marco_art, "", True, v["producto"],
                   [entrada_producto, combo_producto]).grid(
            row=0, column=2, sticky="w", padx=(0, 14), pady=6)
        reg["Producto"] = (v["producto"], [entrada_producto, combo_producto])

        campo(marco_art, "Cantidad", v["cantidad"], 0, 1, nota="(mín. 1)",
              filtro="entero")
        combo_unidad = campo(marco_art, "Unidad", unidad, 1, 0, UNIDADES)
        campo(marco_art, "Observación", v["observacion"], 1, 1,
              requerido=False, filtro="texto")
        fila += 1

        aplicar_catalogo = self.enlazar_catalogo(
            categoria, v["producto"], unidad, entrada_producto,
            combo_producto, combo_unidad)

        sedes_activas = [texto_sede(s) for s in sedes if s["habilitada"]]

        campo(f, "Detalles de donación", v["descripcion"], fila, 0,
              requerido=False, filtro="texto")
        campo(f, "Sede de entrega", sede, fila, 1,
              sedes_activas, requerido=True)
        fila += 1

        self.etiqueta(f, "ODS relacionado", 10, TEXTO2, True).grid(
            row=fila, column=0, sticky="w", padx=14, pady=6)
        self.etiqueta(f, "", 10, VERDE, True,
                      textvariable=texto_ods).grid(
            row=fila, column=1, columnspan=5, sticky="w", padx=14, pady=6)
        fila += 1

        # Resumen estimado del alcance de la donación (referencial).
        marco_alcance = ctk.CTkFrame(f, fg_color=CELESTE_CLARO,
                                     border_width=1, border_color=BORDE,
                                     corner_radius=10)
        marco_alcance.grid(row=fila, column=0, columnspan=6, sticky="ew",
                           padx=14, pady=(6, 10))
        self.etiqueta(marco_alcance, "Impacto estimado de la donación",
                      11, AZUL_OSCURO, True).pack(anchor="w", padx=12,
                                                    pady=(8, 2))
        texto_alcance = tk.StringVar(
            value="Completa los datos de los artículos para estimar su alcance.")
        self.etiqueta(marco_alcance, "", 10, TEXTO,
                      textvariable=texto_alcance, wraplength=900,
                      justify="left").pack(anchor="w", padx=12, pady=(0, 8))
        fila += 1

        def actualizar_alcance(*args):
            if tipo.get() != "Artículos":
                texto_alcance.set(
                    "La donación monetaria se registrará; su alcance depende "
                    "del uso que se dé a los fondos.")
                return
            cat = categoria.get()
            prod = v["producto"].get().strip()
            try:
                cantidad = float(v["cantidad"].get().replace(",", "."))
            except (ValueError, AttributeError):
                texto_alcance.set(
                    "Ingresa una cantidad válida para calcular el alcance.")
                return
            if cantidad <= 0 or not prod or prod.upper() == "OTROS":
                texto_alcance.set(
                    "Para productos OTROS no existe una ración de referencia. "
                    "Completa un producto del catálogo y su cantidad.")
                return
            if cat == "Víveres" and prod in VIVERES:
                tipo_med = tipo_medida(cat, prod)
                factor = MEDIDAS.get(tipo_med, {}).get(unidad.get())
                if factor is None:
                    texto_alcance.set(
                        "La unidad seleccionada no tiene equivalencia de ración "
                        "configurada; no es posible estimar el alcance.")
                    return
                racion = VIVERES[prod][1]
                if not racion:
                    texto_alcance.set(
                        "No existe una ración diaria configurada para este producto.")
                    return
                total_persona_dias = (cantidad * factor) / racion
                periodos = [("Día", 1), ("Semana", 7),
                            ("Mes", 30), ("Año", 365)]
                partes = []
                for nombre_periodo, dias_periodo in periodos:
                    personas = int(total_persona_dias // dias_periodo)
                    partes.append(f"{nombre_periodo}: {personas} persona(s)")
                texto_alcance.set(
                    f"Alcance estimado: {total_persona_dias:.1f} persona-día(s).\n"
                    "Personas que pueden recibir una ración diaria durante: "
                    + " | ".join(partes)
                    + "\nEstimación referencial basada en la ración diaria "
                    "configurada para el producto.")
                return
            if cat == "Ropa" and prod in ROPA:
                personas = int(cantidad // ROPA[prod])
                texto_alcance.set(
                    f"Personas beneficiadas: aproximadamente {personas}.\n"
                    "Duración estimada: Día: no calculable | Semana: no "
                    "calculable | Mes: no calculable | Año: no calculable.\n"
                    "Depende del uso, estado y frecuencia de entrega de cada prenda.")
                return
            if cat == "Medicamentos" and prod in MEDICAMENTOS:
                personas = int(cantidad // MEDICAMENTOS[prod])
                texto_alcance.set(
                    f"Personas beneficiadas: aproximadamente {personas}.\n"
                    "Duración estimada: Día: no calculable | Semana: no "
                    "calculable | Mes: no calculable | Año: no calculable.\n"
                    "La cantidad y duración de un tratamiento deben ser "
                    "definidas por personal de salud.")
                return
            texto_alcance.set(
                "No existe una ración de referencia para esta categoría o producto.")

        def actualizar_ods():
            if tipo.get() == "Dinero":
                numero = ODS_DINERO
            else:
                numero = CATEGORIA_ODS.get(categoria.get(), 1)
            texto_ods.set(f"ODS {numero} - {ODS[numero][0]}")

        def actualizar_moneda(*args):
            if categoria.get() == "QR":
                moneda.set("Bolivianos")
                combo_moneda.configure(values=["Bolivianos"], state="disabled")
                etiqueta_otra_moneda.grid_remove()
                entrada_otra_moneda.grid_remove()
                marca_otra.grid_remove()
            else:
                combo_moneda.configure(values=MONEDAS, state="readonly")
                if moneda.get() == "Otros":
                    etiqueta_otra_moneda.grid()
                    entrada_otra_moneda.grid()
                    marca_otra.grid()
                else:
                    etiqueta_otra_moneda.grid_remove()
                    entrada_otra_moneda.grid_remove()
                    marca_otra.grid_remove()

        def cambio_moneda(valor=None):
            if moneda.get() == "Otros":
                etiqueta_otra_moneda.grid()
                entrada_otra_moneda.grid()
                marca_otra.grid()
            else:
                etiqueta_otra_moneda.grid_remove()
                entrada_otra_moneda.grid_remove()
                marca_otra.grid_remove()

        combo_moneda.configure(command=cambio_moneda)

        def cambio_categoria():
            if tipo.get() == "Artículos":
                aplicar_catalogo(True)
            else:
                actualizar_moneda()
            actualizar_ods()

        def actualizar_tipo():
            if tipo.get() == "Dinero":
                combo_categoria.configure(values=METODOS_PAGO)
                categoria.set(METODOS_PAGO[0])
                marco_art.grid_remove()
                marco_dinero.grid()
                actualizar_moneda()
            else:
                combo_categoria.configure(values=CATEGORIAS)
                categoria.set(CATEGORIAS[0])
                marco_dinero.grid_remove()
                marco_art.grid()
                aplicar_catalogo(True)
            actualizar_ods()

        actualizar_tipo()
        for variable in (v["cantidad"], v["producto"]):
            variable.trace_add("write", actualizar_alcance)
        categoria.trace_add("write", actualizar_alcance)
        categoria.trace_add("write", actualizar_moneda)
        moneda.trace_add("write", cambio_moneda)
        unidad.trace_add("write", actualizar_alcance)
        tipo.trace_add("write", actualizar_alcance)
        actualizar_alcance()

        def guardar():
            nombre = v["nombre"].get().strip()
            paterno = v["paterno"].get().strip()
            materno = v["materno"].get().strip()
            telefono = v["telefono"].get().strip()
            correo = v["correo"].get().strip()
            direccion = v["direccion"].get().strip()

            if self.faltantes([reg[k] for k in (
                    "Nombre", "Apellido materno", "Teléfono", "Correo",
                    "Dirección")]):
                return

            if not correo_valido(correo):
                self.resaltar_falta(reg["Correo"][1])
                messagebox.showwarning(
                    "Correo inválido",
                    "Escribe un correo electrónico válido.")
                return

            if not telefono_valido(telefono):
                self.resaltar_falta(reg["Teléfono"][1])
                messagebox.showwarning(
                    "Teléfono inválido",
                    "Usa solo números (mínimo 7 dígitos, máximo 12).")
                return

            if tipo.get() == "Dinero":
                if self.faltantes([reg["Monto"]]):
                    return
                try:
                    valor_monto = float(v["monto"].get().replace(",", "."))
                    if valor_monto < 0.01:
                        raise ValueError
                except ValueError:
                    self.resaltar_falta(reg["Monto"][1])
                    messagebox.showwarning(
                        "Monto inválido",
                        "Ingresa un monto válido (mínimo 0.01).")
                    return

                metodo_pago = categoria.get()
                moneda_final = moneda.get()
                if metodo_pago == "QR":
                    moneda_final = "Bolivianos"
                elif moneda_final == "Otros":
                    moneda_final = moneda_otro.get().strip()
                    if len(moneda_final) < 2:
                        self.resaltar_falta(entrada_otra_moneda)
                        entrada_otra_moneda.focus()
                        messagebox.showwarning(
                            "Moneda obligatoria",
                            "Escribiste «Otros» como moneda: debes "
                            "especificar cuál es (por ejemplo, Euros).")
                        return
                detalle = {
                    "nombre": v["descripcion"].get().strip()
                    or "Donación monetaria",
                    "monto": valor_monto,
                    "moneda": moneda_final,
                    "metodo_pago": metodo_pago
                }
            else:
                if self.faltantes([reg["Producto"], reg["Cantidad"]]):
                    return

                try:
                    valor_cantidad = int(v["cantidad"].get())
                    if valor_cantidad < 1:
                        raise ValueError
                except ValueError:
                    self.resaltar_falta(reg["Cantidad"][1])
                    messagebox.showwarning(
                        "Cantidad inválida",
                        "Ingresa una cantidad entera (mínimo 1).")
                    return

                detalle = {
                    "producto": v["producto"].get().strip(),
                    "categoria": categoria.get(),
                    "cantidad": valor_cantidad,
                    "unidad": unidad.get(),
                    "observacion": v["observacion"].get().strip()
                }

            try:
                # Se valida todo antes de guardar, para no dejar un
                # donante registrado sin su donación.
                validar_largos({
                    "Nombre": nombre, "Apellido paterno": paterno,
                    "Apellido materno": materno, "Teléfono": telefono,
                    "Correo": correo, "Dirección": direccion,
                    "Detalles de donación": v["descripcion"].get().strip()})
                validar_detalle(detalle)

                donante = registrar_donante(nombre, paterno, materno,
                                            tipo_donante.get(), telefono,
                                            correo, direccion,
                                            self.nombre_admin)

                sede_encontrada = buscar_sede_por_texto(sede.get())
                sede_id = (sede_encontrada["idsedes"]
                           if sede_encontrada else None)

                nueva = registrar_donacion(donante, tipo.get(),
                                           v["descripcion"].get().strip(),
                                           detalle, sede_id,
                                           self.nombre_admin)
            except (ValueError, db.ErrorConexion) as error:
                messagebox.showerror("No se pudo guardar", str(error))
                return

            self.mostrar(lambda: self.mostrar_comprobante(nueva))

        self.boton(f, "CONFIRMAR DONACIÓN", guardar, VERDE).grid(
            row=fila, column=0, columnspan=6, pady=20)

    def mostrar_comprobante(self, donacion):
        self.limpiar_contenido()

        self.encabezado(self.contenido, "Donación registrada",
                        "La donación se guardó correctamente.")

        caja = ctk.CTkFrame(self.contenido, fg_color=BLANCO, border_width=1,
                            border_color=BORDE, corner_radius=14)
        caja.pack(fill="x", padx=30, pady=15)

        donante = obtener_donante(donacion)
        sede = obtener_sede_de_donacion(donacion["iddonacion"])

        datos = [
            ("Comprobante", obtener_comprobante(donacion["iddonacion"])),
            ("Donante", nombre_completo(donante)),
            ("Correo", donante["correo"] if donante else "-"),
            ("Tipo", donacion["tipo_donacion"]),
            ("Detalle", obtener_detalle(donacion)),
            ("Sede", texto_sede(sede) if sede else "Sin sede"),
            ("Fecha", str(donacion["fecha"])),
            ("Hora", donacion["hora"]),
            ("Estado", donacion["estado"]),
            ("ODS", texto_ods_donacion(donacion)),
            ("Registrado por", donacion["registrado_por"])
        ]

        for i, (titulo, valor) in enumerate(datos):
            self.etiqueta(caja, titulo, 10, TEXTO2, True).grid(
                row=i, column=0, padx=20, pady=6, sticky="w")
            self.etiqueta(caja, valor, 10, TEXTO).grid(
                row=i, column=1, padx=20, pady=6, sticky="w")

        botones = ctk.CTkFrame(self.contenido, fg_color="transparent")
        botones.pack(pady=12)

        self.boton(botones, "←  Registrar otra", self.atras,
                   CELESTE_CLARO, AZUL_OSCURO).pack(side="left", padx=6)
        self.boton(botones, "Guardar comprobante (.txt)",
                   lambda: self.guardar_texto(
                       obtener_comprobante(donacion["iddonacion"]) + ".txt",
                       texto_comprobante(donacion)),
                   CELESTE).pack(side="left", padx=6)
        if self.puede("ver_reportes"):
            self.boton(botones, "Ir a Reportes",
                       lambda: self.mostrar(self.reportes),
                       AZUL_OSCURO).pack(side="left", padx=6)

    def _vista_donaciones(self):
        self.etiqueta(self.contenido, "Doble clic en una fila para ver el "
                      "comprobante.", 10, TEXTO2).pack(
            anchor="w", padx=22, pady=(0, 6))

        barra, filtro_var = self.barra_busqueda(self.contenido,
                                                lambda: cargar())

        estado_var = tk.StringVar(value="Todos")
        self.lista(barra, estado_var, ["Todos"] + ESTADOS, 150,
                   lambda valor: cargar()).pack(side="left", padx=8)

        tabla = self.crear_tabla(
            self.contenido, COLUMNAS_DONACIONES,
            [1, 2, 3, 2, 2, 2, 4, 2, 2, 2])

        def cargar():
            tabla.limpiar()
            texto = filtro_var.get().strip().lower()

            if self._chips_fn:
                self._chips_fn()

            for d in reversed(donaciones):
                if estado_var.get() != "Todos" and \
                        d["estado"] != estado_var.get():
                    continue

                fila = fila_donacion(d)

                if texto and texto not in " ".join(
                        str(x) for x in fila).lower():
                    continue

                tabla.agregar(fila, d["iddonacion"])

            tabla.terminar()

        def seleccionada():
            seleccion = tabla.seleccion()
            if seleccion is None:
                messagebox.showwarning("Selecciona",
                                       "Selecciona una donación de la tabla.")
                return None
            return int(seleccion)

        def ver_detalle():
            codigo = seleccionada()
            if codigo is None:
                return
            d = buscar_donacion(codigo)
            if d:
                messagebox.showinfo("Detalle de la donación",
                                    texto_comprobante(d))

        def ver_ediciones():
            codigo = seleccionada()
            if codigo is None:
                return
            self.ventana_ediciones(
                "Donación", codigo,
                "Ediciones de " + obtener_comprobante(codigo))

        def cambiar():
            codigo = seleccionada()
            if codigo is None:
                return

            d = buscar_donacion(codigo)

            ventana, zona = self.ventana_scroll("Cambiar estado", 440, 520)

            estado = tk.StringVar(value=d["estado"])
            destino = tk.StringVar()
            motivo = tk.StringVar()

            self.etiqueta(zona, "Cambiar estado de la donación", 13,
                          AZUL_OSCURO, True).pack(anchor="w", padx=30,
                                                  pady=(20, 0))
            self.etiqueta(zona, "* Campo obligatorio", 9, ROJO, True).pack(
                anchor="w", padx=30, pady=(4, 0))

            def actualizar(valor=None):
                if estado.get() == "Despachada":
                    entrada_destino.configure(state="normal")
                else:
                    entrada_destino.configure(state="disabled")

            self.campo_vertical(zona, "Nuevo estado", estado, 280,
                                valores=ESTADOS, margen=30,
                                comando=actualizar)

            entrada_destino = self.campo_vertical(
                zona, "Destino", destino, 280, "(solo si se despacha)",
                margen=30)

            entrada_motivo = self.campo_vertical(
                zona, "Motivo del cambio", motivo, 280,
                f"(mín. {MOTIVO_MIN} caracteres)", margen=30)
            actualizar()

            def guardar():
                pares = [(motivo, entrada_motivo)]
                if estado.get() == "Despachada":
                    pares.insert(0, (destino, entrada_destino))
                if self.faltantes(pares):
                    return
                try:
                    cambiar_estado(codigo, estado.get(), destino.get(),
                                   self.nombre_admin, motivo.get())
                except ValueError as error:
                    messagebox.showwarning("Atención", str(error),
                                           parent=ventana)
                    return
                ventana.destroy()
                cargar()

            botones = ctk.CTkFrame(zona, fg_color=BLANCO)
            botones.pack(pady=20)
            self.boton(botones, "Cancelar", ventana.destroy,
                       CELESTE_CLARO, AZUL_OSCURO).pack(side="left", padx=5)
            self.boton(botones, "Guardar", guardar, VERDE).pack(
                side="left", padx=5)

        def editar():
            codigo = seleccionada()
            if codigo is None:
                return

            d = buscar_donacion(codigo)
            registro = obtener_registro_detalle(codigo)
            actual = obtener_sede_de_donacion(codigo)

            ventana, zona = self.ventana_scroll("Editar donación", 520, 740)

            self.etiqueta(zona, "Editar donación " +
                          obtener_comprobante(codigo), 14, AZUL_OSCURO,
                          True).pack(anchor="w", padx=30, pady=(20, 0))
            self.etiqueta(zona, f"Tipo: {d['tipo_donacion']} (no se puede "
                                f"cambiar)", 10, TEXTO2).pack(
                anchor="w", padx=30, pady=(2, 0))
            self.etiqueta(zona, "* Campo obligatorio", 9, ROJO, True).pack(
                anchor="w", padx=30, pady=(4, 0))

            vars_ed = {}
            if d["tipo_donacion"] == "Dinero":
                vars_ed["monto"] = tk.StringVar(
                    value=str(registro["monto"]))
                moneda_guardada = registro["moneda"]
                moneda_edicion = (moneda_guardada if moneda_guardada in MONEDAS
                                  else "Otros")
                vars_ed["moneda"] = tk.StringVar(value=moneda_edicion)
                vars_ed["moneda_otro"] = tk.StringVar(
                    value="" if moneda_guardada in MONEDAS else moneda_guardada)
                vars_ed["metodo_pago"] = tk.StringVar(
                    value=registro["metodo_pago"] if registro["metodo_pago"]
                    in METODOS_PAGO else "Efectivo")

                entrada_monto_ed = self.campo_vertical(
                    zona, "Monto", vars_ed["monto"], 300,
                    "(mín. 0.01)", margen=30, filtro="monto")
                combo_moneda_ed = self.campo_vertical(
                    zona, "Moneda", vars_ed["moneda"], 300,
                    valores=MONEDAS, margen=30)
                fila_otro = ctk.CTkFrame(zona, fg_color="transparent")
                fila_otro.pack(anchor="w", padx=30, pady=(0, 4))
                self.etiqueta(fila_otro, "Especifica la moneda", 10,
                              TEXTO2, True).pack(side="left", padx=(0, 8))
                entrada_moneda_ed = self.entrada(
                    fila_otro, vars_ed["moneda_otro"], 300,
                    placeholder_text="Ej.: Euros, pesos, etc.")
                entrada_moneda_ed.pack(side="left")
                self.restringir(entrada_moneda_ed, "nombre", 40)
                self.marca(fila_otro, "(obligatoria)", True,
                           vars_ed["moneda_otro"], entrada_moneda_ed).pack(
                    side="left", padx=(6, 0))
                combo_metodo_ed = self.campo_vertical(
                    zona, "Método de pago", vars_ed["metodo_pago"], 300,
                    valores=METODOS_PAGO, margen=30)

                def actualizar_moneda_ed(*args):
                    if vars_ed["metodo_pago"].get() == "QR":
                        vars_ed["moneda"].set("Bolivianos")
                        combo_moneda_ed.configure(
                            values=["Bolivianos"], state="disabled")
                        fila_otro.pack_forget()
                    else:
                        combo_moneda_ed.configure(values=MONEDAS,
                                                  state="readonly")
                        if vars_ed["moneda"].get() == "Otros":
                            fila_otro.pack(anchor="w", padx=30, pady=(0, 4))
                        else:
                            fila_otro.pack_forget()

                def cambio_moneda_ed(valor=None):
                    if (vars_ed["moneda"].get() == "Otros" and
                            vars_ed["metodo_pago"].get() == "Efectivo"):
                        fila_otro.pack(anchor="w", padx=30, pady=(0, 4))
                    else:
                        fila_otro.pack_forget()

                combo_moneda_ed.configure(command=cambio_moneda_ed)
                combo_metodo_ed.configure(command=actualizar_moneda_ed)
                vars_ed["metodo_pago"].trace_add(
                    "write", actualizar_moneda_ed)
                vars_ed["moneda"].trace_add("write", cambio_moneda_ed)
                actualizar_moneda_ed()
            else:
                vars_ed["categoria"] = tk.StringVar(
                    value=registro["categoria"])
                vars_ed["producto"] = tk.StringVar(
                    value=registro["producto"])
                vars_ed["cantidad"] = tk.StringVar(
                    value=str(registro["cantidad"]))
                vars_ed["unidad"] = tk.StringVar(value=registro["unidad"])
                vars_ed["observacion"] = tk.StringVar(
                    value=registro["observacion"])

                def cambio_categoria(valor=None):
                    aplicar_catalogo(True)

                self.campo_vertical(zona, "Categoría",
                                    vars_ed["categoria"], 300,
                                    valores=CATEGORIAS, margen=30,
                                    comando=cambio_categoria)

                self.etiqueta(zona, "Producto", 10, TEXTO2, True).pack(
                    anchor="w", padx=30, pady=(8, 0))
                fila_producto = ctk.CTkFrame(zona, fg_color="transparent")
                fila_producto.pack(anchor="w", padx=30, pady=(2, 4))
                celda_producto = ctk.CTkFrame(fila_producto,
                                              fg_color="transparent")
                celda_producto.pack(side="left")
                entrada_producto = self.entrada(
                    celda_producto, vars_ed["producto"], 300)
                self.restringir(entrada_producto, "texto", 120)
                combo_producto = self.lista(
                    celda_producto, vars_ed["producto"], [], 300)
                self.marca(fila_producto, "", True, vars_ed["producto"],
                           [entrada_producto, combo_producto]).pack(
                    side="left", padx=(6, 0))

                entrada_cantidad_ed = self.campo_vertical(
                    zona, "Cantidad", vars_ed["cantidad"],
                    300, "(mín. 1)", margen=30, filtro="entero")
                combo_unidad = self.campo_vertical(
                    zona, "Unidad", vars_ed["unidad"], 300,
                    valores=UNIDADES, margen=30)
                self.campo_vertical(zona, "Observación",
                                    vars_ed["observacion"], 300,
                                    requerido=False, margen=30,
                                    filtro="texto")

                aplicar_catalogo = self.enlazar_catalogo(
                    vars_ed["categoria"], vars_ed["producto"],
                    vars_ed["unidad"], entrada_producto, combo_producto,
                    combo_unidad)
                aplicar_catalogo(False)

            descripcion = tk.StringVar(value=d["descripcion"])
            self.campo_vertical(zona, "Detalles de donación", descripcion,
                                300, requerido=False, margen=30,
                                filtro="texto")

            valores_sede = [texto_sede(s) for s in sedes]
            sede_var = tk.StringVar(
                value=texto_sede(actual) if actual else "Sede La Paz")
            self.campo_vertical(zona, "Sede de entrega", sede_var, 300,
                                valores=valores_sede, requerido=True,
                                margen=30)

            motivo = tk.StringVar()
            entrada_motivo = self.campo_vertical(
                zona, "Motivo de la edición", motivo, 300,
                f"(mín. {MOTIVO_MIN} caracteres)", margen=30)

            def guardar():
                if d["tipo_donacion"] == "Dinero":
                    pares = [(vars_ed["monto"], entrada_monto_ed),
                             (motivo, entrada_motivo)]
                else:
                    pares = [(vars_ed["producto"],
                              [entrada_producto, combo_producto]),
                             (vars_ed["cantidad"], entrada_cantidad_ed),
                             (motivo, entrada_motivo)]
                if self.faltantes(pares):
                    return

                if d["tipo_donacion"] == "Dinero":
                    try:
                        monto = float(
                            vars_ed["monto"].get().replace(",", "."))
                        if monto < 0.01:
                            raise ValueError
                    except ValueError:
                        messagebox.showwarning(
                            "Monto inválido",
                            "Ingresa un monto válido (mínimo 0.01).",
                            parent=ventana)
                        return
                    metodo_pago = vars_ed["metodo_pago"].get()
                    moneda_final = vars_ed["moneda"].get()
                    if metodo_pago == "QR":
                        moneda_final = "Bolivianos"
                    elif moneda_final == "Otros":
                        moneda_final = vars_ed["moneda_otro"].get().strip()
                        if len(moneda_final) < 2:
                            self.resaltar_falta(entrada_moneda_ed)
                            entrada_moneda_ed.focus()
                            messagebox.showwarning(
                                "Moneda obligatoria",
                                "Debes especificar cuál es la moneda.",
                                parent=ventana)
                            return
                    detalle = {
                        "monto": monto,
                        "moneda": moneda_final,
                        "metodo_pago": metodo_pago
                    }
                else:
                    try:
                        cantidad = int(vars_ed["cantidad"].get())
                        if cantidad < 1:
                            raise ValueError
                    except ValueError:
                        messagebox.showwarning(
                            "Cantidad inválida",
                            "Ingresa una cantidad entera (mínimo 1).",
                            parent=ventana)
                        return
                    detalle = {
                        "producto": vars_ed["producto"].get().strip(),
                        "categoria": vars_ed["categoria"].get(),
                        "cantidad": cantidad,
                        "unidad": vars_ed["unidad"].get(),
                        "observacion": vars_ed["observacion"].get().strip()
                    }

                sede_nueva = buscar_sede_por_texto(sede_var.get())
                sede_id = sede_nueva["idsedes"] if sede_nueva else None

                try:
                    editar_donacion(codigo, descripcion.get().strip(),
                                    sede_id, detalle, self.nombre_admin,
                                    motivo.get())
                except ValueError as error:
                    messagebox.showwarning("Atención", str(error),
                                           parent=ventana)
                    return

                ventana.destroy()
                cargar()

            botones = ctk.CTkFrame(zona, fg_color=BLANCO)
            botones.pack(pady=20)
            self.boton(botones, "Cancelar", ventana.destroy,
                       CELESTE_CLARO, AZUL_OSCURO).pack(side="left", padx=5)
            self.boton(botones, "Guardar cambios", guardar, VERDE).pack(
                side="left", padx=5)

        def eliminar():
            codigo = seleccionada()
            if codigo is None:
                return

            if not messagebox.askyesno("Eliminar",
                                       "¿Deseas eliminar esta donación "
                                       "y sus detalles?"):
                return

            def confirmar(motivo):
                try:
                    eliminar_donacion(codigo, self.nombre_admin, motivo)
                except ValueError as error:
                    messagebox.showwarning("Atención", str(error))
                    return
                cargar()

            self.ventana_motivo(
                "Motivo de la eliminación",
                "Escribe por qué se elimina la donación. Quedará guardado "
                "en el historial de ediciones.",
                confirmar, "Eliminar", ROJO)

        tabla.al_doble_clic(ver_detalle)

        acciones = ctk.CTkFrame(self.contenido, fg_color="transparent")
        acciones.pack(fill="x", padx=20, pady=(2, 0), before=tabla)

        for texto, funcion, color, permiso in (
                ("Cambiar estado", cambiar, VERDE, "cambiar_estado"),
                ("Editar", editar, CELESTE, "editar_donacion"),
                ("Ver ediciones", ver_ediciones, AZUL_OSCURO,
                 "ver_donaciones"),
                ("Eliminar", eliminar, ROJO, "eliminar_donacion")):
            if not self.puede(permiso):
                continue
            self.boton(acciones, texto, funcion, color).pack(
                side="left", padx=(0, 8))

        cargar()

    def es_admin(self):
        datos = USUARIOS.get(self.usuario)
        return bool(datos and datos["activo"] and datos["rol"] == ROL_ADMIN)

    def lista_donaciones(self):
        """Donaciones y movimientos (despachos) en una sola pantalla."""
        self.limpiar_contenido()
        raiz = self.contenido
        self.encabezado(raiz, "Donaciones y movimientos",
                        "Consulta, administra y da seguimiento a las "
                        "donaciones y a sus despachos en un solo lugar.")

        chips = ctk.CTkFrame(raiz, fg_color="transparent")
        chips.pack(fill="x", padx=20, pady=(0, 6))
        etiquetas_chip = {}
        for clave, color in (("Total", AZUL_OSCURO), *COLOR_ESTADO.items()):
            chip = ctk.CTkFrame(chips, fg_color=BLANCO, border_width=1,
                                border_color=BORDE, corner_radius=10)
            chip.pack(side="left", padx=(0, 8))
            num = self.etiqueta(chip, "0", 14, color, True)
            num.pack(side="left", padx=(12, 4), pady=6)
            self.etiqueta(chip, clave, 10, TEXTO2).pack(
                side="left", padx=(0, 12))
            etiquetas_chip[clave] = num

        def actualizar_chips():
            try:
                por_estado = calcular_resumen(donaciones)["por_estado"]
                etiquetas_chip["Total"].configure(text=str(len(donaciones)))
                for e in ESTADOS:
                    etiquetas_chip[e].configure(text=str(por_estado[e]))
            except tk.TclError:
                pass
        self._chips_fn = actualizar_chips
        actualizar_chips()

        vistas = []
        if self.puede("ver_donaciones"):
            vistas.append("Donaciones")
        if self.puede("ver_movimientos"):
            vistas.append("Movimientos de despacho")
        if not vistas:
            return
        if self.vista_don not in vistas:
            self.vista_don = vistas[0]

        cuerpo = ctk.CTkFrame(raiz, fg_color="transparent")

        def mostrar_vista(vista):
            self.vista_don = vista
            for w in cuerpo.winfo_children():
                w.destroy()
            self.contenido = cuerpo
            try:
                if vista == "Donaciones":
                    self._vista_donaciones()
                else:
                    self._vista_movimientos()
            finally:
                self.contenido = raiz

        if len(vistas) > 1:
            selector = ctk.CTkSegmentedButton(
                raiz, values=vistas, command=mostrar_vista,
                font=self.fuente(10, True), selected_color=AZUL_OSCURO,
                selected_hover_color=MENU_HOVER)
            selector.set(self.vista_don)
            selector.pack(anchor="w", padx=20, pady=(0, 8))
        cuerpo.pack(fill="both", expand=True)
        mostrar_vista(self.vista_don)

    def _vista_movimientos(self):
        barra, filtro_var = self.barra_busqueda(self.contenido,
                                                lambda: cargar())
        if self.puede("exportar"):
            self.boton(barra, "Exportar CSV",
                       lambda: self.exportar_csv(
                           "movimientos.csv", COLUMNAS_MOVIMIENTOS,
                           filas_movimientos()),
                       AZUL_OSCURO).pack(side="right")

        tabla = self.crear_tabla(self.contenido, COLUMNAS_MOVIMIENTOS,
                                 [1, 2, 3, 2, 4, 2, 3, 2, 2, 2])

        def cargar():
            tabla.limpiar()
            texto = filtro_var.get().strip().lower()
            for fila in filas_movimientos():
                if texto and texto not in " ".join(
                        str(x) for x in fila).lower():
                    continue
                tabla.agregar(fila, fila[0])
            tabla.terminar()

        def ver_comprobante():
            elegida = tabla.seleccion()
            if elegida is None:
                return
            for s in salidas_donaciones:
                if str(s["idsalida_donaciones"]) == elegida:
                    d = buscar_donacion(s["donacion_iddonacion"])
                    if d:
                        messagebox.showinfo("Detalle de la donación",
                                            texto_comprobante(d))

        tabla.al_doble_clic(ver_comprobante)
        cargar()

    def auditoria(self):
        """Registro de todo lo que ocurre en el sistema (solo admin)."""
        if not self.es_admin():
            return
        self.limpiar_contenido()
        self.encabezado(self.contenido, "Auditoría",
                        "Ingresos, salidas, creaciones, ediciones, cambios "
                        "de estado, eliminaciones y exportaciones. Solo la "
                        "ve el administrador.")
        try:
            registros = consultar_auditoria()
        except (ValueError, db.ErrorConexion) as error:
            messagebox.showerror("Auditoría", str(error))
            return

        columnas = ("ID", "Fecha", "Hora", "Usuario", "Nombre", "Rol",
                    "Acción", "Módulo", "Detalle")

        tarjetas = ctk.CTkFrame(self.contenido, fg_color="transparent")
        tarjetas.pack(fill="x", padx=15, pady=(0, 4))
        tarjetas.columnconfigure((0, 1, 2, 3), weight=1, uniform="aud")
        contadores = {}
        for i, (clave, color) in enumerate((
                ("Eventos mostrados", AZUL_OSCURO),
                ("Ingresos al sistema", VERDE),
                ("Cambios de datos", AMARILLO),
                ("Intentos fallidos", ROJO))):
            caja = ctk.CTkFrame(tarjetas, fg_color=BLANCO, border_width=1,
                                border_color=BORDE, corner_radius=12)
            caja.grid(row=0, column=i, padx=5, pady=4, sticky="nsew")
            self.etiqueta(caja, clave, 10, TEXTO2).pack(
                anchor="w", padx=14, pady=(8, 0))
            contadores[clave] = self.etiqueta(caja, "0", 18, color, True)
            contadores[clave].pack(anchor="w", padx=14, pady=(0, 8))

        barra, filtro_var = self.barra_busqueda(self.contenido,
                                                lambda: cargar())
        accion_var = tk.StringVar(value="Todas")
        usuario_var = tk.StringVar(value="Todos")
        periodo_var = tk.StringVar(value=PERIODOS[0])
        usuarios = sorted({r["usuario"] for r in registros if r["usuario"]})
        self.lista(barra, accion_var, ["Todas"] + ACCIONES_AUDITORIA, 160,
                   lambda x: cargar()).pack(side="left", padx=4)
        self.lista(barra, usuario_var, ["Todos"] + usuarios, 130,
                   lambda x: cargar()).pack(side="left", padx=4)
        self.lista(barra, periodo_var, PERIODOS, 150,
                   lambda x: cargar()).pack(side="left", padx=4)
        self.boton(barra, "Actualizar", self.auditoria, CELESTE).pack(
            side="right", padx=4)

        tabla = self.crear_tabla(self.contenido, columnas,
                                 [1, 2, 2, 2, 3, 3, 3, 2, 8])
        visibles = []

        def en_periodo(fecha):
            dias = (datetime.now().date() - fecha).days
            p = periodo_var.get()
            if p == "Hoy":
                return dias == 0
            if p == "Últimos 7 días":
                return dias <= 6
            if p == "Este mes":
                hoy = datetime.now().date()
                return (fecha.month, fecha.year) == (hoy.month, hoy.year)
            return True

        def fila_de(r):
            return [r["idauditoria"], r["fecha"], r["hora"], r["usuario"],
                    r["nombre"], r["rol"], r["accion"], r["modulo"],
                    r["detalle"].replace("\n", " ")]

        def cargar():
            tabla.limpiar()
            visibles.clear()
            texto = filtro_var.get().strip().lower()
            for r in registros:
                if accion_var.get() != "Todas" and \
                        r["accion"] != accion_var.get():
                    continue
                if usuario_var.get() != "Todos" and \
                        r["usuario"] != usuario_var.get():
                    continue
                if not en_periodo(r["fecha"]):
                    continue
                fila = fila_de(r)
                if texto and texto not in " ".join(
                        str(x) for x in fila).lower():
                    continue
                visibles.append(fila)
            for fila in visibles[:2000]:
                tabla.agregar(fila, fila[0])
            tabla.terminar()
            cuenta = lambda *acc: sum(1 for f in visibles if f[6] in acc)
            contadores["Eventos mostrados"].configure(text=str(len(visibles)))
            contadores["Ingresos al sistema"].configure(
                text=str(cuenta("Inicio de sesión")))
            contadores["Cambios de datos"].configure(text=str(cuenta(
                "Creación", "Edición", "Cambio de estado", "Eliminación")))
            contadores["Intentos fallidos"].configure(
                text=str(cuenta("Intento fallido")))

        def ver_detalle():
            elegida = tabla.seleccion()
            for r in registros:
                if str(r["idauditoria"]) == elegida:
                    messagebox.showinfo(
                        "Detalle del evento",
                        f"Fecha: {r['fecha']} {r['hora']}\n"
                        f"Usuario: {r['usuario'] or '-'} "
                        f"({r['nombre'] or '-'})\n"
                        f"Rol: {r['rol'] or '-'}\n"
                        f"Acción: {r['accion']}\nMódulo: {r['modulo']}\n\n"
                        f"{r['detalle']}")

        if self.puede("exportar"):
            self.boton(barra, "Exportar CSV",
                       lambda: self.exportar_csv("auditoria.csv", columnas,
                                                 visibles),
                       AZUL_OSCURO).pack(side="right", padx=4)
        tabla.al_doble_clic(ver_detalle)
        cargar()

    def lista_donantes(self):
        self.limpiar_contenido()

        self.encabezado(self.contenido, "Registro de donantes",
                        "Administra a las personas e instituciones que "
                        "realizaron aportes. Doble clic para ver sus "
                        "donaciones.")

        barra, filtro_var = self.barra_busqueda(self.contenido,
                                                lambda: cargar())

        columnas = ("ID", "Nombre", "Tipo", "Teléfono", "Correo",
                    "Dirección", "Donaciones", "Editado")

        tabla = self.crear_tabla(self.contenido, columnas,
                                 [1, 3, 2, 2, 3, 3, 2, 2])

        def cargar():
            tabla.limpiar()
            texto = filtro_var.get().strip().lower()

            for fila in filas_donantes():
                if texto and texto not in " ".join(
                        str(x) for x in fila).lower():
                    continue
                tabla.agregar(fila, fila[0])

            tabla.terminar()

        def seleccionado():
            seleccion = tabla.seleccion()
            if seleccion is None:
                messagebox.showwarning("Selecciona",
                                       "Selecciona un donante de la tabla.")
                return None
            return int(seleccion)

        def ver_donaciones():
            id_d = seleccionado()
            if id_d is None:
                return

            lineas = []
            for d in donaciones:
                if d["donante_idtabla_donante"] == id_d:
                    lineas.append(
                        f"{obtener_comprobante(d['iddonacion'])} · "
                        f"{d['fecha']} {d['hora']} · "
                        f"{obtener_detalle(d)} · {d['estado']}")

            if not lineas:
                lineas = ["Aún no tiene donaciones."]

            messagebox.showinfo(nombre_completo(buscar_donante_id(id_d)),
                                "\n".join(lineas))

        def ver_ediciones():
            id_d = seleccionado()
            if id_d is None:
                return
            self.ventana_ediciones(
                "Donante", id_d,
                "Ediciones de " + nombre_completo(buscar_donante_id(id_d)))

        def editar():
            id_d = seleccionado()
            if id_d is None:
                return

            d = buscar_donante_id(id_d)

            ventana, zona = self.ventana_scroll("Editar donante", 520, 780)

            self.etiqueta(zona, "Editar donante", 14, AZUL_OSCURO,
                          True).pack(anchor="w", padx=30, pady=(20, 0))
            self.etiqueta(zona, "* Campo obligatorio", 9, ROJO, True).pack(
                anchor="w", padx=30, pady=(4, 0))

            campos = [("Nombre", "nombre", True, ""),
                      ("Apellido paterno", "apellido_paterno", False, ""),
                      ("Apellido materno", "apellido_materno", True, ""),
                      ("Teléfono", "telefono", True, "(mín. 7 dígitos)"),
                      ("Correo", "correo", True, ""),
                      ("Dirección", "direccion", True, "")]

            variables = {}
            widgets_ed = {}
            for texto, clave, obligatorio, nota in campos:
                var = tk.StringVar(value=d[clave])
                variables[clave] = (var, obligatorio)
                widgets_ed[clave] = self.campo_vertical(
                    zona, texto, var, 320, nota,
                    requerido=obligatorio, margen=30,
                    filtro=FILTRO_DONANTE[clave])

            tipo = tk.StringVar(value=d["tipo_donante"])
            self.campo_vertical(zona, "Tipo de donante", tipo, 320,
                                valores=TIPOS_DONANTE, margen=30)

            motivo = tk.StringVar()
            entrada_motivo = self.campo_vertical(
                zona, "Motivo de la edición", motivo, 320,
                f"(mín. {MOTIVO_MIN} caracteres)", margen=30)

            def guardar():
                valores = {}
                pares = []
                for clave, (var, obligatorio) in variables.items():
                    valores[clave] = var.get().strip()
                    if obligatorio:
                        pares.append((var, widgets_ed[clave]))
                pares.append((motivo, entrada_motivo))
                if self.faltantes(pares):
                    return

                if not correo_valido(valores["correo"]):
                    self.resaltar_falta(widgets_ed["correo"])
                    messagebox.showwarning("Correo inválido",
                                           "Escribe un correo válido.",
                                           parent=ventana)
                    return

                if not telefono_valido(valores["telefono"]):
                    self.resaltar_falta(widgets_ed["telefono"])
                    messagebox.showwarning(
                        "Teléfono inválido",
                        "Usa solo números (mínimo 7 dígitos, máximo 12).",
                        parent=ventana)
                    return

                try:
                    actualizar_donante(
                        id_d, valores["nombre"],
                        valores["apellido_paterno"],
                        valores["apellido_materno"], tipo.get(),
                        valores["telefono"], valores["correo"],
                        valores["direccion"], self.nombre_admin,
                        motivo.get())
                except ValueError as error:
                    messagebox.showwarning("Atención", str(error),
                                           parent=ventana)
                    return

                ventana.destroy()
                cargar()

            botones = ctk.CTkFrame(zona, fg_color=BLANCO)
            botones.pack(pady=20)
            self.boton(botones, "Cancelar", ventana.destroy,
                       CELESTE_CLARO, AZUL_OSCURO).pack(side="left", padx=5)
            self.boton(botones, "Guardar cambios", guardar, VERDE).pack(
                side="left", padx=5)

        def borrar():
            id_d = seleccionado()
            if id_d is None:
                return

            if not messagebox.askyesno("Eliminar",
                                       "¿Deseas eliminar este donante?"):
                return

            def confirmar(motivo):
                try:
                    eliminar_donante(id_d, self.nombre_admin, motivo)
                except ValueError as error:
                    messagebox.showwarning("Atención", str(error))
                    return
                cargar()

            self.ventana_motivo(
                "Motivo de la eliminación",
                "Escribe por qué se elimina al donante. Quedará guardado "
                "en el historial de ediciones.",
                confirmar, "Eliminar", ROJO)

        tabla.al_doble_clic(ver_donaciones)

        acciones = ctk.CTkFrame(self.contenido, fg_color="transparent")
        acciones.pack(fill="x", padx=20, pady=(2, 0), before=tabla)

        for texto, funcion, color, permiso in (
                ("Editar", editar, CELESTE, "editar_donante"),
                ("Ver ediciones", ver_ediciones, AZUL_OSCURO,
                 "ver_donantes"),
                ("Eliminar", borrar, ROJO, "eliminar_donante"),
                ("Exportar CSV",
                 lambda: self.exportar_csv("donantes.csv", columnas,
                                           filas_donantes()), AZUL_OSCURO,
                 "exportar")):
            if not self.puede(permiso):
                continue
            self.boton(acciones, texto, funcion, color).pack(
                side="left", padx=(0, 8))

        cargar()

    def configuracion(self, vista="Roles y permisos"):
        if not self.puede("configuracion"):
            return
        self.limpiar_contenido()
        self.encabezado(self.contenido, "Configuración",
                        "Administra los roles, sus permisos y las cuentas "
                        "de usuario.")

        selector = ctk.CTkSegmentedButton(
            self.contenido, values=["Roles y permisos", "Usuarios"],
            command=self.configuracion, font=self.fuente(10, True),
            selected_color=AZUL_OSCURO, selected_hover_color=MENU_HOVER)
        selector.set(vista)
        selector.pack(anchor="w", padx=20, pady=(0, 8))

        acciones = ctk.CTkFrame(self.contenido, fg_color="transparent")
        acciones.pack(fill="x", padx=20, pady=(2, 0))

        if vista == "Usuarios":
            self._vista_usuarios(acciones)
        else:
            self._vista_roles(acciones)

    def _vista_roles(self, acciones):
        tabla = self.crear_tabla(
            self.contenido, ("ID", "Rol", "Descripción", "Usuarios",
                             "Permisos"), [1, 4, 6, 2, 2])
        for r in roles:
            total = (len(PERMISOS) if r["idrol"] == ROL_ADMIN
                     else len(r["permisos"]))
            usuarios = sum(1 for u in USUARIOS.values()
                           if u["rol"] == r["idrol"])
            tabla.agregar((r["idrol"], r["nombre"], r["descripcion"],
                           usuarios, total), r["idrol"])
        tabla.terminar()

        def editar():
            elegido = tabla.seleccion()
            if elegido is None:
                messagebox.showwarning("Selecciona", "Selecciona un rol.")
            elif int(elegido) == ROL_ADMIN:
                messagebox.showinfo(
                    "Rol protegido", "El Administrador siempre tiene todos "
                    "los permisos.")
            else:
                self.ventana_rol(buscar_rol(int(elegido)))

        tabla.al_doble_clic(editar)
        self.boton(acciones, "Nuevo rol",
                   lambda: self.ventana_rol(None), VERDE).pack(
            side="left", padx=(0, 8))
        self.boton(acciones, "Editar permisos", editar, CELESTE).pack(
            side="left")

    def ventana_rol(self, rol):
        titulo = "Editar rol" if rol else "Nuevo rol"
        ventana, zona = self.ventana_scroll(titulo, 480, 700)
        self.etiqueta(zona, titulo, 14, AZUL_OSCURO, True).pack(
            anchor="w", padx=30, pady=(20, 0))

        nombre = tk.StringVar(value=rol["nombre"] if rol else "")
        descripcion = tk.StringVar(value=rol["descripcion"] if rol else "")
        motivo = tk.StringVar()
        self.campo_vertical(zona, "Nombre del rol", nombre, 320, margen=30)
        self.campo_vertical(zona, "Descripción", descripcion, 320,
                            requerido=False, margen=30)

        self.etiqueta(zona, "Permisos", 11, TURQUESA, True).pack(
            anchor="w", padx=30, pady=(10, 4))
        marcas = {}
        for clave, texto in PERMISOS.items():
            if clave == "configuracion":
                continue
            marcas[clave] = tk.BooleanVar(
                value=bool(rol) and clave in rol["permisos"])
            ctk.CTkCheckBox(zona, text=texto, variable=marcas[clave],
                            text_color=TEXTO, fg_color=CELESTE,
                            hover_color=AZUL_OSCURO,
                            font=self.fuente(10)).pack(
                anchor="w", padx=30, pady=3)

        self.campo_vertical(zona, "Motivo", motivo, 320,
                            f"(mín. {MOTIVO_MIN} caracteres)", margen=30)

        def guardar():
            try:
                guardar_rol(rol["idrol"] if rol else None, nombre.get(),
                            descripcion.get(),
                            [k for k, v in marcas.items() if v.get()],
                            self.nombre_admin, motivo.get())
            except (ValueError, db.ErrorConexion) as error:
                messagebox.showwarning("Atención", str(error),
                                       parent=ventana)
                return
            ventana.destroy()
            self.configuracion("Roles y permisos")

        self.boton(zona, "Guardar", guardar, VERDE).pack(pady=18)

    def _vista_usuarios(self, acciones):
        tabla = self.crear_tabla(
            self.contenido, ("Usuario", "Nombre", "Rol", "Situación"),
            [3, 5, 4, 2])
        for usuario, u in USUARIOS.items():
            tabla.agregar((usuario, u["nombre"], nombre_rol(u["rol"]),
                           "Activo" if u["activo"] else "Inactivo"), usuario)
        tabla.terminar()

        def seleccionado():
            elegido = tabla.seleccion()
            if elegido is None:
                messagebox.showwarning("Selecciona",
                                       "Selecciona un usuario.")
            return elegido

        def cambiar_rol():
            usuario = seleccionado()
            if usuario:
                self.ventana_usuario(usuario)

        def alternar():
            usuario = seleccionado()
            if not usuario:
                return
            u = USUARIOS[usuario]

            def confirmar(motivo):
                try:
                    modificar_usuario(usuario, u["rol"], not u["activo"],
                                      self.usuario, self.nombre_admin, motivo)
                except (ValueError, db.ErrorConexion) as error:
                    messagebox.showwarning("Atención", str(error))
                    return
                self.configuracion("Usuarios")

            self.ventana_motivo(
                "Activar / desactivar",
                f"Escribe el motivo para cambiar la situación de {usuario}.",
                confirmar)

        for texto, funcion, color in (
                ("Nuevo usuario", lambda: self.ventana_usuario(None), VERDE),
                ("Cambiar rol", cambiar_rol, CELESTE),
                ("Activar / desactivar", alternar, AZUL_OSCURO)):
            self.boton(acciones, texto, funcion, color).pack(
                side="left", padx=(0, 8))

    def ventana_usuario(self, usuario):
        titulo = f"Cambiar rol de {usuario}" if usuario else "Nuevo usuario"
        ventana, zona = self.ventana_scroll(titulo, 480, 620)
        self.etiqueta(zona, titulo, 14, AZUL_OSCURO, True).pack(
            anchor="w", padx=30, pady=(20, 0))

        por_nombre = {r["nombre"]: r["idrol"] for r in roles}
        actual = USUARIOS.get(usuario)
        rol = tk.StringVar(value=nombre_rol(actual["rol"]) if actual
                           else "Recepcionista")
        if rol.get() not in por_nombre:
            rol.set(next(iter(por_nombre)))
        nombre, nuevo, clave, motivo = (tk.StringVar() for _ in range(4))

        if not usuario:
            self.campo_vertical(zona, "Nombre completo", nombre, 320,
                                margen=30, filtro="nombre", maximo=100)
            self.campo_vertical(zona, "Usuario", nuevo, 320,
                                "(mín. 4)", margen=30, filtro="usuario")
            self.campo_vertical(zona, "Contraseña", clave, 320,
                                f"(mín. {CLAVE_MIN})", show="*", margen=30)
        self.campo_vertical(zona, "Rol", rol, 320,
                            valores=list(por_nombre), margen=30)
        if usuario:
            self.campo_vertical(zona, "Motivo", motivo, 320,
                                f"(mín. {MOTIVO_MIN} caracteres)", margen=30)

        def guardar():
            try:
                if usuario:
                    modificar_usuario(
                        usuario, por_nombre[rol.get()], actual["activo"],
                        self.usuario, self.nombre_admin, motivo.get())
                else:
                    login = nuevo.get().strip()
                    if not nombre.get().strip():
                        raise ValueError("Escribe el nombre completo.")
                    if len(login) < 4 or " " in login:
                        raise ValueError("El usuario debe tener mínimo 4 "
                                         "caracteres y no llevar espacios.")
                    if len(clave.get()) < CLAVE_MIN:
                        raise ValueError(f"La contraseña debe tener mínimo "
                                         f"{CLAVE_MIN} caracteres.")
                    registrar_usuario(nombre.get().strip(), login,
                                      clave.get(), por_nombre[rol.get()],
                                      self.nombre_admin)
            except (ValueError, db.ErrorConexion) as error:
                messagebox.showwarning("Atención", str(error),
                                       parent=ventana)
                return
            ventana.destroy()
            self.configuracion("Usuarios")

        self.boton(zona, "Guardar", guardar, VERDE).pack(pady=18)



if __name__ == "__main__":
    # Antes de abrir la ventana principal: conectar con MySQL (XAMPP).
    try:
        db.conectar()
        cargar_desde_bd()
    except (db.ErrorConexion, ValueError) as error:
        aviso = tk.Tk()
        aviso.withdraw()
        messagebox.showerror(
            "No se pudo conectar a la base de datos",
            "Abre el Panel de Control de XAMPP y pulsa «Start» en MySQL; "
            "luego vuelve a abrir el sistema.\n\n"
            f"Detalle: {error}")
        aviso.destroy()
        sys.exit(1)

    app = SistemaDonaciones()
    app.mainloop()
