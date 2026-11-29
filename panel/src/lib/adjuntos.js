export const alTocarFuera = (accion) => (elemento) => {
  const revisar = (evento) => {
    if (!elemento.contains(evento.target)) accion();
  };
  window.addEventListener("pointerdown", revisar);
  return () => window.removeEventListener("pointerdown", revisar);
};
