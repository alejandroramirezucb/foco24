import santaCruz from "./santa_cruz.json";

const LADO = 0.5;
const MARGEN = 14;
const { oeste, norte, escala_x: escalaX, escala_y: escalaY } = santaCruz.proyeccion;
const [x, y, ancho, alto] = santaCruz.caja;

export const CONTORNO = santaCruz.contorno;
export const PROVINCIAS = santaCruz.provincias;
export const FUENTE_LIMITES = santaCruz.fuente;
export const CAJA = { x: x - MARGEN, y: y - MARGEN, ancho: ancho + 2 * MARGEN, alto: alto + 2 * MARGEN };
export const CELDA = { ancho: LADO * escalaX, alto: LADO * escalaY };

export const CIUDADES = [
  { nombre: "Santa Cruz de la Sierra", latitud: -17.78, longitud: -63.18, capital: true },
  { nombre: "Montero", latitud: -17.34, longitud: -63.25, lado: "izquierda" },
  { nombre: "Ascensión de Guarayos", latitud: -15.89, longitud: -63.19 },
  { nombre: "San Ignacio de Velasco", latitud: -16.37, longitud: -60.96 },
  { nombre: "San Matías", latitud: -16.36, longitud: -58.4, lado: "abajo" },
  { nombre: "San José de Chiquitos", latitud: -17.85, longitud: -60.75 },
  { nombre: "Puerto Suárez", latitud: -18.96, longitud: -57.8, lado: "izquierda" },
  { nombre: "Vallegrande", latitud: -18.49, longitud: -64.11 },
  { nombre: "Camiri", latitud: -20.05, longitud: -63.52 },
];

export const proyectar = (latitud, longitud) => ({ x: (longitud - oeste) * escalaX, y: (norte - latitud) * escalaY });

export const rectanguloDe = (zona) => ({ x: zona.columna * CELDA.ancho, y: zona.fila * CELDA.alto, ...CELDA });

const claveDeCelda = (fila, columna) => `${fila}:${columna}`;

export function focosPorZona(puntos, zonas) {
  const porCelda = new Map(zonas.map((zona) => [claveDeCelda(zona.fila, zona.columna), zona.id]));
  const cuentas = new Map();
  for (const [latitud, longitud] of puntos) {
    const zona = porCelda.get(claveDeCelda(Math.floor((norte - latitud) / LADO), Math.floor((longitud - oeste) / LADO)));
    if (zona) cuentas.set(zona, (cuentas.get(zona) ?? 0) + 1);
  }
  return cuentas;
}

export function posicionEnCaja(rectangulo, caja = CAJA) {
  const centro = rectangulo.x + rectangulo.ancho / 2;
  return {
    izquierda: ((centro - caja.x) / caja.ancho) * 100,
    arriba: ((rectangulo.y - caja.y) / caja.alto) * 100,
    abajo: ((rectangulo.y + rectangulo.alto - caja.y) / caja.alto) * 100,
  };
}

const ACERCAMIENTO_MAXIMO = 2.5;

const ajustar = (inicio, largo, desde, total) => Math.min(Math.max(inicio, desde), desde + total - largo);

export function encuadre(zonas) {
  if (!zonas.length) return CAJA;
  const rectangulos = zonas.map(rectanguloDe);
  const izquierda = Math.min(...rectangulos.map((r) => r.x)) - CELDA.ancho;
  const arriba = Math.min(...rectangulos.map((r) => r.y)) - CELDA.alto;
  const derecha = Math.max(...rectangulos.map((r) => r.x + r.ancho)) + CELDA.ancho;
  const abajo = Math.max(...rectangulos.map((r) => r.y + r.alto)) + CELDA.alto;
  const proporcion = CAJA.ancho / CAJA.alto;
  const ancho = Math.min(CAJA.ancho, Math.max(derecha - izquierda, (abajo - arriba) * proporcion, CAJA.ancho / ACERCAMIENTO_MAXIMO));
  return situar((izquierda + derecha - ancho) / 2, (arriba + abajo - ancho / proporcion) / 2, ancho);
}

const ACERCAMIENTO_LIBRE = 4;

function situar(x, y, ancho) {
  const alto = ancho * (CAJA.alto / CAJA.ancho);
  return { x: ajustar(x, ancho, CAJA.x, CAJA.ancho), y: ajustar(y, alto, CAJA.y, CAJA.alto), ancho, alto };
}

export function ampliar(caja, factor, punto) {
  const ancho = Math.min(CAJA.ancho, Math.max(CAJA.ancho / ACERCAMIENTO_LIBRE, caja.ancho / factor));
  const escala = ancho / caja.ancho;
  return situar(punto.x - (punto.x - caja.x) * escala, punto.y - (punto.y - caja.y) * escala, ancho);
}

export const desplazar = (caja, dx, dy) => situar(caja.x + dx, caja.y + dy, caja.ancho);
