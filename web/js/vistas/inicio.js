// Vistas sin sesión: instalación inicial, entrada del alumnado y acceso de docentes.
import { api } from "../api.js";
import { estado, mostrar, recargarSesion } from "../app.js";
import { t } from "../i18n.js";
import { alEnviar, esc, html } from "../ui.js";

const OPCIONES_TIPO = `
  <option value="texto" data-i18n="tipo.texto">Textos</option>
  <option value="imagen" data-i18n="tipo.imagen">Imágenes</option>
  <option value="audio" data-i18n="tipo.audio">Sonidos</option>
  <option value="numeros" data-i18n="tipo.numeros">Números (sensores)</option>`;

async function entrar() {
  await recargarSesion();
  location.hash = estado.sesion.tipo === "proyecto" ? "#/proyecto" : "#/docente";
  mostrar();
}

export function vistaInstalacion() {
  const v = html(`
    <section class="tarjeta estrecha">
      <h1 data-i18n="instalacion.titulo"></h1>
      <p data-i18n="instalacion.explicacion"></p>
      <form id="f-instalacion" class="formulario">
        <label><span data-i18n="campo.usuario"></span>
          <input name="usuario" required minlength="3" pattern="[A-Za-z0-9._\\-]+" autocomplete="username"></label>
        <label><span data-i18n="campo.nombre"></span>
          <input name="nombre" autocomplete="name"></label>
        <label><span data-i18n="campo.clave_nueva"></span>
          <input name="clave" type="password" required minlength="8" autocomplete="new-password"></label>
        <button type="submit" data-i18n="instalacion.crear"></button>
      </form>
    </section>`);
  alEnviar(v.querySelector("#f-instalacion"), async (d) => {
    await api.post("/api/instalacion/admin", d);
    estado.servidor.instalado = true;
    await entrar();
  });
  return v;
}

export function vistaInicio() {
  const v = html(`
    <h1 class="titulo-portada" data-i18n="inicio.titulo"></h1>
    <p class="subtitulo" data-i18n="inicio.subtitulo"></p>
    <div class="rejilla-2">
      <section class="tarjeta">
        <h2 data-i18n="inicio.entrar_proyecto"></h2>
        <form id="f-entrar" class="formulario">
          <label><span data-i18n="campo.nombre_proyecto"></span>
            <input name="nombre" required autocomplete="off"></label>
          <label><span data-i18n="campo.clave"></span>
            <input name="clave" type="password" required autocomplete="current-password"></label>
          <button type="submit" data-i18n="inicio.entrar"></button>
        </form>
      </section>
      <section class="tarjeta" id="tarjeta-alta">
        <h2 data-i18n="inicio.crear_proyecto"></h2>
        <form id="f-alta" class="formulario">
          <label><span data-i18n="campo.codigo_grupo"></span>
            <input name="codigo_grupo" required minlength="4" maxlength="16" autocomplete="off"
                   class="mayusculas" data-i18n-placeholder="campo.codigo_grupo_ejemplo"></label>
          <label><span data-i18n="campo.nombre_proyecto"></span>
            <input name="nombre" required minlength="2" maxlength="80" autocomplete="off"></label>
          <label><span data-i18n="campo.tipo"></span>
            <select name="tipo">${OPCIONES_TIPO}</select></label>
          <label><span data-i18n="campo.clave_proyecto"></span>
            <input name="clave" type="password" required minlength="8" autocomplete="new-password"></label>
          <button type="submit" data-i18n="inicio.crear"></button>
        </form>
      </section>
    </div>
    <p class="centrado"><a href="#/docentes" data-i18n="inicio.acceso_docentes"></a></p>`);
  if (!estado.servidor.alta_alumnado) v.querySelector("#tarjeta-alta").remove();
  alEnviar(v.querySelector("#f-entrar"), async (d) => {
    await api.post("/api/sesion/proyecto", d);
    await entrar();
  });
  const alta = v.querySelector("#f-alta");
  if (alta) {
    alEnviar(alta, async (d) => {
      await api.post("/api/proyectos/alta", d);
      await entrar();
    });
  }
  return v;
}

// Aviso de que en GitHub hay una versión posterior a la instalada (lo comprueba el servidor una vez al día).
function avisoVersion(nueva) {
  if (!nueva) return "";
  return `<p class="aviso-en-linea estrecha" id="aviso-version">${esc(t("acceso.version_nueva", { version: nueva.version, instalada: estado.servidor.version }))}
    <a href="${esc(nueva.url)}" target="_blank" rel="noopener noreferrer">${esc(t("acceso.version_nueva_enlace"))}</a></p>`;
}

export function vistaAccesoDocente() {
  const v = html(`
    ${avisoVersion(estado.servidor.version_nueva)}
    <section class="tarjeta estrecha">
      <h1 data-i18n="acceso.titulo"></h1>
      <form id="f-docente" class="formulario">
        <label><span data-i18n="campo.usuario"></span>
          <input name="usuario" required autocomplete="username"></label>
        <label><span data-i18n="campo.clave"></span>
          <input name="clave" type="password" required autocomplete="current-password"></label>
        <button type="submit" data-i18n="inicio.entrar"></button>
      </form>
      <p><a href="#/" data-i18n="acceso.volver"></a></p>
    </section>`);
  alEnviar(v.querySelector("#f-docente"), async (d) => {
    await api.post("/api/sesion/usuario", d);
    await entrar();
  });
  return v;
}

export { OPCIONES_TIPO };
