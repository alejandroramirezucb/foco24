const PASOS = { ArrowDown: 1, ArrowUp: -1 };

export function navegar(tecla, activo, total) {
  if (tecla === "Home") return 0;
  if (tecla === "End") return total - 1;
  if (!(tecla in PASOS)) return null;
  return Math.min(Math.max(activo + PASOS[tecla], 0), total - 1);
}

export const confirma = (tecla) => tecla === "Enter" || tecla === " ";
