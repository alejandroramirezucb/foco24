<script>
  import { enumerar, porcentaje } from "../../lib/formato.js";
  import { rectanguloDe } from "../../lib/mapa.js";

  let { zona, evento, escala = 1, focos = null, anterior = false, elegida = false, atenuada = false, resaltada = false, alElegir, alSenalar } = $props();

  const HUECO = 1.5;
  const RADIO = 5;

  let rectangulo = $derived(rectanguloDe(zona));
  let hueco = $derived(HUECO * escala);
  let detalleFocos = $derived(focos === null ? "" : `, ${focos} ${focos === 1 ? "foco detectado" : "focos detectados"} en 24 horas`);
  let descripcion = $derived(
    `Zona ${zona.id}, ${enumerar(zona.provincias)}, ${evento ? porcentaje(evento.probabilidad) : "sin predicción"}`
      + `${anterior ? ", de un día anterior" : ""}${detalleFocos}`,
  );

  function teclear(tecla) {
    if (tecla.key !== "Enter" && tecla.key !== " ") return;
    tecla.preventDefault();
    alElegir(zona);
  }
</script>

<rect
  class={["celda", { anterior, atenuada, resaltada }]}
  data-nivel={evento?.nivel ?? "sin-dato"}
  x={rectangulo.x + hueco}
  y={rectangulo.y + hueco}
  width={rectangulo.ancho - 2 * hueco}
  height={rectangulo.alto - 2 * hueco}
  rx={RADIO * escala}
  role="button"
  tabindex="0"
  aria-pressed={elegida}
  aria-label={descripcion}
  onclick={() => alElegir(zona)}
  onkeydown={teclear}
  onpointerenter={() => alSenalar(zona)}
  onfocus={() => alSenalar(zona)}
  onblur={() => alSenalar(null)}
/>

<style>
  .celda {
    fill: transparent;
    cursor: pointer;
    transition: fill 300ms ease, opacity 200ms ease, filter 300ms ease;
  }
  .celda:focus-visible { outline: none; }
  [data-nivel="bajo"] { fill: var(--bajo); }
  [data-nivel="medio"] { fill: var(--medio); }
  [data-nivel="alto"] { fill: var(--alto); }
  .anterior { opacity: 0.45; filter: saturate(0.3); }
  .atenuada { opacity: 0.18; }
  .resaltada { stroke: var(--foco); stroke-width: calc(2px * var(--escala)); }
  .resaltada[data-nivel="sin-dato"] { fill: color-mix(in oklch, var(--foco) 16%, transparent); }
</style>
