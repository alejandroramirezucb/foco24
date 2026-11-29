const ZONA_HORARIA = "America/La_Paz";
const LOCALE = "es-BO";

export const porcentaje = (probabilidad) => `${Math.round(probabilidad * 100)} %`;

export function cifra(valor, decimales = 1) {
  if (valor === null || valor === undefined) return "Sin dato";
  return new Intl.NumberFormat(LOCALE, { maximumFractionDigits: decimales }).format(valor);
}

export const hora = (iso) => new Date(iso).toLocaleTimeString(LOCALE, { hour12: false, timeZone: ZONA_HORARIA });

export const fechaCorta = (iso) =>
  new Date(`${iso}T12:00:00`).toLocaleDateString(LOCALE, { weekday: "short", day: "numeric", month: "short" });

export const numeroRegistro = (id) => String(id).padStart(6, "0");

export const coordenadas = (latitud, longitud) =>
  `${cifra(Math.abs(latitud), 2)}° S · ${cifra(Math.abs(longitud), 2)}° O`;
