import { ALERTAS, NIVELES_CORTOS, ORIGEN, etiquetaDe } from "./etiquetas.js";
import { cifra, hora, numeroRegistro, porcentaje } from "./formato.js";

const columna = (titulo, valor, { numerica = false, prioridad = 1, aviso = false, texto = false, corto = "" } = {}) =>
  ({ titulo, valor, numerica, prioridad, aviso, texto, corto });

export const COLUMNAS_HISTORIAL = [
  columna("N.º", (e) => numeroRegistro(e.id), { numerica: true, prioridad: 4 }),
  columna("Hora", (e) => hora(e.recibido_en), { numerica: true }),
  columna("Zona", (e) => e.zona),
  columna("Provincia", (e) => e.provincia, { prioridad: 3, texto: true }),
  columna("Temp. máx. °C", (e) => cifra(e.datos.temperatura_max, 2), { numerica: true, prioridad: 3 }),
  columna("Hum. mín. %", (e) => cifra(e.datos.humedad_min, 2), { numerica: true, prioridad: 3 }),
  columna("Días sin lluvia", (e) => cifra(e.datos.dias_sin_lluvia, 0), { numerica: true, prioridad: 3 }),
  columna("Focos vecinos", (e) => cifra(e.datos.focos_vecinos, 0), { numerica: true, prioridad: 3 }),
  columna("Probabilidad", (e) => porcentaje(e.probabilidad), { numerica: true, corto: "Prob." }),
  columna("Nivel", (e) => NIVELES_CORTOS[e.nivel], { prioridad: 2 }),
  columna("Origen", (e) => ORIGEN[e.origen] ?? ORIGEN.real, { texto: true }),
  columna("Latencia ms", (e) => cifra(e.latencia_ms, 2, true), { numerica: true, prioridad: 4 }),
  columna("Alertas", (e) => e.alertas.map((alerta) => etiquetaDe(ALERTAS, alerta.tipo)).join(", "), { aviso: true, texto: true }),
];
