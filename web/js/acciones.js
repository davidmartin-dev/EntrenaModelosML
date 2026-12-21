// Acciones sobre proyectos compartidas por las vistas del docente, de administración y del editor.
import { api } from "./api.js";
import { t } from "./i18n.js";
import { aviso, avisoError, dialogo, esc } from "./ui.js";

// Pide el nombre nuevo y renombra el proyecto. Devuelve el proyecto actualizado o null.
export async function renombrarProyecto(p) {
  const d = await dialogo({ titulo: t("docente.renombrar_proyecto", { nombre: p.nombre }), cuerpo: `
    <div class="formulario">
      <label><span>${esc(t("campo.nombre_proyecto"))}</span><input name="nombre" required minlength="2" maxlength="80" value="${esc(p.nombre)}"></label>
      <p class="ayuda">${esc(t("docente.renombrar_ayuda"))}</p>
    </div>` });
  const nombre = d?.nombre?.trim();
  if (!nombre || nombre === p.nombre) return null;
  try {
    const nuevo = await api.patch(`/api/proyectos/${p.id}`, { nombre });
    aviso(t("docente.proyecto_renombrado", { antes: p.nombre, nombre: nuevo.nombre }));
    return nuevo;
  } catch (e) {
    avisoError(e);
    return null;
  }
}
