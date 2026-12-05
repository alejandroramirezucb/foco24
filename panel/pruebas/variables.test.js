import { describe, expect, it } from "vitest";
import { agrupar } from "../src/lib/variables.js";
import { fechaVigente } from "../src/lib/registros.js";

const variable = (nombre) => ({ nombre, etiqueta: nombre, unidad: "" });

describe("datos del último registro", () => {
  it("agrupa las variables por fuente en el orden del esquema", () => {
    const grupos = agrupar(["mes", "terra_noche", "focos_hoy", "temperatura_max"].map(variable));
    expect(grupos.map((grupo) => grupo.titulo)).toEqual(["Clima | Open-Meteo", "Focos del INPE", "Satélites de NASA FIRMS", "Zona y fecha"]);
  });

  it("no pierde variables nuevas que no tienen grupo", () => {
    const grupos = agrupar([variable("mes"), variable("nueva")]);
    expect(grupos.at(-1)).toEqual({ titulo: "Otras", variables: [variable("nueva")] });
  });
});

describe("fecha vigente del mapa", () => {
  it("es la fecha predicha más reciente", () => {
    expect(fechaVigente([{ fecha: "2026-11-28" }, { fecha: "2026-11-29" }, { fecha: "2026-11-27" }])).toBe("2026-11-29");
    expect(fechaVigente([])).toBeNull();
  });
});
