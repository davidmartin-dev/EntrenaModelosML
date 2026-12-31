// Pestañas del panel de administración (fase 7): módulos y exportadores, servidor y perfil de
// recursos, caducidad de proyectos, copias de seguridad y base de datos.
import { api } from "../api.js";
import { t } from "../i18n.js";
import { botonIcono, enlaceIcono } from "../iconos.js";
import { ordenar, paginar } from "../listado.js";
import { repetir } from "../trabajos.js";
import { estado } from "../app.js";
import { aviso, avisoError, dialogo, esc, fechaHora, formatosAdmitidos, html, tamano } from "../ui.js";

const numero = (n, decimales = 0) => Number(n).toLocaleString(document.documentElement.lang, { maximumFractionDigits: decimales });
const porcentaje = (x) => `${numero(x * 100)} %`;
const idioma = () => document.documentElement.lang;
const espera = (ms) => new Promise((r) => setTimeout(r, ms));

// Cuerpo del diálogo de «Instalar dependencias»: qué se instala, la orden de pip y, si el manifiesto lo
// dice, cuánto disco ocupará (PyTorch para ESP-DL, por ejemplo).
function cuerpoDependencias(r, texto) {
  const orden = ["pip install", ...(r.opciones ?? []), ...r.paquetes].join(" ");
  const espacio = r.espacio_mb
    ? `<p class="texto-aviso">${esc(t("paquetes.espacio", { tamano: tamano(r.espacio_mb * 1024 * 1024) }))}</p>` : "";
  return `<p>${esc(texto)}</p>${espacio}<pre class="bloque-codigo">${esc(orden)}</pre>`;
}

// Barra de progreso con texto (reutiliza el medidor de la cuota).
function medidor(fraccion, texto, { aviso: limiteAviso = 0.75, peligro = 0.9 } = {}) {
  const f = Math.max(0, Math.min(1, fraccion || 0));
  const clase = f >= peligro ? "medidor-peligro" : f >= limiteAviso ? "medidor-aviso" : "";
  return `<div class="medidor-caja"><div class="medidor-texto"><span>${esc(texto)}</span><strong>${porcentaje(f)}</strong></div>
    <div class="medidor ${clase}" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${Math.round(f * 100)}"><span style="width:${(f * 100).toFixed(1)}%"></span></div></div>`;
}

// Espera a que termine una tarea larga del servidor (copia, migración) mostrando su avance.
async function seguirTarea(id, caja) {
  for (;;) {
    const tarea = await api.get(`/api/admin/tareas/${id}`);
    if (caja) {
      const f = tarea.total ? tarea.hechos / tarea.total : 0;
      caja.hidden = false;
      caja.innerHTML = medidor(f, t("tareas.fase." + (tarea.fase || "preparando")), { aviso: 2, peligro: 2 });
    }
    if (tarea.estado !== "en_curso") {
      if (caja) caja.hidden = true;
      return tarea;
    }
    await espera(700);
  }
}

// --- Módulos de algoritmos y exportadores -------------------------------------------------------

export function panelModulos() {
  const v = html(`<div>
    <section class="tarjeta">
      <h2 data-i18n="paquetes.titulo"></h2>
      <p class="ayuda" data-i18n="paquetes.ayuda"></p>
      ${formatosAdmitidos([".zip"], estado.servidor.max_paquete)}
      <form id="f-paquete" class="formulario fila-formulario">
        <label><span data-i18n="paquetes.archivo"></span><input type="file" name="archivo" accept=".zip,application/zip" required></label>
        <label class="casilla"><input type="checkbox" name="reemplazar"><span data-i18n="paquetes.reemplazar"></span></label>
        <button type="submit" data-i18n="paquetes.instalar"></button>
      </form>
      <div class="caja-progreso" id="progreso-paquete" hidden></div>
    </section>
    <section class="tarjeta">
      <h2 data-i18n="modulos.titulo"></h2>
      <p class="ayuda" id="modulos-ayuda"></p>
      <div id="tabla-modulos"></div>
    </section>
    <section class="tarjeta">
      <h2 data-i18n="exportadores.titulo"></h2>
      <p class="ayuda" id="exportadores-ayuda"></p>
      <div id="tabla-exportadores"></div>
    </section></div>`).firstElementChild;

  const cajaModulos = v.querySelector("#tabla-modulos");
  const cajaExportadores = v.querySelector("#tabla-exportadores");
  const formulario = v.querySelector("#f-paquete");
  const progreso = v.querySelector("#progreso-paquete");
  let modulos = [], exportadores = [];
  const instalandoDeps = new Set();

  async function pintarModulos() {
    const r = await api.get(`/api/admin/modulos?idioma=${idioma()}`);
    modulos = r.modulos;
    v.querySelector("#modulos-ayuda").textContent = t("modulos.ayuda", { carpeta: r.carpeta });
    const filas = modulos.map((m) => {
      const faltan = m.prueba === "fallido" && /^faltan los paquetes/.test(m.prueba_mensaje ?? "");
      return `<tr data-id="${esc(m.id)}" class="${m.habilitado ? "" : "archivado"}">
        <td><strong>${esc(m.nombre)}</strong>${m.experimental ? ` <span class="etiqueta etiqueta-experimental" title="${esc(t("experimental.ayuda"))}">${esc(t("experimental.etiqueta"))}</span>` : ""}<br><span class="ayuda">${esc(m.id)} · v${esc(m.version)} · ${esc(t(m.integrado ? "modulos.integrado" : "modulos.instalado"))}</span></td>
        <td>${esc((m.tipos ?? []).map((x) => t("tipo." + x)).join(", "))}</td>
        <td>${esc(t(m.habilitado ? "modulos.habilitado" : "modulos.deshabilitado"))}</td>
        <td class="envolver"><span class="estado estado-prueba-${esc(m.prueba)}">${esc(t("modulos.prueba_" + m.prueba))}</span>
          ${m.prueba_mensaje ? `<br><span class="ayuda">${esc(m.prueba_mensaje)}</span>` : ""}
          ${m.probado ? `<br><span class="ayuda">${esc(fechaHora(m.probado))}</span>` : ""}
          ${instalandoDeps.has(m.id) ? `<br><span class="ayuda">${esc(t("paquetes.instalando_dependencias"))}</span>` : ""}</td>
        <td class="num" data-orden="${m.calibracion}" title="${esc(t("modulos.calibracion_ayuda"))}">×${esc(numero(m.calibracion, 3))}</td>
        <td class="num">${numero(m.modelos)}</td>
        <td class="acciones">
          ${faltan && !instalandoDeps.has(m.id) ? botonIcono("dependencias", "descargar", t("paquetes.instalar_dependencias")) : ""}
          ${m.prueba === "probando" ? "" : botonIcono("probar", "probar", t("modulos.probar"))}
          ${botonIcono("habilitar", m.habilitado ? "desactivar" : "activar", t(m.habilitado ? "modulos.deshabilitar" : "modulos.habilitar"), { peligro: m.habilitado })}
          ${m.integrado ? "" : botonIcono("eliminar", "borrar", t("paquetes.eliminar_modulo"), { peligro: true })}
        </td></tr>`;
    }).join("");
    cajaModulos.replaceChildren(html(`<div class="tabla-desplazable"><table class="tabla"><thead><tr>
      <th>${esc(t("modulos.modulo"))}</th><th>${esc(t("modulos.tipos"))}</th><th>${esc(t("admin.estado"))}</th>
      <th>${esc(t("modulos.prueba"))}</th><th class="num">${esc(t("modulos.calibracion"))}</th>
      <th class="num">${esc(t("modulos.modelos"))}</th><th class="acciones"></th></tr></thead><tbody>${filas}</tbody></table></div>`));
    paginar(cajaModulos.querySelector("table"), { clave: "admin-modulos" });
  }

  async function pintarExportadores() {
    const r = await api.get(`/api/admin/exportadores?idioma=${idioma()}`);
    exportadores = r.exportadores;
    v.querySelector("#exportadores-ayuda").textContent = t("exportadores.ayuda", { carpeta: r.carpeta });
    const filas = exportadores.map((x) => `<tr data-id="${esc(x.id)}" class="${x.habilitado && !x.error ? "" : "archivado"}">
        <td><strong>${esc(x.nombre)}</strong>${x.experimental ? ` <span class="etiqueta etiqueta-experimental" title="${esc(t("experimental.ayuda"))}">${esc(t("experimental.etiqueta"))}</span>` : ""}<br><span class="ayuda">${esc(x.id)}${x.version ? ` · v${esc(x.version)}` : ""} · ${esc(t(x.integrado ? "modulos.integrado" : "modulos.instalado"))}${x.sustituye_integrado ? ` · ${esc(t("exportadores.sustituye"))}` : ""}</span>
          ${x.error ? `<br><span class="ayuda texto-peligro">${esc(x.error)}</span>` : ""}
          ${x.faltan?.length ? `<br><span class="ayuda texto-aviso">${esc(t("exportadores.faltan", { paquetes: x.faltan.join(", ") }))}</span>` : ""}
          ${x.instalacion?.estado === "instalando" ? `<br><span class="ayuda">${esc(t("paquetes.instalando_dependencias"))}</span>` : ""}</td>
        <td class="envolver">${esc(x.destinos.map((d) => t("destino." + d)).join(", "))}</td>
        <td>${esc(x.tipos.map((d) => t("tipo." + d)).join(", "))}</td>
        <td>${esc(t(x.habilitado ? "modulos.habilitado" : "modulos.deshabilitado"))}
          ${x.atiende.length ? `<br><span class="ayuda">${esc(t("exportadores.atiende", { destinos: x.atiende.map((d) => t("destino." + d)).join(", ") }))}</span>` : ""}</td>
        <td class="acciones">
          ${x.faltan?.length && x.instalacion?.estado !== "instalando" ? botonIcono("dependencias", "descargar", t("paquetes.instalar_dependencias")) : ""}
          ${botonIcono("habilitar", x.habilitado ? "desactivar" : "activar", t(x.habilitado ? "modulos.deshabilitar" : "modulos.habilitar"), { peligro: x.habilitado })}
          ${x.instalado ? botonIcono("eliminar", "borrar", t("exportadores.eliminar"), { peligro: true }) : ""}
        </td></tr>`).join("");
    cajaExportadores.replaceChildren(html(`<div class="tabla-desplazable"><table class="tabla"><thead><tr>
      <th>${esc(t("exportadores.exportador"))}</th><th>${esc(t("exportadores.destinos"))}</th>
      <th>${esc(t("modulos.tipos"))}</th><th>${esc(t("admin.estado"))}</th><th class="acciones"></th></tr></thead><tbody>${filas}</tbody></table></div>`));
    paginar(cajaExportadores.querySelector("table"), { clave: "admin-exportadores" });
  }

  // Instalación de dependencias con pip: se consulta su estado hasta que termina.
  async function seguirDependencias(m) {
    instalandoDeps.add(m.id);
    await pintarModulos();
    for (;;) {
      await espera(2000);
      const r = await api.get(`/api/admin/modulos/${encodeURIComponent(m.id)}/dependencias`);
      if (r.instalacion?.estado !== "instalando") {
        instalandoDeps.delete(m.id);
        if (r.instalacion?.estado === "correcto") aviso(t("paquetes.dependencias_instaladas", { nombre: m.nombre }));
        else aviso(t("paquetes.dependencias_fallidas", { nombre: m.nombre, salida: (r.instalacion?.salida ?? "").slice(-300) }), "error");
        await pintarModulos();
        return;
      }
    }
  }

  cajaModulos.addEventListener("click", async (ev) => {
    const boton = ev.target.closest("[data-accion]");
    if (!boton) return;
    const m = modulos.find((x) => x.id === boton.closest("tr").dataset.id);
    const ruta = `/api/admin/modulos/${encodeURIComponent(m.id)}`;
    try {
      switch (boton.dataset.accion) {
        case "probar":
          await api.post(`${ruta}/probar`);
          aviso(t("modulos.prueba_encolada", { nombre: m.nombre }));
          break;
        case "habilitar":
          await api.patch(ruta, { habilitado: !m.habilitado });
          aviso(t(m.habilitado ? "modulos.aviso_deshabilitado" : "modulos.aviso_habilitado", { nombre: m.nombre }));
          break;
        case "dependencias": {
          const r = await api.get(`${ruta}/dependencias`);
          const ok = await dialogo({ titulo: t("paquetes.instalar_dependencias"),
            cuerpo: cuerpoDependencias(r, t("paquetes.confirmar_dependencias", { nombre: m.nombre })),
            aceptar: "paquetes.instalar" });
          if (!ok) return;
          await api.post(`${ruta}/dependencias`);
          aviso(t("paquetes.dependencias_en_curso", { nombre: m.nombre }));
          seguirDependencias(m).catch(avisoError);
          return;
        }
        case "eliminar": {
          const ok = await dialogo({ titulo: t("paquetes.eliminar_modulo"), peligro: true, aceptar: "comun.borrar",
            cuerpo: `<p>${esc(t("paquetes.confirmar_eliminar", { nombre: m.nombre }))}</p>
              ${m.modelos ? `<p class="aviso-en-linea">${esc(t("paquetes.modelos_afectados", { n: m.modelos }))}</p>` : ""}` });
          if (!ok) return;
          await api.delete(ruta);
          aviso(t("paquetes.modulo_eliminado", { nombre: m.nombre }));
          break;
        }
        default: return;
      }
      await pintarModulos();
    } catch (e) { avisoError(e); }
  });

  cajaExportadores.addEventListener("click", async (ev) => {
    const boton = ev.target.closest("[data-accion]");
    if (!boton) return;
    const x = exportadores.find((e) => e.id === boton.closest("tr").dataset.id);
    const ruta = `/api/admin/exportadores/${encodeURIComponent(x.id)}`;
    try {
      if (boton.dataset.accion === "habilitar") {
        await api.patch(`${ruta}?idioma=${idioma()}`, { habilitado: !x.habilitado });
        aviso(t(x.habilitado ? "exportadores.aviso_deshabilitado" : "exportadores.aviso_habilitado", { nombre: x.nombre }));
      } else if (boton.dataset.accion === "eliminar") {
        const ok = await dialogo({ titulo: t("exportadores.eliminar"), peligro: true, aceptar: "comun.borrar",
          cuerpo: `<p>${esc(t("exportadores.confirmar_eliminar", { nombre: x.nombre }))}</p>` });
        if (!ok) return;
        await api.delete(ruta);
        aviso(t("exportadores.eliminado", { nombre: x.nombre }));
      } else if (boton.dataset.accion === "dependencias") {
        const r = await api.get(`${ruta}/dependencias`);
        const ok = await dialogo({ titulo: t("paquetes.instalar_dependencias"),
          cuerpo: cuerpoDependencias(r, t("paquetes.confirmar_dependencias_exportador", { nombre: x.nombre })),
          aceptar: "paquetes.instalar" });
        if (!ok) return;
        await api.post(`${ruta}/dependencias`);
        aviso(t("paquetes.dependencias_en_curso", { nombre: x.nombre }));
        await pintarExportadores();
        for (;;) {
          await espera(2000);
          const e = await api.get(`${ruta}/dependencias`);
          if (e.instalacion?.estado !== "instalando") {
            if (e.instalacion?.estado === "correcto") aviso(t("paquetes.dependencias_instaladas", { nombre: x.nombre }));
            else aviso(t("paquetes.dependencias_fallidas", { nombre: x.nombre, salida: (e.instalacion?.salida ?? "").slice(-300) }), "error");
            break;
          }
        }
      } else return;
      await pintarExportadores();
    } catch (e) { avisoError(e); }
  });

  formulario.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const archivo = formulario.archivo.files[0];
    if (!archivo) return;
    const boton = formulario.querySelector("button[type=submit]");
    boton.disabled = true;
    const datos = new FormData();
    datos.append("archivo", archivo);
    datos.append("reemplazar", formulario.reemplazar.checked ? "true" : "false");
    progreso.hidden = false;
    try {
      const r = await api.archivos("/api/admin/paquetes", datos, (f) => {
        progreso.innerHTML = medidor(f, t("paquetes.subiendo"), { aviso: 2, peligro: 2 });
      });
      const nombre = `${r.id} ${r.version}`;
      if (r.tipo === "exportador") aviso(t("paquetes.exportador_instalado", { nombre }));
      else if (r.dependencias_que_faltan.length) {
        aviso(t(r.puede_instalar_dependencias ? "paquetes.faltan_dependencias" : "paquetes.faltan_dependencias_manual",
          { nombre, paquetes: r.dependencias_que_faltan.join(", ") }), "error");
      } else aviso(t("paquetes.modulo_instalado", { nombre }));
      formulario.reset();
      await Promise.all([pintarModulos(), pintarExportadores()]);
    } catch (e) {
      avisoError(e);
    } finally {
      boton.disabled = false;
      progreso.hidden = true;
    }
  });

  // Mientras haya una prueba en marcha se consulta su resultado.
  repetir(cajaModulos, 2000, async () => {
    if (!modulos.some((m) => m.prueba === "probando")) return;
    const antes = new Map(modulos.map((m) => [m.id, m.prueba]));
    await pintarModulos();
    for (const m of modulos) {
      if (antes.get(m.id) === "probando" && m.prueba !== "probando") {
        aviso(t(m.prueba === "correcto" ? (m.habilitado ? "modulos.prueba_correcta_habilitado" : "modulos.prueba_correcta")
          : "modulos.prueba_fallida", { nombre: m.nombre }), m.prueba === "correcto" ? "info" : "error");
      }
    }
  });

  v.cargar = () => Promise.all([pintarModulos(), pintarExportadores()]);
  return v;
}

// --- Servidor: estado y perfil de recursos ------------------------------------------------------

const CAMPOS_PERFIL = ["trabajadores", "max_epocas", "cuota_proyecto_mb", "pruebas_max_entradas"];

export function panelServidor() {
  const v = html(`<div>
    <section class="tarjeta">
      <div class="barra-titulo"><h2 data-i18n="servidor.titulo"></h2><span class="ayuda" id="servidor-hora"></span></div>
      <div class="rejilla-estado" id="estado-servidor"></div>
    </section>
    <section class="tarjeta">
      <h2 data-i18n="servidor.trabajadores"></h2>
      <div id="tabla-trabajadores"></div>
    </section>
    <section class="tarjeta">
      <h2 data-i18n="perfil.recursos"></h2>
      <p class="ayuda" id="perfil-recomendado"></p>
      <form id="f-perfil" class="formulario rejilla-campos">
        <label><span data-i18n="perfil.perfil"></span><select name="perfil">
          <option value="pequeno" data-i18n="perfil.pequeno"></option>
          <option value="medio" data-i18n="perfil.medio"></option>
          <option value="grande" data-i18n="perfil.grande"></option>
          <option value="personalizado" data-i18n="perfil.personalizado"></option></select></label>
        <label><span data-i18n="ajuste.trabajadores"></span><input name="trabajadores" type="number" min="1" max="32" required></label>
        <label><span data-i18n="ajuste.max_epocas"></span><input name="max_epocas" type="number" min="0" max="100000" required>
          <small class="ayuda" data-i18n="ajuste.max_epocas_ayuda"></small></label>
        <label><span data-i18n="ajuste.cuota_proyecto_mb"></span><input name="cuota_proyecto_mb" type="number" min="10" max="1000000" required></label>
        <label><span data-i18n="ajuste.pruebas_max_entradas"></span><input name="pruebas_max_entradas" type="number" min="1" max="200" required></label>
        <div class="botones"><button type="button" class="secundario" id="b-recomendado" data-i18n="perfil.usar_recomendado"></button>
          <button type="submit" data-i18n="comun.guardar"></button></div>
      </form>
    </section></div>`).firstElementChild;

  const caja = v.querySelector("#estado-servidor");
  const formulario = v.querySelector("#f-perfil");
  let ajustes = null;

  function tarjeta(titulo, contenido) {
    return `<div class="dato-estado"><h3>${esc(titulo)}</h3>${contenido}</div>`;
  }

  async function pintarEstado() {
    const e = await api.get("/api/admin/estado");
    const mem = e.memoria.total ? 1 - e.memoria.disponible / e.memoria.total : 0;
    const disco = e.disco.total ? 1 - e.disco.libre / e.disco.total : 0;
    const bd = e.base_datos.motor === "sqlite"
      ? `SQLite · ${esc(tamano(e.base_datos.tamano))}`
      : `${esc(e.base_datos.motor)} · ${esc(e.base_datos.usuario)}@${esc(e.base_datos.servidor)}/${esc(e.base_datos.base)}`;
    const vivos = e.trabajadores_vivos;
    caja.innerHTML = [
      tarjeta(t("servidor.cpu"), e.cpu == null ? `<p>—</p>` : medidor(e.cpu, t("servidor.hilos", { n: e.hilos }))
        + (e.carga ? `<p class="ayuda">${esc(t("servidor.carga", { carga: e.carga.map((x) => numero(x, 2)).join(" · ") }))}</p>` : "")),
      tarjeta(t("servidor.memoria"), medidor(mem, t("servidor.de_total", { usado: tamano(e.memoria.total - e.memoria.disponible), total: tamano(e.memoria.total) }))),
      tarjeta(t("servidor.disco"), medidor(disco, t("servidor.libre", { libre: tamano(e.disco.libre), total: tamano(e.disco.total) }))),
      tarjeta(t("servidor.cola"), `<p class="cifra">${numero(e.cola.en_marcha)} <small>${esc(t("servidor.en_marcha"))}</small> · ${numero(e.cola.en_cola)} <small>${esc(t("servidor.en_cola"))}</small>${e.cola.pausados ? ` · ${numero(e.cola.pausados)} <small>${esc(t("servidor.pausados"))}</small>` : ""}</p>`),
      tarjeta(t("servidor.trabajadores"), `<p class="cifra ${vivos < e.trabajadores_configurados ? "texto-peligro" : ""}">${numero(vivos)} / ${numero(e.trabajadores_configurados)}</p>
        <p class="ayuda">${esc(t(vivos ? "servidor.trabajadores_ayuda" : "servidor.sin_trabajadores"))}</p>`),
      tarjeta(t("servidor.sistema"), `<p>EntrenaModelosML ${esc(e.version)} · Python ${esc(e.python)}</p>
        <p class="ayuda">${esc(e.sistema)}${e.gpu ? ` · ${esc(e.gpu)}` : ` · ${esc(t("servidor.sin_gpu"))}`}</p>
        <p class="ayuda">${bd}</p>
        ${e.encendido_segundos ? `<p class="ayuda">${esc(e.encendido_segundos < 86400 ? t("servidor.encendido_horas", { horas: numero(e.encendido_segundos / 3600) }) : t("servidor.encendido", { dias: numero(e.encendido_segundos / 86400, 1) }))}</p>` : ""}`),
    ].join("");
    v.querySelector("#servidor-hora").textContent = t("servidor.actualizado", { hora: new Date().toLocaleTimeString(idioma()) });
    const filas = e.trabajadores.map((w) => `<tr><td>${esc(w.nombre)}</td><td data-orden="${esc(w.desde)}">${esc(fechaHora(w.desde))}</td>
      <td data-orden="${esc(w.latido)}">${esc(fechaHora(w.latido))}</td><td>${w.trabajo ? `#${esc(w.trabajo)}` : esc(t("servidor.libre_trabajo"))}</td></tr>`).join("");
    const conFoco = [...v.querySelectorAll("#tabla-trabajadores th")].findIndex((th) => th.contains(document.activeElement));
    v.querySelector("#tabla-trabajadores").replaceChildren(e.trabajadores.length ? html(`<div class="tabla-desplazable"><table class="tabla"><thead><tr>
      <th>${esc(t("servidor.trabajador"))}</th><th>${esc(t("servidor.desde"))}</th><th>${esc(t("servidor.ultimo_latido"))}</th>
      <th>${esc(t("servidor.trabajo"))}</th></tr></thead><tbody>${filas}</tbody></table></div>`)
      : html(`<p class="vacio">${esc(t("servidor.sin_trabajadores"))}</p>`));
    // La tabla se repinta cada 5 segundos: que no quite el foco del título que se acaba de pulsar.
    if (e.trabajadores.length) {
      ordenar(v.querySelector("#tabla-trabajadores table"), { clave: "admin-trabajadores" });
      if (conFoco >= 0) v.querySelectorAll("#tabla-trabajadores th")[conFoco]?.querySelector("button")?.focus();
    }
  }

  function rellenar(valores) {
    for (const c of ["perfil", ...CAMPOS_PERFIL]) if (valores[c] !== undefined && valores[c] !== "") formulario[c].value = valores[c];
  }

  async function pintarAjustes() {
    ajustes = await api.get("/api/admin/ajustes");
    const r = ajustes.recomendacion;
    v.querySelector("#perfil-recomendado").textContent = t("perfil.recomendado", { perfil: t("perfil." + r.perfil), trabajadores: r.trabajadores });
    rellenar({ ...ajustes.valores, perfil: ajustes.valores.perfil || "personalizado" });
  }

  formulario.perfil.addEventListener("change", () => {
    const p = ajustes?.perfiles[formulario.perfil.value];
    if (p) rellenar(p);
  });
  for (const c of CAMPOS_PERFIL) formulario[c].addEventListener("input", () => {
    const p = ajustes?.perfiles[formulario.perfil.value];
    if (p && c in p && Number(formulario[c].value) !== p[c]) formulario.perfil.value = "personalizado";
  });
  v.querySelector("#b-recomendado").addEventListener("click", () => {
    const r = ajustes.recomendacion;
    rellenar({ ...r, perfil: r.perfil });
  });
  formulario.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const cambios = { perfil: formulario.perfil.value };
    for (const c of CAMPOS_PERFIL) cambios[c] = Number(formulario[c].value);
    try {
      const r = await api.patch("/api/admin/ajustes", cambios);
      aviso(t("ajustes.guardados"));
      if (r.reiniciar.length) aviso(t("ajustes.reiniciar"), "aviso");
      await Promise.all([pintarAjustes(), pintarEstado()]);
    } catch (e) { avisoError(e); }
  });

  repetir(caja, 5000, pintarEstado);
  v.cargar = () => Promise.all([pintarEstado(), pintarAjustes()]);
  return v;
}

// --- Caducidad de proyectos ---------------------------------------------------------------------

export function panelCaducidad() {
  const v = html(`<div><section class="tarjeta">
      <h2 data-i18n="caducidad.titulo"></h2>
      <p class="ayuda" data-i18n="caducidad.ayuda"></p>
      <form id="f-caducidad" class="formulario rejilla-campos">
        <label><span data-i18n="caducidad.archivar_dias"></span><input name="caducidad_archivar_dias" type="number" min="0" max="3650" required>
          <small class="ayuda" data-i18n="caducidad.cero_desactiva"></small></label>
        <label><span data-i18n="caducidad.borrar_dias"></span><input name="caducidad_borrar_dias" type="number" min="0" max="3650" required>
          <small class="ayuda" data-i18n="caducidad.cero_desactiva"></small></label>
        <div class="botones"><button type="button" class="secundario" id="b-vista" data-i18n="caducidad.ver_afectados"></button>
          <button type="submit" data-i18n="comun.guardar"></button></div>
      </form>
      <p class="ayuda" id="caducidad-estado"></p>
    </section>
    <section class="tarjeta" id="caducidad-vista" hidden>
      <div class="barra-titulo"><h2 data-i18n="caducidad.afectados"></h2>
        <button type="button" class="peligro" id="b-aplicar" data-i18n="caducidad.aplicar_ahora"></button></div>
      <div id="caducidad-listas"></div>
    </section></div>`).firstElementChild;

  const formulario = v.querySelector("#f-caducidad");
  const vista = v.querySelector("#caducidad-vista");
  const valores = () => ({ caducidad_archivar_dias: Number(formulario.caducidad_archivar_dias.value),
    caducidad_borrar_dias: Number(formulario.caducidad_borrar_dias.value) });

  function lista(proyectos, titulo, campoFecha) {
    if (!proyectos.length) return `<h3>${esc(titulo)}</h3><p class="vacio">${esc(t("caducidad.ninguno"))}</p>`;
    return `<h3>${esc(titulo)} (${numero(proyectos.length)})</h3><div class="tabla-desplazable"><table class="tabla" data-lista="${esc(campoFecha)}"><thead><tr>
      <th>${esc(t("campo.nombre_proyecto"))}</th><th>${esc(t("admin.grupo"))}</th><th>${esc(t(campoFecha === "archivado_el" ? "caducidad.archivado_el" : "panel.ultimo_acceso"))}</th></tr></thead><tbody>
      ${proyectos.map((p) => `<tr><td><a href="#/proyecto/${p.id}">${esc(p.nombre)}</a></td><td>${esc(p.grupo)}</td>
        <td data-orden="${esc(p[campoFecha] ?? (campoFecha === "archivado_el" ? "" : p.creado))}">${esc(p[campoFecha] ? fechaHora(p[campoFecha]) : (campoFecha === "archivado_el" ? "—" : t("caducidad.nunca_desde", { fecha: fechaHora(p.creado) })))}</td></tr>`).join("")}
      </tbody></table></div>`;
  }

  async function verAfectados() {
    const d = valores();
    const r = await api.get(`/api/admin/caducidad?archivar_dias=${d.caducidad_archivar_dias}&borrar_dias=${d.caducidad_borrar_dias}`);
    vista.hidden = false;
    v.querySelector("#caducidad-listas").innerHTML = lista(r.archivar, t("caducidad.se_archivaran"), "ultimo_acceso")
      + lista(r.borrar, t("caducidad.se_borraran"), "archivado_el");
    for (const tabla of v.querySelectorAll("#caducidad-listas table")) ordenar(tabla, { clave: `admin-caducidad-${tabla.dataset.lista}` });
    return r;
  }

  async function cargar() {
    const a = await api.get("/api/admin/ajustes");
    formulario.caducidad_archivar_dias.value = a.valores.caducidad_archivar_dias;
    formulario.caducidad_borrar_dias.value = a.valores.caducidad_borrar_dias;
    pintarEstado(a.valores);
  }

  function pintarEstado(x) {
    v.querySelector("#caducidad-estado").textContent = !x.caducidad_archivar_dias && !x.caducidad_borrar_dias
      ? t("caducidad.desactivada") : t("caducidad.activa");
  }

  v.querySelector("#b-vista").addEventListener("click", () => verAfectados().catch(avisoError));
  formulario.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    try {
      const d = valores();
      const r = await api.patch("/api/admin/ajustes", d);
      pintarEstado(r.valores);
      aviso(t("caducidad.guardada"));
      await verAfectados();
    } catch (e) { avisoError(e); }
  });
  v.querySelector("#b-aplicar").addEventListener("click", async () => {
    try {
      const a = await api.get("/api/admin/caducidad");
      if (!a.archivar.length && !a.borrar.length) return aviso(t("caducidad.nada_que_hacer"));
      const ok = await dialogo({ titulo: t("caducidad.aplicar_ahora"), peligro: a.borrar.length > 0, aceptar: "caducidad.aplicar",
        cuerpo: `<p>${esc(t("caducidad.confirmar", { archivar: a.archivar.length, borrar: a.borrar.length }))}</p>` });
      if (!ok) return;
      const r = await api.post("/api/admin/caducidad/aplicar");
      aviso(t("caducidad.aplicada", { archivados: r.archivados.length, borrados: r.borrados.length }));
      await verAfectados();
    } catch (e) { avisoError(e); }
  });

  v.cargar = cargar;
  return v;
}

// --- Copias de seguridad ------------------------------------------------------------------------

export function panelCopias() {
  const v = html(`<div><section class="tarjeta">
      <div class="barra-titulo"><h2 data-i18n="copias.titulo"></h2>
        <button type="button" id="b-copia" data-i18n="copias.crear"></button></div>
      <p class="ayuda" data-i18n="copias.ayuda"></p>
      <div class="caja-progreso" id="progreso-copia" hidden></div>
      <div id="tabla-copias"></div>
      <p class="ayuda" id="copias-carpeta"></p>
    </section>
    <section class="tarjeta">
      <h2 data-i18n="copias.automaticas"></h2>
      <form id="f-copias" class="formulario rejilla-campos">
        <label class="casilla"><input type="checkbox" name="copias_diarias"><span data-i18n="copias.diarias"></span></label>
        <label><span data-i18n="copias.hora"></span><input name="copias_hora" type="number" min="0" max="23" required></label>
        <label><span data-i18n="copias.conservar"></span><input name="copias_conservar" type="number" min="1" max="365" required></label>
        <div class="botones"><button type="submit" data-i18n="comun.guardar"></button></div>
      </form>
    </section>
    <section class="tarjeta">
      <h2 data-i18n="copias.restaurar"></h2>
      <p class="ayuda" data-i18n="copias.restaurar_ayuda"></p>
      <pre class="bloque-codigo">entrenamodelosml copia restaurar copia-AAAAMMDD-HHMMSS.zip</pre>
    </section></div>`).firstElementChild;

  const caja = v.querySelector("#tabla-copias");
  const boton = v.querySelector("#b-copia");
  const progreso = v.querySelector("#progreso-copia");
  const formulario = v.querySelector("#f-copias");

  async function pintar() {
    const r = await api.get("/api/admin/copias");
    v.querySelector("#copias-carpeta").textContent = t("copias.carpeta", { carpeta: r.carpeta });
    boton.disabled = r.en_curso;
    const filas = r.copias.map((c) => `<tr data-nombre="${esc(c.nombre)}"><td>${esc(c.nombre)}</td>
      <td data-orden="${esc(c.fecha)}">${esc(fechaHora(new Date(c.fecha).toISOString().slice(0, 19)))}</td><td class="num" data-orden="${c.tamano}">${esc(tamano(c.tamano))}</td>
      <td class="acciones">${c.en_curso ? esc(t("copias.en_curso")) : `
        ${enlaceIcono(`/api/admin/copias/${encodeURIComponent(c.nombre)}`, "descargar", t("copias.descargar"))}
        ${botonIcono("borrar", "borrar", t("copias.borrar"), { peligro: true })}`}</td></tr>`).join("");
    caja.replaceChildren(r.copias.length ? html(`<div class="tabla-desplazable"><table class="tabla"><thead><tr>
      <th>${esc(t("copias.copia"))}</th><th>${esc(t("copias.fecha"))}</th><th class="num">${esc(t("recursos.espacio"))}</th><th class="acciones"></th>
      </tr></thead><tbody>${filas}</tbody></table></div>`) : html(`<p class="vacio">${esc(t("copias.ninguna"))}</p>`));
    if (r.copias.length) paginar(caja.querySelector("table"), { clave: "admin-copias" });
  }

  caja.addEventListener("click", async (ev) => {
    const b = ev.target.closest("[data-accion=borrar]");
    if (!b) return;
    const nombre = b.closest("tr").dataset.nombre;
    const ok = await dialogo({ titulo: t("copias.borrar"), peligro: true, aceptar: "comun.borrar",
      cuerpo: `<p>${esc(t("copias.confirmar_borrar", { nombre }))}</p>` });
    if (!ok) return;
    try {
      await api.delete(`/api/admin/copias/${encodeURIComponent(nombre)}`);
      aviso(t("copias.borrada", { nombre }));
      await pintar();
    } catch (e) { avisoError(e); }
  });

  boton.addEventListener("click", async () => {
    boton.disabled = true;
    try {
      const { tarea } = await api.post("/api/admin/copias");
      aviso(t("copias.empezada"));
      const r = await seguirTarea(tarea, progreso);
      if (r.estado === "correcto") aviso(t("copias.creada", { nombre: r.resultado.nombre, tamano: tamano(r.resultado.tamano) }));
      else aviso(t("copias.fallida", { error: r.error }), "error");
    } catch (e) { avisoError(e); }
    await pintar().catch(avisoError);
  });

  formulario.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    try {
      await api.patch("/api/admin/ajustes", { copias_diarias: formulario.copias_diarias.checked,
        copias_hora: Number(formulario.copias_hora.value), copias_conservar: Number(formulario.copias_conservar.value) });
      aviso(t("ajustes.guardados"));
    } catch (e) { avisoError(e); }
  });

  v.cargar = async () => {
    const a = await api.get("/api/admin/ajustes");
    formulario.copias_diarias.checked = a.valores.copias_diarias;
    formulario.copias_hora.value = a.valores.copias_hora;
    formulario.copias_conservar.value = a.valores.copias_conservar;
    await pintar();
  };
  return v;
}

// --- Base de datos: migrar de SQLite a MySQL/MariaDB --------------------------------------------

export function panelBaseDatos() {
  const v = html(`<div><section class="tarjeta">
      <h2 data-i18n="bd.titulo"></h2>
      <p id="bd-actual"></p>
    </section>
    <section class="tarjeta" id="bd-migrar" hidden>
      <h2 data-i18n="bd.migrar"></h2>
      <p class="ayuda" data-i18n="bd.migrar_ayuda"></p>
      <form id="f-bd" class="formulario rejilla-campos">
        <label><span data-i18n="bd.servidor"></span><input name="servidor" value="localhost" required pattern="[A-Za-z0-9.\\-_:]+"></label>
        <label><span data-i18n="bd.puerto"></span><input name="puerto" type="number" value="3306" min="1" max="65535" required></label>
        <label><span data-i18n="bd.base"></span><input name="base" value="entrenamodelosml" required pattern="[A-Za-z0-9_\\-$]+"></label>
        <label><span data-i18n="bd.usuario"></span><input name="usuario" required autocomplete="off"></label>
        <label><span data-i18n="bd.clave"></span><input name="clave" type="password" autocomplete="new-password"></label>
        <label><span data-i18n="bd.prefijo"></span><input name="prefijo" maxlength="20" pattern="[a-z][a-z0-9_]*" placeholder="ml_" autocomplete="off" spellcheck="false"></label>
        <p class="ayuda" data-i18n="bd.prefijo_ayuda"></p>
        <div class="botones"><button type="button" class="secundario" id="b-probar-bd" data-i18n="bd.probar"></button>
          <button type="submit" id="b-migrar" data-i18n="bd.migrar_boton"></button></div>
      </form>
      <div class="caja-progreso" id="progreso-bd" hidden></div>
      <div id="bd-resultado" hidden>
        <p data-i18n="bd.terminada"></p>
        <pre class="bloque-codigo" id="bd-linea"></pre>
        <p class="ayuda" data-i18n="bd.terminada_ayuda"></p>
      </div>
    </section></div>`).firstElementChild;

  const formulario = v.querySelector("#f-bd");
  const datos = () => ({ servidor: formulario.servidor.value.trim(), puerto: Number(formulario.puerto.value),
    base: formulario.base.value.trim(), usuario: formulario.usuario.value.trim(), clave: formulario.clave.value,
    prefijo: formulario.prefijo.value.trim() });

  v.querySelector("#b-probar-bd").addEventListener("click", async () => {
    if (!formulario.reportValidity()) return;
    try {
      const r = await api.post("/api/admin/bd/probar", datos());
      aviso(t(r.vacia ? "bd.conexion_ok" : "bd.conexion_no_vacia", { version: r.version }), r.vacia ? "info" : "error");
    } catch (e) { avisoError(e); }
  });

  formulario.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const ok = await dialogo({ titulo: t("bd.migrar"), aceptar: "bd.migrar_boton",
      cuerpo: `<p>${esc(t("bd.confirmar"))}</p>` });
    if (!ok) return;
    const boton = v.querySelector("#b-migrar");
    boton.disabled = true;
    try {
      const { tarea } = await api.post("/api/admin/bd/migrar", datos());
      const r = await seguirTarea(tarea, v.querySelector("#progreso-bd"));
      if (r.estado === "correcto") {
        aviso(t("bd.migrada", { filas: r.resultado.total }));
        v.querySelector("#bd-linea").textContent = `[base_datos]\n${r.resultado.linea}`;
        v.querySelector("#bd-resultado").hidden = false;
      } else aviso(t("bd.fallida", { error: r.error }), "error");
    } catch (e) { avisoError(e); } finally { boton.disabled = false; }
  });

  v.cargar = async () => {
    const b = await api.get("/api/admin/bd");
    v.querySelector("#bd-actual").textContent = b.motor === "sqlite"
      ? t("bd.actual_sqlite", { archivo: b.archivo, tamano: tamano(b.tamano) })
      : t("bd.actual_mysql", { motor: b.motor, usuario: b.usuario, servidor: b.servidor, base: b.base });
    if (b.prefijo) v.querySelector("#bd-actual").textContent += " " + t("bd.actual_prefijo", { prefijo: b.prefijo });
    v.querySelector("#bd-migrar").hidden = b.motor !== "sqlite";
  };
  return v;
}
