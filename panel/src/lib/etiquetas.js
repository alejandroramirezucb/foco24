export const NIVELES = { bajo: "Riesgo bajo", medio: "Riesgo medio", alto: "Riesgo alto" };

export const NIVELES_CORTOS = { bajo: "Bajo", medio: "Medio", alto: "Alto" };

export const ALERTAS = {
  faltante: "Faltante",
  fuera_de_rango: "Fuera de rango",
  deriva: "Deriva",
  silencio: "Sin señal",
};

export const FUENTES = {
  open_meteo: "Open-Meteo, pronóstico del tiempo",
  inpe: "INPE, focos de calor",
  firms: "NASA FIRMS, focos VIIRS",
  modis: "NASA FIRMS, focos MODIS de Terra y Aqua",
  generador: "Generador sintético",
};

export const ORIGEN = { real: "Dato real", sintetica: "Dato generado" };

export const VIGENCIAS = { "al-dia": "Al día", atrasada: "Atrasada", "sin-respuesta": "Sin respuesta" };

export const CONEXIONES = {
  conectando: "Conectando",
  "en-vivo": "En vivo",
  reconectando: "Reconectando",
  silencio: "Sin datos de la fuente",
};

export const etiquetaDe = (diccionario, clave) => diccionario[clave] ?? clave;
