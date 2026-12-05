<script>
  import BarraProgreso from "../ui/BarraProgreso.svelte";
  import Cifra from "../ui/Cifra.svelte";
  import Modulo from "../ui/Modulo.svelte";
  import Vacio from "../ui/Vacio.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { porcentaje } from "../../lib/formato.js";
  import { provinciasPorRiesgo } from "../../lib/registros.js";

  const panel = usarPanel();
  const VISIBLES = 6;

  let resumen = $derived(provinciasPorRiesgo(panel.ultimos.values(), VISIBLES, panel.provinciasDe));
  let escala = $derived(resumen[0]?.maxima || 1);

  const alternar = (provincia) =>
    panel.filtrar({ provincia: panel.filtro.provincia === provincia ? "" : provincia });
</script>

<Modulo titulo="Provincias con más riesgo" nota="Toca una para verla en el mapa" area="prov" llenar>
  {#if resumen.length}
    <ol class="provincias">
      {#each resumen as { provincia, zonas, enRiesgo, maxima, nivel } (provincia)}
        <li>
          <button class="provincia" aria-pressed={panel.filtro.provincia === provincia} onclick={() => alternar(provincia)}>
            <span class="nombre">{provincia}</span>
            <Cifra fuerte>{porcentaje(maxima)}</Cifra>
            <span class="barra"><BarraProgreso valor={maxima / escala} tono={nivel} /></span>
            {#if enRiesgo}<span class="detalle">{enRiesgo} de {zonas} {zonas === 1 ? "zona" : "zonas"} en riesgo medio o alto</span>{/if}
          </button>
        </li>
      {/each}
    </ol>
  {:else}
    <Vacio>Las provincias aparecen cuando llegan las primeras predicciones.</Vacio>
  {/if}
</Modulo>

<style>
  .provincias { display: grid; align-content: start; gap: 2px; min-height: 0; overflow-y: auto; overscroll-behavior: contain; }
  .provincia {
    display: grid;
    grid-template-columns: 1fr auto;
    gap: 4px 12px;
    width: 100%;
    padding: 7px 8px;
    border: 1px solid transparent;
    border-radius: var(--radio-control);
    background: none;
    font-size: 14px;
    font-weight: 400;
    text-align: left;
    cursor: pointer;
    transition: background-color 150ms ease, transform 140ms var(--salida);
  }
  .provincia:active { transform: scale(0.99); }
  .provincia[aria-pressed="true"] { background: var(--relleno-fuerte); border-color: var(--contorno); }
  .nombre { font-weight: 600; }
  .barra, .detalle { grid-column: 1 / -1; }
  .detalle { font-size: 12px; color: var(--tenue); }

  @media (hover: hover) and (pointer: fine) {
    .provincia:hover { background: var(--relleno); }
  }
</style>
