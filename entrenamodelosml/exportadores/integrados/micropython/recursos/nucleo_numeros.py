
def leer_fila(entrada):
    """Fila de números: lista, tupla o texto «1.5, 2, 3» (con «;» o tabuladores, coma decimal: «1,5; 2; 3»)."""
    if isinstance(entrada, str):
        t = entrada.strip().split("\n")[0].strip()
        if ";" in t or "\t" in t:
            celdas = [c.replace(",", ".") for c in t.replace("\t", ";").split(";")]
        elif "," in t:
            celdas = t.split(",")
        else:
            celdas = t.split()
        try:
            entrada = [float(c.strip()) for c in celdas]
        except ValueError:
            raise ValueError(_ERROR_FILA)
    if len(entrada) != len(COLUMNAS):
        raise ValueError(_ERROR_FILA)
    return [(float(entrada[i]) - _MEDIA[i]) / _ESCALA[i] for i in range(len(COLUMNAS))]
