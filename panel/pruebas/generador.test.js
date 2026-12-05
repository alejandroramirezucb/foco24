import { describe, expect, it } from "vitest";
import { Generador } from "../src/estado/generador.svelte.js";
import { diferido, esperar } from "./diferido.js";

describe("calibración sin carreras", () => {
  function generadorCon(respuestas) {
    const enviadas = [];
    const api = {
      calibracion: () => respuestas.lectura.promesa,
      calibrar: (calibracion) => {
        enviadas.push({ ...calibracion });
        return respuestas.escrituras.shift().promesa;
      },
    };
    return { generador: new Generador(api), enviadas };
  }

  it("envía los cambios en orden, sin pisar el último, y la lectura tardía no borra lo elegido", async () => {
    const respuestas = { lectura: diferido(), escrituras: [diferido(), diferido()] };
    const [primera, segunda] = respuestas.escrituras;
    const { generador, enviadas } = generadorCon(respuestas);
    generador.cargar();
    generador.calibrar({ clima: "seco" });
    generador.calibrar({ fuego: "con_fuego" });
    expect(generador.calibracion).toEqual({ clima: "seco", fuego: "con_fuego" });
    respuestas.lectura.resolver({ clima: "normal", fuego: "natural" });
    primera.resolver({ clima: "seco", fuego: "con_fuego" });
    await esperar();
    segunda.resolver({ clima: "seco", fuego: "con_fuego" });
    await esperar();
    expect(enviadas).toEqual([{ clima: "seco", fuego: "con_fuego" }]);
    expect(generador.calibracion).toEqual({ clima: "seco", fuego: "con_fuego" });
  });

  it("si falla el envío vuelve a lo último que confirmó el servicio", async () => {
    const respuestas = { lectura: diferido(), escrituras: [diferido()] };
    const [escritura] = respuestas.escrituras;
    const { generador } = generadorCon(respuestas);
    respuestas.lectura.resolver({ clima: "normal" });
    await generador.cargar();
    const envio = generador.calibrar({ clima: "seco" });
    escritura.rechazar(new Error("503"));
    await envio;
    expect(generador.calibracion).toEqual({ clima: "normal" });
    expect(generador.error).toBe("503");
  });
});

describe("cambios de la persona", () => {
  it("cuenta cada ajuste, pero no la lectura inicial", async () => {
    const generador = new Generador({ calibracion: async () => ({ clima: "normal" }), calibrar: async (c) => c });
    await generador.cargar();
    expect(generador.cambios).toBe(0);
    await generador.calibrar({ clima: "seco" });
    expect(generador.cambios).toBe(1);
  });
});

describe("lectura periódica", () => {
  it("no deshace un cambio que todavía se está enviando", async () => {
    const escritura = diferido();
    const generador = new Generador({ calibracion: async () => ({ fuente: "real" }), calibrar: () => escritura.promesa });
    await generador.cargar();
    generador.calibrar({ fuente: "sintetica" });
    await generador.cargar();
    expect(generador.calibracion.fuente).toBe("sintetica");
    escritura.resolver({ fuente: "sintetica" });
    await esperar();
    await generador.cargar();
    expect(generador.calibracion.fuente).toBe("real");
  });
});
