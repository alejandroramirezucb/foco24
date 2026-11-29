export function mediana(valores) {
  if (!valores.length) return null;
  const orden = [...valores].sort((a, b) => a - b);
  const medio = Math.floor(orden.length / 2);
  return orden.length % 2 ? orden[medio] : (orden[medio - 1] + orden[medio]) / 2;
}

export function proporciones(cuentas) {
  const total = Object.values(cuentas).reduce((suma, valor) => suma + valor, 0);
  return Object.fromEntries(Object.entries(cuentas).map(([clave, valor]) => [clave, total ? valor / total : 0]));
}
