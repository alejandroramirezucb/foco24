const MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"];

const opciones = (filas) => filas.map(([valor, texto, detalle]) => ({ valor, texto, detalle }));

export const MES = [{ valor: "", texto: "El de mañana" }, ...MESES.map((texto, i) => ({ valor: String(i + 1), texto }))];

export const CLIMA = opciones([
  ["lluvioso", "Lluvioso", "2,5 °C menos, 15 % más de humedad y 4 mm más de lluvia"],
  ["normal", "Normal", "El clima de días reales de ese mes"],
  ["seco", "Seco", "2,5 °C más, 15 % menos de humedad y una semana más sin lluvia"],
  ["extremo", "Extremo", "5 °C más, 30 % menos de humedad y dos semanas más sin lluvia"],
]);

export const FUEGO = opciones([
  ["natural", "Natural", "Zonas con y sin focos, en la proporción de los datos"],
  ["sin_fuego", "Sin fuego", "Solo días sin focos en la zona"],
  ["con_fuego", "Con fuego", "Solo días con focos en la zona"],
]);

export const FALLAS = opciones([
  ["normal", "Ninguna", "Los registros llegan completos y dentro de rango"],
  ["faltantes", "Faltantes", "Uno de cada cinco registros llega sin una variable"],
  ["atipicos", "Imposibles", "Uno de cada cinco registros trae un valor fuera del rango físico"],
  ["deriva", "Deriva", "La temperatura sube medio grado por registro, hasta 12 °C más"],
]);

export const RITMO = opciones([
  ["lento", "Lento", "Un registro cada 8 a 12 segundos"],
  ["normal", "Normal", "Un registro cada 4 a 10 segundos"],
  ["rapido", "Rápido", "Un registro cada 1 a 2 segundos"],
]);

export const detalleDe = (lista, valor) => lista.find((opcion) => opcion.valor === valor)?.detalle ?? "";

export const detalleDeMes = (mes) =>
  mes ? `Días reales de ${MESES[mes - 1].toLowerCase()}, aunque no sea la temporada actual` : "Días reales del mes de la fecha que se predice";

export const mesElegido = (mes) => (mes ? String(mes) : "");

export const mesDeSelector = (valor) => (valor ? Number(valor) : null);

export const CALIBRACION_INICIAL = Object.freeze({ mes: null, clima: "normal", fuego: "natural", fallas: "normal", ritmo: "normal" });

export const esInicial = (calibracion) =>
  Object.entries(CALIBRACION_INICIAL).every(([clave, valor]) => calibracion[clave] === valor);
