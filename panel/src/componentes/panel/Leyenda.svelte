<script>
  import { FUENTE_LIMITES } from "../../lib/mapa.js";

  let { umbrales, anteriores = false, focos = false } = $props();

  let medio = $derived(Math.round(umbrales.medio * 100));
  let alto = $derived(Math.round(umbrales.alto * 100));
  let items = $derived([
    ["bajo", `Bajo, menos de ${medio} %`],
    ["medio", `Medio, ${medio} a ${alto - 1} %`],
    ["alto", `Alto, ${alto} % o más`],
    ...(anteriores ? [["anterior", "De un día anterior"]] : []),
    ["sin-dato", "Sin predicción todavía"],
    ...(focos ? [["foco", "Foco detectado por satélite en las últimas 24 h"]] : []),
  ]);
</script>

<ul class="leyenda">
  {#each items as [nivel, texto] (nivel)}
    <li><i data-nivel={nivel} aria-hidden="true"></i>{texto}</li>
  {/each}
</ul>
<p class="credito">El número de cada zona en riesgo medio o alto es su probabilidad en por ciento. Las líneas punteadas separan las provincias. Límites: {FUENTE_LIMITES}.</p>

<style>
  .leyenda { display: flex; flex-wrap: wrap; gap: 6px 16px; margin-top: 14px; font-size: 13px; color: var(--tenue); }
  li { display: inline-flex; align-items: center; gap: 6px; }
  i { width: 12px; height: 12px; border-radius: var(--radio-tesela); box-shadow: inset 0 0 0 1px var(--separador); }
  [data-nivel="bajo"] { background: var(--bajo); }
  [data-nivel="medio"] { background: var(--medio); }
  [data-nivel="alto"] { background: var(--alto); }
  [data-nivel="anterior"] { background: var(--bajo); opacity: 0.45; filter: saturate(0.3); }
  [data-nivel="sin-dato"] { background: var(--relleno); }
  [data-nivel="foco"] { width: 8px; height: 8px; margin-inline: 2px; border-radius: 50%; background: var(--tinta); box-shadow: 0 0 0 1.5px var(--sobre-tinta); }
  .credito { margin-top: 8px; font-size: 12px; color: var(--tenue); }
</style>
