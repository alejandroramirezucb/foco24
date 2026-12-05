const MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"];

const opciones = (filas) => filas.map(([valor, texto, detalle]) => ({ valor, texto, detalle }));

export const MES = [{ valor: "", texto: "Mes de mañana" }, ...MESES.map((texto, i) => ({ valor: String(i + 1), texto }))];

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

const AJUSTES = {
  tipico: {},
  incendios: { mes: 9, clima: "extremo", fuego: "con_fuego" },
  lluvias: { mes: 2, clima: "lluvioso", fuego: "sin_fuego" },
  fallas: { fallas: "faltantes" },
};

export const ESCENARIOS = opciones([
  ["tipico", "Día típico", "Días reales del mes de mañana, sin cambios. La mayoría de las zonas sale en riesgo bajo."],
  ["incendios", "Temporada de incendios", "Septiembre, calor extremo y focos en la zona. La mayoría pasa a riesgo alto."],
  ["lluvias", "Época de lluvias", "Febrero, lluvioso y sin focos. El riesgo queda bajo en casi todas las zonas."],
  ["fallas", "Datos con fallas", "Uno de cada cinco registros llega sin una variable. El panel lo marca y el servicio la completa."],
]);

export const aplicarEscenario = (calibracion, escenario) =>
  ({ ...CALIBRACION_INICIAL, ...AJUSTES[escenario], ritmo: calibracion.ritmo });

export const escenarioDe = (calibracion) =>
  Object.keys(AJUSTES).find((escenario) =>
    Object.entries(aplicarEscenario(calibracion, escenario)).every(([clave, valor]) => calibracion[clave] === valor)) ?? "";

export const resumenDe = (calibracion) => [
  textoDe(MES, mesElegido(calibracion.mes)),
  `Clima ${textoDe(CLIMA, calibracion.clima).toLowerCase()}`,
  calibracion.fuego === "natural" ? "Fuego natural" : textoDe(FUEGO, calibracion.fuego),
  calibracion.fallas === "normal" ? "Sin fallas" : `Con ${textoDe(FALLAS, calibracion.fallas).toLowerCase()}`,
].join(" · ");

const textoDe = (lista, valor) => lista.find((opcion) => opcion.valor === valor)?.texto ?? "";

export const ORIGENES = opciones([
  ["real", "Datos reales del proveedor", "Pronóstico de Open-Meteo, focos de INPE y satélites de NASA FIRMS. Se actualizan solos."],
  ["sintetica", "Datos simulados del generador", "Días reales del entrenamiento que tú calibras para ver cómo responde el modelo."],
]);

const CORTAS = { real: "Datos reales", sintetica: "Datos simulados" };

export const etiquetaDeOrigen = (calibracion) => CORTAS[calibracion?.fuente] ?? "Datos";
