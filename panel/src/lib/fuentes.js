import { cifra } from "./formato.js";

const TOLERANCIA = 2;

export function vigencia(fuente, ahora) {
  if (!fuente.respuesta_en) return "sin-respuesta";
  const edad = (ahora - new Date(fuente.respuesta_en).getTime()) / 1000;
  return edad > TOLERANCIA * fuente.cada_s ? "atrasada" : "al-dia";
}

export function duracion(segundos) {
  if (segundos === null || segundos === undefined) return "Sin dato";
  if (segundos < 90) return `${Math.round(segundos)} s`;
  if (segundos < 5400) return `${Math.round(segundos / 60)} min`;
  return `${cifra(segundos / 3600)} h`;
}

export const edad = (iso, ahora) => (iso ? Math.max(0, (ahora - new Date(iso).getTime()) / 1000) : null);
