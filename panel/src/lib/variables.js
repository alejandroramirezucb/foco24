const GRUPOS = [
  ["Clima · Open-Meteo", ["temperatura_max", "humedad_min", "precipitacion", "viento_max", "deficit_vapor", "humedad_suelo", "dias_sin_lluvia", "lluvia_7d"]],
  ["Focos del INPE", ["focos_hoy", "focos_vecinos", "focos_ayer", "focos_7d", "vecinos_7d", "dias_sin_foco"]],
  ["Satélites de NASA FIRMS", ["viirs_hoy", "viirs_frp", "dias_sin_viirs", "terra_noche"]],
  ["Zona y fecha", ["mes", "latitud", "longitud"]],
];

export function agrupar(variables) {
  const porNombre = new Map(variables.map((variable) => [variable.nombre, variable]));
  const grupos = GRUPOS.map(([titulo, nombres]) => ({
    titulo,
    variables: nombres.filter((nombre) => porNombre.has(nombre)).map((nombre) => porNombre.get(nombre)),
  }));
  const ubicadas = new Set(GRUPOS.flatMap(([, nombres]) => nombres));
  const otras = variables.filter((variable) => !ubicadas.has(variable.nombre));
  return [...grupos, { titulo: "Otras", variables: otras }].filter((grupo) => grupo.variables.length);
}
