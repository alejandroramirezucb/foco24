const consulta = (parametros) =>
  new URLSearchParams(Object.entries(parametros).filter(([, valor]) => valor !== "" && valor != null)).toString();

async function obtener(ruta) {
  const respuesta = await fetch(ruta);
  if (!respuesta.ok) throw new Error(`${ruta} respondió ${respuesta.status}`);
  return respuesta.json();
}

async function reemplazar(ruta, cuerpo) {
  const respuesta = await fetch(ruta, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(cuerpo) });
  if (!respuesta.ok) throw new Error(`${ruta} respondió ${respuesta.status}`);
  return respuesta.json();
}

export const api = {
  configuracion: () => obtener("/api/configuracion"),
  historial: (filtro, limite) => obtener(`/api/historial?${consulta({ ...filtro, limite })}`),
  ultimasPorZona: () => obtener("/api/zonas/ultimas"),
  estado: () => obtener("/api/estado"),
  fuentes: () => obtener("/api/fuentes"),
  focos: () => obtener("/api/focos"),
  calibracion: () => obtener("/api/generador"),
  calibrar: (calibracion) => reemplazar("/api/generador", calibracion),
  urlExportacion: (filtro) => `/api/historial.csv?${consulta(filtro)}`,
};
