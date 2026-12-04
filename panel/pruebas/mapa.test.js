import { describe, expect, it } from "vitest";
import { CAJA, CELDA, ampliar, desplazar, encuadre, focosPorZona, posicionEnCaja, proyectar, rectanguloDe } from "../src/lib/mapa.js";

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

  it("ubica la ficha en porcentajes de la caja acercada", () => {
    const caja = { x: 100, y: 200, ancho: 50, alto: 100 };
    expect(posicionEnCaja({ x: 100, y: 250, ancho: 50, alto: 25 }, caja)).toEqual({ izquierda: 50, arriba: 50, abajo: 75 });
  });

  it("acerca el mapa a las zonas elegidas sin deformarlo ni salir del departamento", () => {
    const caja = encuadre([zona, { ...zona, fila: 7, columna: 7 }]);
    const rectangulo = rectanguloDe(zona);
    expect(caja.ancho / caja.alto).toBeCloseTo(CAJA.ancho / CAJA.alto);
    expect(caja.ancho).toBeLessThan(CAJA.ancho);
    expect(caja.x).toBeLessThanOrEqual(rectangulo.x);
    expect(caja.y).toBeLessThanOrEqual(rectangulo.y);
    expect(caja.x + caja.ancho).toBeGreaterThanOrEqual(rectangulo.x + 2 * CELDA.ancho);
    expect(caja.x).toBeGreaterThanOrEqual(CAJA.x);
    expect(caja.y + caja.alto).toBeLessThanOrEqual(CAJA.y + CAJA.alto);
  });

  it("muestra todo el departamento si no hay zonas elegidas", () => {
    expect(encuadre([])).toEqual(CAJA);
  });

  it("acerca hacia el punto señalado y no aleja más allá del departamento", () => {
    const punto = { x: CAJA.x + CAJA.ancho / 4, y: CAJA.y + CAJA.alto / 4 };
    const cerca = ampliar(CAJA, 2, punto);
    expect(cerca.ancho).toBeCloseTo(CAJA.ancho / 2);
    expect((punto.x - cerca.x) / cerca.ancho).toBeCloseTo(0.25);
    expect(ampliar(cerca, 0.1, punto)).toEqual(CAJA);
  });

  it("no acerca más de cuatro veces", () => {
    expect(ampliar(CAJA, 100, { x: CAJA.x, y: CAJA.y }).ancho).toBeCloseTo(CAJA.ancho / 4);
  });

  it("desplaza el mapa acercado sin salir del departamento", () => {
    const cerca = ampliar(CAJA, 2, { x: CAJA.x, y: CAJA.y });
    expect(desplazar(cerca, 10, 5)).toMatchObject({ x: CAJA.x + 10, y: CAJA.y + 5 });
    expect(desplazar(cerca, -10, -5)).toMatchObject({ x: CAJA.x, y: CAJA.y });
  });
});
