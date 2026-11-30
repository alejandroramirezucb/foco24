const ZONA_HORARIA = "America/La_Paz";
const LOCALE = "es-BO";

export const centesimos = (probabilidad) => Math.floor(probabilidad * 100 + 1e-9);

export const porcentaje = (probabilidad) => `${centesimos(probabilidad)} %`;

const SINGULARES = { días: "día", focos: "foco" };

export function cifra(valor, decimales = 1, fijo = false) {
  if (valor === null || valor === undefined) return "Sin dato";
  const opciones = { maximumFractionDigits: decimales, minimumFractionDigits: fijo ? decimales : 0 };
  return new Intl.NumberFormat(LOCALE, opciones).format(valor).replace("-", "−");
}

export const unidad = (texto, valor) => (valor === 1 && SINGULARES[texto]) || texto;

export const hora = (iso) => new Date(iso).toLocaleTimeString(LOCALE, { hour12: false, timeZone: ZONA_HORARIA });

export const fechaCorta = (iso) =>
  new Date(`${iso}T12:00:00`).toLocaleDateString(LOCALE, { weekday: "short", day: "numeric", month: "short" });

export const numeroRegistro = (id) => String(id).padStart(6, "0");

export const coordenadas = (latitud, longitud) =>
  `${cifra(Math.abs(latitud), 2)}° S · ${cifra(Math.abs(longitud), 2)}° O`;
