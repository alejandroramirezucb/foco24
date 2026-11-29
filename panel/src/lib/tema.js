const CLAVE = "foco24-tema";
const TEMAS = ["claro", "oscuro"];

export function temaInicial(guardado, prefiereOscuro) {
  if (TEMAS.includes(guardado)) return guardado;
  return prefiereOscuro ? "oscuro" : "claro";
}

export function contrario(tema) {
  return tema === "oscuro" ? "claro" : "oscuro";
}

export function leerTema() {
  try {
    return localStorage.getItem(CLAVE);
  } catch {
    return null;
  }
}

export function guardarTema(tema) {
  try {
    localStorage.setItem(CLAVE, tema);
  } catch {}
}
