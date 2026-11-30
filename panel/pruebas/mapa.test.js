import { describe, expect, it } from "vitest";
import { CAJA, CELDA, focosPorZona, posicionEnCaja, proyectar, rectanguloDe } from "../src/lib/mapa.js";

const zona = { id: "Z0606", fila: 6, columna: 6, latitud: -16.25, longitud: -61.75 };

describe("mapa de Santa Cruz", () => {
  it("proyecta el centro de una zona en el centro de su celda", () => {
    const rectangulo = rectanguloDe(zona);
    const centro = proyectar(zona.latitud, zona.longitud);
    expect(centro.x).toBeCloseTo(rectangulo.x + CELDA.ancho / 2);
    expect(centro.y).toBeCloseTo(rectangulo.y + CELDA.alto / 2);
  });

  it("cuenta los focos que caen dentro de cada zona", () => {
    const cuentas = focosPorZona([[-16.3, -61.7], [-16.01, -61.99], [-17.1, -61.7]], [zona]);
    expect(cuentas.get("Z0606")).toBe(2);
    expect(cuentas.size).toBe(1);
  });

  it("ubica la ficha en porcentajes de la caja del mapa", () => {
    const posicion = posicionEnCaja({ x: CAJA.x, y: CAJA.y, ancho: 0, alto: CAJA.alto });
    expect(posicion).toEqual({ izquierda: 0, arriba: 0, abajo: 100 });
  });
});
