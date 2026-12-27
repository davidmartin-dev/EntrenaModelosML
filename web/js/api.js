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

function errorDeRespuesta(estado, datos) {
  const detalle = datos?.detail;
  if (detalle && typeof detalle === "object" && !Array.isArray(detalle) && detalle.error) {
    return new ErrorApi(estado, detalle.error, detalle);
  }
  return new ErrorApi(estado, estado === 413 ? "error.archivo_demasiado_grande" : "error.inesperado", {});
}

// Envío de archivos (multipart) con progreso. alProgreso recibe un número entre 0 y 1.
function enviarArchivos(ruta, formulario, alProgreso) {
  return new Promise((resolver, rechazar) => {
    const xhr = new XMLHttpRequest();
    xhr.open("POST", ruta);
    xhr.setRequestHeader("X-EntrenaModelosML", "1");
    xhr.responseType = "json";
    if (alProgreso) xhr.upload.addEventListener("progress", (e) => e.lengthComputable && alProgreso(e.loaded / e.total));
    xhr.addEventListener("load", () => {
      if (xhr.status >= 200 && xhr.status < 300) resolver(xhr.response);
      else rechazar(errorDeRespuesta(xhr.status, xhr.response));
    });
    xhr.addEventListener("error", () => rechazar(new ErrorApi(0, "error.sin_conexion", {})));
    xhr.send(formulario);
  });
}

// Respuesta de texto (los dibujos en SVG). El navegador la guarda y pregunta si sigue valiendo.
async function leerTexto(ruta) {
  let respuesta;
  try {
    respuesta = await fetch(ruta, { credentials: "same-origin", cache: "no-cache" });
  } catch {
    throw new ErrorApi(0, "error.sin_conexion", {});
  }
  if (!respuesta.ok) throw errorDeRespuesta(respuesta.status, await respuesta.json().catch(() => ({})));
  return respuesta.text();
}

export const api = {
  archivos: enviarArchivos,
  texto: leerTexto,
  get: (ruta) => llamar("GET", ruta),
  post: (ruta, cuerpo = {}) => llamar("POST", ruta, cuerpo),
  put: (ruta, cuerpo = {}) => llamar("PUT", ruta, cuerpo),
  patch: (ruta, cuerpo = {}) => llamar("PATCH", ruta, cuerpo),
  delete: (ruta) => llamar("DELETE", ruta),
};
