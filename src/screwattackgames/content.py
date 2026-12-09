"""Genera titulos y textos a partir de los datos del item.

Logica pura y deterministica: no toca red ni base de datos, por lo que
se puede probar con tests sin credenciales.
"""

from __future__ import annotations

from .models import Item

# Limite de caracteres del titulo en Mercado Libre.
# TODO: confirmar el valor vigente en la documentacion de la API.
ML_TITLE_MAX = 60

_CONDICION = {
    "nuevo": "Nuevo",
    "excelente": "Estado excelente",
    "bueno": "Buen estado",
    "regular": "Estado regular",
    "para_repuestos": "Para repuestos",
}


def ml_title(item: Item) -> str:
    """Titulo para Mercado Libre, recortado al limite sin cortar palabras."""
    partes = [item.title]
    if item.platform:
        partes.append(item.platform)
    if item.completeness:
        partes.append(item.completeness)
    if item.tested_working:
        partes.append("Probado")

    titulo = " ".join(p.strip() for p in partes if p and p.strip())
    return _recortar(titulo, ML_TITLE_MAX)


def ml_description(item: Item) -> str:
    """Descripcion para Mercado Libre."""
    lineas = [item.title]
    if item.platform:
        lineas.append(f"Plataforma: {item.platform}")
    lineas.append(f"Condicion: {_CONDICION.get(item.condition, item.condition)}")
    if item.completeness:
        lineas.append(f"Incluye: {item.completeness}")
    if item.region:
        lineas.append(f"Region: {item.region}")
    lineas.append(
        "Probado y funcionando." if item.tested_working else "No probado."
    )
    if item.notes:
        lineas.append("")
        lineas.append(item.notes)
    return "\n".join(lineas)


def social_caption(item: Item) -> str:
    """Caption para Instagram y Facebook, con hashtags al final."""
    encabezado = item.title
    if item.platform:
        encabezado = f"{encabezado} ({item.platform})"

    cuerpo = [encabezado, _CONDICION.get(item.condition, item.condition)]
    if item.completeness:
        cuerpo.append(item.completeness)
    if item.list_price_clp:
        cuerpo.append(f"${item.list_price_clp:,.0f}".replace(",", "."))
    cuerpo.append("Escribeme por DM.")

    return "\n".join(cuerpo) + "\n\n" + " ".join(hashtags(item))


def hashtags(item: Item) -> list[str]:
    """Hashtags fijos mas los derivados de la plataforma del item."""
    etiquetas = ["#retro", "#videojuegos", "#retrogaming", "#chile"]
    if item.platform:
        slug = "".join(c for c in item.platform.lower() if c.isalnum())
        if slug:
            etiquetas.append(f"#{slug}")
    return etiquetas


def _recortar(texto: str, maximo: int) -> str:
    if len(texto) <= maximo:
        return texto
    corte = texto[:maximo].rsplit(" ", 1)[0]
    return corte if corte else texto[:maximo]
