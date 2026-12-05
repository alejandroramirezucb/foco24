import { describe, expect, it } from "vitest";
import { cuenta, duracion, edad, proxima, vigencia } from "../src/lib/fuentes.js";
import { cifra, enumerar, milisegundos } from "../src/lib/formato.js";

const AHORA = Date.parse("2026-11-27T16:00:00Z");
const fuente = (respuesta_en, cada_s = 600) => ({ nombre: "inpe", respuesta_en, cada_s });

describe("vigencia del proveedor", () => {
  it("está al día si respondió dentro de dos periodos", () => {
    expect(vigencia(fuente("2026-11-27T15:45:00Z"), AHORA)).toBe("al-dia");
  });

  it("está atrasada si pasó más de dos periodos sin responder", () => {
    expect(vigencia(fuente("2026-11-27T15:30:00Z"), AHORA)).toBe("atrasada");
  });

  it("no tiene respuesta si nunca respondió", () => {
    expect(vigencia(fuente(null), AHORA)).toBe("sin-respuesta");
  });
});

describe("duración legible", () => {
  it("usa segundos, minutos u horas según el tamaño", () => {
    expect(duracion(45)).toBe("45 s");
    expect(duracion(600)).toBe("10 min");
    expect(duracion(10800)).toBe("3 h");
    expect(duracion(null)).toBe("Sin dato");
  });

  it("mide la edad de una respuesta en segundos", () => {
    expect(edad("2026-11-27T15:59:30Z", AHORA)).toBe(30);
    expect(edad(null, AHORA)).toBeNull();
  });
});

describe("próxima consulta y cifras", () => {
  it("cuenta el tiempo hasta la próxima consulta que anunció el proveedor", () => {
    expect(proxima({ proxima_en: "2026-11-27T16:04:32Z" }, AHORA)).toBe(272);
    expect(proxima({ proxima_en: "2026-11-27T15:59:00Z" }, AHORA)).toBe(0);
    expect(proxima({}, AHORA)).toBeNull();
  });

  it("muestra la cuenta regresiva como reloj", () => {
    expect(cuenta(272)).toBe("4:32");
    expect(cuenta(9.2)).toBe("0:10");
    expect(cuenta(10800)).toBe("3:00:00");
  });

  it("separa los miles con espacio y pasa a segundos desde mil milisegundos", () => {
    expect(cifra(18858, 0)).toBe("18 858");
    expect(cifra(-1.5, 2, true)).toBe("−1,50");
    expect(milisegundos(797.4)).toBe("797 ms");
    expect(milisegundos(22768)).toBe("22,77 s");
  });

  it("enumera provincias con comas y una y final", () => {
    expect(enumerar(["Sara"])).toBe("Sara");
    expect(enumerar(["Obispo Santistevan", "Sara", "Warnes"])).toBe("Obispo Santistevan, Sara y Warnes");
  });
});
