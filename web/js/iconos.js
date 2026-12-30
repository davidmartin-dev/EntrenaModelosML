// Iconos SVG propios (trazo de 24×24, color del texto) para las acciones de listados y paneles.
// El texto de la acción va en el título emergente (title) y en aria-label para lectores de pantalla.
import { esc } from "./ui.js";

const TRAZOS = {
  // Documento con líneas: instrucciones
  instrucciones: '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6M9 9h2"/>',
  // Documento con signo más: añadir instrucciones
  instrucciones_anadir: '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M12 11v6M9 14h6"/>',
  // Lápiz: renombrar
  renombrar: '<path d="M4 20h4L19 9a2.8 2.8 0 0 0-4-4L4 16z"/><path d="M13.5 6.5l4 4"/>',
  // Llave: contraseña
  clave: '<circle cx="8" cy="15" r="4"/><path d="M11 12l9-9M17 6l3 3M15 8l2 2"/>',
  // Disco: cuota
  cuota: '<ellipse cx="12" cy="6" rx="8" ry="3"/><path d="M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
  // Caja: archivar
  archivar: '<rect x="3" y="4" width="18" height="5" rx="1"/><path d="M5 9v10a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V9M10 13h4"/>',
  // Flecha circular hacia atrás: restaurar
  restaurar: '<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/>',
  // Papelera: borrar
  borrar: '<path d="M4 7h16M10 11v6M14 11v6M6 7l1 13a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1l1-13M9 7V4h6v3"/>',
  // Carpeta abierta: abrir el editor del proyecto
  abrir: '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v1"/><path d="M3 7v11a2 2 0 0 0 2 2h12.5a2 2 0 0 0 1.9-1.4L22 12H7.5a2 2 0 0 0-1.9 1.4L3 20"/>',
  // Flechas en círculo: generar código nuevo
  regenerar: '<path d="M21 12a9 9 0 0 1-15.5 6.3L3 16M3 12a9 9 0 0 1 15.5-6.3L21 8"/><path d="M21 3v5h-5M3 21v-5h5"/>',
  // Ojo y ojo tachado: ver u ocultar el detalle
  ver: '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
  ocultar: '<path d="M10.7 5.1A10 10 0 0 1 12 5c6.5 0 10 7 10 7a17 17 0 0 1-2.2 3.2M6.6 6.6A17 17 0 0 0 2 12s3.5 7 10 7a9.7 9.7 0 0 0 5.4-1.6"/><path d="M3 3l18 18M9.9 9.9a3 3 0 0 0 4.2 4.2"/>',
  // Botón de encendido: activar o desactivar una cuenta
  activar: '<path d="M12 3v9"/><path d="M6.3 7a8 8 0 1 0 11.4 0"/>',
  desactivar: '<circle cx="12" cy="12" r="9"/><path d="M5.6 5.6l12.8 12.8"/>',
  // Dos barras: pausar; triángulo: reanudar; cuadrado: cancelar (detener)
  pausar: '<rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/>',
  reanudar: '<path d="M7 4.5v15a1 1 0 0 0 1.5.9l12-7.5a1 1 0 0 0 0-1.8l-12-7.5A1 1 0 0 0 7 4.5z"/>',
  detener: '<rect x="5" y="5" width="14" height="14" rx="2"/>',
  // Matraz: probar un módulo
  probar: '<path d="M9 3h6M10 3v6L4.5 18.5A1.7 1.7 0 0 0 6 21h12a1.7 1.7 0 0 0 1.5-2.5L14 9V3"/><path d="M7 15h10"/>',
  // Diana: probar un modelo con entradas nuevas
  probar_modelo: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>',
  // Flecha hacia una bandeja: descargar un modelo (paso «Descargas»)
  descargar: '<path d="M12 3v12M7 10l5 5 5-5"/><path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/>',
  // Signo más: añadir
  anadir: '<path d="M12 5v14M5 12h14"/>',
  // Hoja con signo más: crear
  crear: '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M12 11v7M8.5 14.5h7"/>',
  // Flecha que sale de una bandeja: importar (subir un .zip)
  importar: '<path d="M12 15V3M7 8l5-5 5 5"/><path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/>',
  // Caja con flecha hacia fuera: exportar
  exportar: '<path d="M21 14v5a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5"/><path d="M15 3h6v6M21 3l-9 9"/>',
  // Flecha hacia una carpeta: mover a otra clase
  mover: '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M8 13.5h8M13 10.5l3 3-3 3"/>',
  // Papelera con flecha hacia dentro: enviar a la papelera (se puede recuperar)
  papelera: '<path d="M4 7h16M6 7l1 13a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1l1-13M9 7V4h6v3"/><path d="M12 10v7M9.5 14.5 12 17l2.5-2.5"/>',
  // Persona con estrella: cambiar el rol o el centro de una cuenta
  rol: '<circle cx="9" cy="8" r="4"/><path d="M2 21v-1a6 6 0 0 1 6-6h2"/><path d="M17.5 13.5l1.2 2.4 2.6.4-1.9 1.8.5 2.6-2.4-1.2-2.4 1.2.5-2.6-1.9-1.8 2.6-.4z"/>',
  // Edificio: gestionar un centro
  centro: '<path d="M3 21h18M5 21V8l7-5 7 5v13"/><path d="M9 21v-5h6v5M9 11h.01M15 11h.01"/>',
  // Puerta con flecha hacia fuera: cerrar la sesión
  salir: '<path d="M10 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h4"/><path d="M15 8l4 4-4 4M19 12H9"/>',
  // Ficha con gráfico de barras: ver la ficha de un modelo
  ficha: '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M8 17v-4M12 17V8M16 17v-6"/>',
};

export function icono(nombre) {
  return `<svg class="svg-icono" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${TRAZOS[nombre] ?? ""}</svg>`;
}

// Botón de acción con icono. «titulo» es el texto ya traducido.
export function botonIcono(accion, nombreIcono, titulo, { peligro = false, extra = "", tipo = "button", clase = "" } = {}) {
  return `<button type="${tipo}" class="boton-icono${peligro ? " peligro" : ""}${clase ? " " + clase : ""}" data-accion="${esc(accion)}" data-icono="${esc(nombreIcono)}" title="${esc(titulo)}" aria-label="${esc(titulo)}" ${extra}>${icono(nombreIcono)}</button>`;
}

// Enlace con icono (para navegar, p. ej. abrir el editor de un proyecto).
export function enlaceIcono(href, nombreIcono, titulo) {
  return `<a class="boton-icono" data-icono="${esc(nombreIcono)}" href="${esc(href)}" title="${esc(titulo)}" aria-label="${esc(titulo)}">${icono(nombreIcono)}</a>`;
}

// --- Iconos de web/img/iconos (pasos, tipos, exportadores y algoritmos; ver docs/tecnica/iconos.md) ---

const ICONO_ALGORITMO = {
  audio_cnn: "espectrograma", audio_mfcc: "arboles-sonido", audio_yamnet: "yamnet", audio_palabras: "palabras-habladas",
  audio_sonidos: "detector-sonidos", imagen_cnn: "red-convolucional", imagen_knn: "k-vecinos", imagen_mobilenet: "mobilenet",
  imagen_mobilenet96: "mobilenet", numeros_arbol: "arbol-decision", numeros_microbit: "arbol-decision",
  numeros_kit_arduino: "arbol-decision", numeros_kit_microbit: "arbol-decision", numeros_bosque: "bosque-aleatorio",
  numeros_red: "red-neuronal", numeros_vecinos: "vecinos-cercanos", texto_naive_bayes: "naive-bayes", texto_red: "red-palabras",
  texto_regresion: "regresion-logistica", texto_frases: "multilingue", demo_lineal: "clasificador-lineal",
};
const ICONO_EXPORTADOR = {
  microbit_makecode: "microbit", microbit_palabras: "microbit", kit_microbit: "microbit", cyberpi_mblock: "cyberpi",
  kit_arduino: "arduino", espdl: "esp32", espnn: "esp32", html: "html", appinventor: "appinventor", micropython: "micropython",
  python: "python", turbowarp: "turbowarp",
};

// Dibujo de un archivo de web/img/iconos, p. ej. dibujo("pasos/datos"). Toma el color del texto.
export function dibujo(ruta, tamano = 24) {
  return `<svg class="dibujo" viewBox="0 0 24 24" width="${tamano}" height="${tamano}" aria-hidden="true" focusable="false"><use href="img/iconos/${ruta}.svg#icono"></use></svg>`;
}

export function dibujoAlgoritmo(id, tamano) {
  return dibujo(`algoritmos/${Object.hasOwn(ICONO_ALGORITMO, id) ? ICONO_ALGORITMO[id] : "generico"}`, tamano);
}

// El exportador «arduino» sirve a la UNO R4 y a las ESP32: ahí decide el destino.
export function dibujoExportador(id, destino, tamano) {
  const nombre = id === "arduino" ? (destino.startsWith("esp32") ? "esp32" : "arduino")
    : Object.hasOwn(ICONO_EXPORTADOR, id) ? ICONO_EXPORTADOR[id] : "generico";
  return dibujo(`exportadores/${nombre}`, tamano);
}
