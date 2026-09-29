def hora_24(valor):
    """Hora en formato 24 h (HH:MM)."""
    if valor is None:
        return ""
    return valor.strftime("%H:%M")
