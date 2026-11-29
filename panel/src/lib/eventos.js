const SILENCIO_MS = 25000;
const REVISION_MS = 1000;

export function conectar({ alEvento, alEstado }) {
  let estado = "conectando";
  let ultimo = Date.now();
  const cambiar = (nuevo) => {
    if (nuevo === estado) return;
    estado = nuevo;
    alEstado(nuevo);
  };
  const fuente = new EventSource("/api/eventos");
  fuente.onopen = () => {
    ultimo = Date.now();
    cambiar("en-vivo");
  };
  fuente.onerror = () => cambiar("reconectando");
  fuente.onmessage = (mensaje) => {
    ultimo = Date.now();
    cambiar("en-vivo");
    alEvento(JSON.parse(mensaje.data));
  };
  const vigilancia = setInterval(() => {
    if (fuente.readyState === EventSource.OPEN && Date.now() - ultimo > SILENCIO_MS) cambiar("silencio");
  }, REVISION_MS);
  return () => {
    clearInterval(vigilancia);
    fuente.close();
  };
}
