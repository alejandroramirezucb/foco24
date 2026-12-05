import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { conectar } from "../src/lib/eventos.js";
import { confirma, navegar } from "../src/lib/teclas.js";
import { Proveedor } from "../src/estado/proveedor.svelte.js";

class FuenteFalsa {
  static OPEN = 1;
  static ultima;
  readyState = 0;
  cerrada = false;
  constructor(url) {
    this.url = url;
    FuenteFalsa.ultima = this;
  }
  close() {
    this.cerrada = true;
  }
}

describe("navegación con teclado", () => {
  it("salta a los extremos y avanza sin salirse de la lista", () => {
    expect(navegar("Home", 3, 5)).toBe(0);
    expect(navegar("End", 0, 5)).toBe(4);
    expect(navegar("ArrowDown", 4, 5)).toBe(4);
    expect(navegar("ArrowUp", 0, 5)).toBe(0);
    expect(navegar("ArrowDown", 1, 5)).toBe(2);
    expect(navegar("Tab", 1, 5)).toBeNull();
    expect(confirma("Enter") && confirma(" ") && !confirma("a")).toBe(true);
  });
});

describe("conexión en vivo", () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.stubGlobal("EventSource", FuenteFalsa);
  });
  afterEach(() => {
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  it("informa cada cambio de estado una sola vez y entrega los eventos", () => {
    const estados = [];
    const eventos = [];
    const cerrar = conectar({ alEvento: (e) => eventos.push(e), alEstado: (s) => estados.push(s) });
    const fuente = FuenteFalsa.ultima;
    fuente.onopen();
    fuente.onmessage({ data: '{"id":7}' });
    fuente.onerror();
    fuente.onerror();
    expect(fuente.url).toBe("/api/eventos");
    expect(estados).toEqual(["en-vivo", "reconectando"]);
    expect(eventos).toEqual([{ id: 7 }]);
    cerrar();
    expect(fuente.cerrada).toBe(true);
  });

  it("marca silencio si la conexión sigue abierta sin mensajes por más de 25 segundos", () => {
    const estados = [];
    conectar({ alEvento: () => {}, alEstado: (s) => estados.push(s) });
    const fuente = FuenteFalsa.ultima;
    fuente.onopen();
    fuente.readyState = FuenteFalsa.OPEN;
    vi.advanceTimersByTime(25000);
    expect(estados).toEqual(["en-vivo"]);
    vi.advanceTimersByTime(2000);
    expect(estados).toEqual(["en-vivo", "silencio"]);
  });
});

describe("estado del proveedor", () => {
  const focos = (actualizado_en) => ({ fuente: "inpe", actualizado_en, puntos: [[-17, -61, 2]] });

  it("guarda las fuentes y los focos, y deja vacío lo que falló", async () => {
    const proveedor = new Proveedor({ fuentes: async () => [{ nombre: "generador" }], focos: async () => focos("t1") });
    await proveedor.cargar();
    expect(proveedor.fuentes).toEqual([{ nombre: "generador" }]);
    expect(proveedor.focos.actualizado_en).toBe("t1");
    const caido = new Proveedor({ fuentes: async () => { throw new Error("503"); }, focos: async () => { throw new Error("503"); } });
    await caido.cargar();
    expect(caido.fuentes).toEqual([]);
    expect(caido.focos.puntos).toEqual([]);
  });

  it("no reemplaza los focos si no cambió la hora de actualización", async () => {
    let llamada = 0;
    const proveedor = new Proveedor({ fuentes: async () => [], focos: async () => ({ ...focos("t1"), llamada: ++llamada }) });
    await proveedor.cargar();
    await proveedor.cargar();
    expect(proveedor.focos.llamada).toBe(1);
  });
});
