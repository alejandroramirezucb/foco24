const MARGEN = 1.5;

export const techo = (probabilidades, umbralAlto) =>
  Math.min(1, Math.ceil(Math.max(umbralAlto * MARGEN, ...probabilidades) * 10) / 10);
