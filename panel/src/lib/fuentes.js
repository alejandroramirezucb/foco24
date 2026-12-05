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

export function proxima(fuente, ahora) {
  if (!fuente.proxima_en) return null;
  return Math.max(0, (new Date(fuente.proxima_en).getTime() - ahora) / 1000);
}

const dosCifras = (valor) => String(valor).padStart(2, "0");

export function cuenta(segundos) {
  const total = Math.ceil(segundos);
  const [horas, minutos, resto] = [Math.floor(total / 3600), Math.floor(total / 60) % 60, total % 60];
  return horas ? `${horas}:${dosCifras(minutos)}:${dosCifras(resto)}` : `${minutos}:${dosCifras(resto)}`;
}
