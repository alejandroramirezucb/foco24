import { describe, expect, it } from "vitest";
import { Panel } from "../src/estado/panel.svelte.js";

function diferido() {
  let resolver;
  const promesa = new Promise((resolve) => (resolver = resolve));
  return { promesa, resolver };
}

function apiCon(respuestas) {
  return { historial: (filtro) => respuestas[filtro.nivel].promesa };
}

describe("filtro del historial", () => {
  it("muestra el resultado del último filtro aunque una consulta anterior llegue después", async () => {
    const respuestas = { alto: diferido(), extremo: diferido() };
    const panel = new Panel(apiCon(respuestas), () => {});
    panel.filtrar({ nivel: "alto" });
    panel.filtrar({ nivel: "extremo" });
    respuestas.extremo.resolver([{ id: 2, nivel: "extremo" }]);
    await respuestas.extremo.promesa;
    respuestas.alto.resolver([{ id: 1, nivel: "alto" }]);
    await respuestas.alto.promesa;
    await Promise.resolve();
    expect(panel.filtro.nivel).toBe("extremo");
    expect(panel.filtrados).toEqual([{ id: 2, nivel: "extremo" }]);
  });

  it("elegir una provincia borra la zona elegida antes", () => {
    const panel = new Panel({ historial: async () => [] }, () => {});
    panel.filtrar({ zona: "z1" });
    panel.filtrar({ provincia: "Chiquitos" });
    expect(panel.filtro).toEqual({ provincia: "Chiquitos", nivel: "", zona: "" });
  });
});
