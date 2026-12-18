import type { NextFunction, Request, RequestHandler, Response } from "express";
import { sesionDe } from "./acceso";
import { responder } from "./errores";
import type { Usuario } from "./sesiones";

/* REGLAS DE PERFIL EN EL SERVIDOR. Son las de la aplicación (js/permisos.js): perfiles, alcance y
   acciones. Aquí se imponen; la pantalla sólo las refleja. Una prueba las compara una por una con las de
   la aplicación, para que no se separen: si cambia una regla, cambia en los dos lados.

   El alcance dice qué registros toca cada quien: el cabo, los suyos; el coordinador, todo lo de su
   institución; el directivo, todo si es de la Secretaría y sólo lo de su institución si es de otra; la
   Administración global, todo. Un perfil que no existe no recibe nada. */

export type Alcance = "propios" | "institucion" | "todos" | "ninguno";

export interface Capacidades {
  etiqueta: string;
  alcance: Alcance;
  /** Lo que consulta, cuando es más de lo que puede modificar. */
  consulta?: "todos";
  registrar: boolean;
  editar: boolean;
  eliminar: boolean;
  eliminarJornadaVacia: boolean;
  relevar: boolean;
  catalogos: boolean;
  usuarios: boolean;
  galeria: boolean;
}

export const SEDEMA = "o-sedema";

export const PERFILES: Readonly<Record<string, Capacidades>> = {
  CABO: { etiqueta: "Cabo", alcance: "propios", registrar: true, editar: true, eliminar: true, eliminarJornadaVacia: true, relevar: false, catalogos: false, usuarios: false, galeria: true },
  COORDINADOR: { etiqueta: "Coordinación", alcance: "institucion", registrar: true, editar: true, eliminar: true, eliminarJornadaVacia: true, relevar: true, catalogos: false, usuarios: false, galeria: true },
  DIRECTIVO: { etiqueta: "Dirección", alcance: "todos", registrar: false, editar: false, eliminar: false, eliminarJornadaVacia: false, relevar: false, catalogos: false, usuarios: false, galeria: true },
  ADMIN: { etiqueta: "Administración global", alcance: "todos", registrar: false, editar: true, eliminar: true, eliminarJornadaVacia: true, relevar: false, catalogos: true, usuarios: true, galeria: true },
};

export const SIN_PERMISOS: Capacidades = {
  etiqueta: "Perfil no reconocido", alcance: "ninguno", registrar: false, editar: false, eliminar: false, eliminarJornadaVacia: false,
  relevar: false, catalogos: false, usuarios: false, galeria: false,
};

/** Lo que de la cuenta deciden las reglas. */
export type Cuenta = Pick<Usuario, "id" | "perfil" | "organizacion_id">;

/** De quien capturó o tuvo a su cargo un registro: su institución. */
export interface Autor {
  organizacion_id: string;
}
export type Autores = ReadonlyMap<string, Autor>;

/** Un árbol o una jornada: los campos con que se decide. */
export interface Objeto {
  cabo_id?: string | null;
  relevo_id?: string | null;
  relevos?: { cabo_id?: string | null }[] | null;
  cabos_apoyo?: { cabo_id?: string | null; hasta?: string | null }[] | null;
  organizacion_id?: string | null;
  estatus?: string | null;
  sustituido_por_id?: string | null;
}

export function capacidadesDe(u: Pick<Usuario, "perfil" | "organizacion_id">): Capacidades {
  const p = Object.hasOwn(PERFILES, u.perfil) ? PERFILES[u.perfil] : undefined;
  if (!p) return SIN_PERMISOS;
  // La Coordinación de la Secretaría consulta lo de todas las instituciones; modifica sólo lo de la suya
  if (u.perfil === "COORDINADOR" && u.organizacion_id === SEDEMA) return { ...p, consulta: "todos" };
  return u.perfil === "DIRECTIVO" && u.organizacion_id !== SEDEMA ? { ...p, alcance: "institucion" } : p;
}

/** Quién responde de un registro: en un árbol, el cabo que lo capturó; en una jornada, su titular, los
 *  cabos que la recibieron en relevo, aunque después la hayan devuelto, y sus cabos de apoyo, también los que
 *  ya terminaron o se quitaron. */
export function personasDe(x: Objeto): string[] {
  return [x.cabo_id, x.relevo_id, ...(x.relevos ?? []).map((r) => r.cabo_id), ...(x.cabos_apoyo ?? []).map((a) => a.cabo_id)]
    .filter((id): id is string => Boolean(id));
}

/** Un cabo de apoyo vigente de la jornada: no ha terminado su parte ni lo quitaron. */
export const apoyoVigente = (x: Objeto, id: string): boolean => (x.cabos_apoyo ?? []).some((a) => a.cabo_id === id && !a.hasta);

/** Estuvo en la jornada como cabo de apoyo sin ser su titular: la ve con todos sus árboles, pero no cambia sus datos,
 *  no la cierra ni la elimina, aunque también haya estado en un relevo. */
const soloDeApoyo = (x: Objeto, id: string): boolean => (x.cabos_apoyo ?? []).some((a) => a.cabo_id === id) && x.cabo_id !== id;

/** Es compartida: tiene o tuvo cabos de apoyo. */
export const compartida = (x: Objeto): boolean => (x.cabos_apoyo ?? []).length > 0;

export function alcanza(u: Cuenta, x: Objeto, autores: Autores): boolean {
  const alcance = capacidadesDe(u).alcance;
  if (alcance === "ninguno") return false;
  if (alcance === "todos") return true;
  const personas = personasDe(x);
  // De la institución: la jornada dice la suya; el árbol, la de quien lo capturó (en uno de una carga masiva, quien
  // responde de él cuenta con la institución de su jornada: autoresDeCarga)
  if (alcance === "institucion") {
    if (x.organizacion_id) return x.organizacion_id === u.organizacion_id;
    return personas.some((id) => autores.get(id)?.organizacion_id === u.organizacion_id);
  }
  return personas.includes(u.id);
}

/** Lo que se consulta: el alcance, salvo para quien consulta más de lo que modifica. */
export const ve = (u: Cuenta, x: Objeto, autores: Autores): boolean => capacidadesDe(u).consulta === "todos" || alcanza(u, x, autores);

/** Un árbol de una carga masiva es de la institución de su jornada, no de la de quien subió el archivo (D360):
 *  quien responde de él cuenta con esa institución. Es lo que hace `institucionDeCarga` en la aplicación. */
export const autoresDeCarga = (x: Objeto, organizacion_id: string): Autores =>
  new Map(personasDe(x).map((id) => [id, { organizacion_id }]));

/** Qué árboles se ven: los de su alcance y, en una jornada donde estuvo de relevo o de apoyo sin ser su
 *  titular, todos los de esa jornada. */
export function veArbol(u: Cuenta, arbol: Objeto, jornada: Objeto | null, autores: Autores): boolean {
  if (ve(u, arbol, autores)) return true;
  return !!jornada && jornada.cabo_id !== u.id && personasDe(jornada).includes(u.id) && alcanza(u, jornada, autores);
}

type Regla = (p: Capacidades, u: Cuenta, x: Objeto, autores: Autores) => boolean;

// Lo que exige cada acción. El texto completa «No tiene permiso para …», como en la aplicación
export const ACCIONES = {
  "registro.crear": { texto: "registrar árboles", regla: (p) => p.registrar },
  "registro.editar": { texto: "editar este registro", regla: (p, u, x, a) => p.editar && alcanza(u, x, a) },
  "registro.eliminar": { texto: "eliminar este registro", regla: (p, u, x, a) => p.eliminar && alcanza(u, x, a) },
  "registro.restaurar": { texto: "restaurar este registro", regla: (p, u, x, a) => p.eliminar && alcanza(u, x, a) },
  // Sustituir un árbol perdido: quien registra, sobre un árbol activo de su alcance que no tenga ya sustituto
  "registro.sustituir": { texto: "sustituir este árbol", regla: (p, u, x, a) => p.registrar && x.estatus === "activo" && !x.sustituido_por_id && alcanza(u, x, a) },
  "registro.mover": { texto: "mover este registro de jornada", regla: (p, u, x, a) => p.editar && alcanza(u, x, a) },
  "jornada.crear": { texto: "iniciar jornadas", regla: (p) => p.registrar },
  "jornada.editar": { texto: "modificar esta jornada", regla: (p, u, x, a) => p.editar && alcanza(u, x, a) && !soloDeApoyo(x, u.id) },
  // Eliminar, sólo vacía; una compartida, además, sin cabos de apoyo vigentes: pueden tener árboles sin enviar
  "jornada.eliminar": { texto: "eliminar esta jornada", regla: (p, u, x, a) => p.eliminarJornadaVacia && alcanza(u, x, a) && !soloDeApoyo(x, u.id) && !(x.cabos_apoyo ?? []).some((c) => !c.hasta) },
  // Registrar en una jornada abierta: quien la tiene a su cargo, el titular o el cabo del relevo, y sus cabos de apoyo vigentes
  "jornada.registrar": { texto: "registrar en esta jornada", regla: (p, u, x) => p.registrar && x.estatus === "abierta" && ((x.relevo_id || x.cabo_id) === u.id || apoyoVigente(x, u.id)) },
  // Relevo: la coordinación pasa una jornada abierta a otro cabo de la institución de la jornada; una compartida no
  "jornada.relevo": { texto: "pasar esta jornada a otro cabo", regla: (p, u, x, a) => p.relevar && x.estatus === "abierta" && !compartida(x) && alcanza(u, x, a) },
  // Jornada compartida: la Coordinación que la abrió marca a sus cabos de apoyo
  "jornada.compartir": { texto: "elegir los cabos de apoyo de esta jornada", regla: (p, u, x) => p.relevar && x.estatus === "abierta" && x.cabo_id === u.id },
  // «Terminar mi parte»: el cabo de apoyo vigente. También con la jornada ya cerrada: si el cierre llegó primero, el
  // cabo no se queda vigente en una jornada cerrada
  "jornada.terminar": { texto: "terminar su parte en esta jornada", regla: (p, u, x) => p.registrar && apoyoVigente(x, u.id) },
  "catalogo.administrar": { texto: "administrar los catálogos", regla: (p) => p.catalogos },
  "usuario.administrar": { texto: "administrar las cuentas", regla: (p) => p.usuarios },
  "carga.masiva": { texto: "cargar árboles en bloque", regla: (p) => p.usuarios && p.catalogos },
  "galeria.descargar": { texto: "descargar las fotografías", regla: (p) => p.galeria },
  // La bandeja de posibles duplicados entre instituciones la atiende la Administración global
  "duplicado.revisar": { texto: "revisar los posibles duplicados", regla: (p) => p.usuarios && p.catalogos },
} satisfies Record<string, { texto: string; regla: Regla }>;

/* LO QUE SÓLO EXISTE EN EL SERVIDOR mientras la aplicación no tiene su pantalla. Hoy, nada: cuando algo
   llega a la aplicación, su acción pasa a ACCIONES, en los dos lados. */
export const ACCIONES_DEL_SERVIDOR = {} satisfies Record<string, { texto: string; regla: Regla }>;

export type Accion = keyof typeof ACCIONES | keyof typeof ACCIONES_DEL_SERVIDOR;
const TODAS: Record<Accion, { texto: string; regla: Regla }> = { ...ACCIONES, ...ACCIONES_DEL_SERVIDOR };

// «No tiene permiso para …»
export const textoDe = (accion: Accion): string => TODAS[accion].texto;

export function puede(accion: Accion, u: Cuenta | null, x: Objeto = {}, autores: Autores = new Map()): boolean {
  if (!u || !Object.hasOwn(TODAS, accion)) return false;
  return TODAS[accion].regla(capacidadesDe(u), u, x, autores);
}

// La respuesta cuando no alcanza: la misma frase que da la aplicación
export function negar(res: Response, accion: Accion): void {
  responder(res, 403, "SIN_PERMISO", "No tiene permiso para " + textoDe(accion) + ".");
}

// Para las rutas de una acción que no depende de un registro (administrar cuentas o catálogos)
export function exigirPermiso(accion: Accion): RequestHandler {
  return (req: Request, res: Response, next: NextFunction) => (puede(accion, sesionDe(res).usuario) ? next() : negar(res, accion));
}

/* EL ALCANCE EN LA BASE: la misma regla de `alcanza`, como condición de SQL, para listar sin traer todo
   a memoria. Cada valor entra como parámetro, nunca escrito en el texto de la consulta. */
export class Parametros {
  readonly valores: unknown[] = [];
  agregar(v: unknown): string {
    this.valores.push(v);
    return "$" + this.valores.length;
  }
}

type Tabla = "jornadas" | "plantaciones";

// «`id` es una de las personas del registro». El árbol tiene sólo a su cabo; la jornada, también sus relevos y sus cabos de apoyo
function esPersona(tabla: Tabla, x: string, id: string): string {
  if (tabla === "plantaciones") return `${x}.cabo_id = ${id}`;
  const enLista = (campo: string) => `${x}.${campo} @> jsonb_build_array(jsonb_build_object('cabo_id', (${id})::text))`;
  return `(${x}.cabo_id = ${id} OR ${x}.relevo_id = ${id} OR ${enLista("relevos")} OR ${enLista("cabos_apoyo")})`;
}

/** Condición de SQL equivalente a `ve` para los renglones `x` de la tabla. Sólo para consultar: lo que se modifica
 *  lo decide `puede`, con `alcanza`. */
export function alcanceSql(u: Cuenta, tabla: Tabla, x: string, p: Parametros): string {
  const alcance = capacidadesDe(u).alcance;
  if (alcance === "ninguno") return "false";
  if (alcance === "todos" || capacidadesDe(u).consulta === "todos") return "true";
  if (alcance === "institucion") {
    const org = p.agregar(u.organizacion_id);
    const deAutor = `EXISTS (SELECT 1 FROM srp.usuarios a WHERE a.organizacion_id = ${org} AND ${esPersona(tabla, x, "a.id")})`;
    if (tabla === "jornadas") return `(CASE WHEN ${x}.organizacion_id <> '' THEN ${x}.organizacion_id = ${org} ELSE ${deAutor} END)`;
    // El árbol de una carga masiva, la institución de su jornada (D360); los demás, la de quien los capturó
    const deCarga = `(SELECT NULLIF(jc.organizacion_id, '') = ${org} FROM srp.jornadas jc WHERE jc.id = ${x}.jornada_id AND jc.carga_id IS NOT NULL)`;
    return `COALESCE(${deCarga}, ${deAutor})`;
  }
  // Los suyos: el cabo
  return esPersona(tabla, x, p.agregar(u.id) + "::uuid");
}

/** Condición de SQL equivalente a `veArbol` para los árboles `x`. */
export function veArbolSql(u: Cuenta, x: string, p: Parametros): string {
  const alcance = capacidadesDe(u).alcance;
  if (alcance === "ninguno" || alcance === "todos" || capacidadesDe(u).consulta === "todos") return alcanceSql(u, "plantaciones", x, p);
  const yo = p.agregar(u.id) + "::uuid";
  return `(${alcanceSql(u, "plantaciones", x, p)} OR EXISTS (SELECT 1 FROM srp.jornadas j WHERE j.id = ${x}.jornada_id
    AND j.cabo_id <> ${yo} AND ${esPersona("jornadas", "j", yo)} AND ${alcanceSql(u, "jornadas", "j", p)}))`;
}
