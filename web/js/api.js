// Llamadas a la API. Todas las peticiones que modifican datos llevan la
// cabecera X-EntrenaModelosML (protección CSRF).

export class ErrorApi extends Error {
  constructor(estado, clave, datos) {
    super(clave);
    this.estado = estado;
    this.clave = clave;
    this.datos = datos;
  }
}

async function llamar(metodo, ruta, cuerpo) {
  const opciones = { method: metodo, headers: { "X-EntrenaModelosML": "1" }, credentials: "same-origin" };
  if (cuerpo !== undefined) {
    opciones.headers["Content-Type"] = "application/json";
    opciones.body = JSON.stringify(cuerpo);
  }
  let respuesta;
  try {
    respuesta = await fetch(ruta, opciones);
  } catch {
    throw new ErrorApi(0, "error.sin_conexion", {});
  }
  if (respuesta.status === 204) return null;
  const datos = await respuesta.json().catch(() => ({}));
  if (!respuesta.ok) {
    const detalle = datos.detail;
    if (detalle && typeof detalle === "object" && !Array.isArray(detalle) && detalle.error) {
      throw new ErrorApi(respuesta.status, detalle.error, detalle);
    }
    // Errores de validación de FastAPI (422): se informa del primer campo.
    if (Array.isArray(detalle) && detalle.length) {
      const campo = detalle[0].loc?.at(-1) ?? "";
      throw new ErrorApi(respuesta.status, "error.datos_no_validos", { campo });
    }
    throw new ErrorApi(respuesta.status, "error.inesperado", {});
  }
  return datos;
}

export const api = {
  get: (ruta) => llamar("GET", ruta),
  post: (ruta, cuerpo = {}) => llamar("POST", ruta, cuerpo),
  put: (ruta, cuerpo = {}) => llamar("PUT", ruta, cuerpo),
  patch: (ruta, cuerpo = {}) => llamar("PATCH", ruta, cuerpo),
  delete: (ruta) => llamar("DELETE", ruta),
};
