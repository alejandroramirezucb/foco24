<script>
  import Chip from "../ui/Chip.svelte";
  import Cifra from "../ui/Cifra.svelte";
  import { ALERTAS, etiquetaDe } from "../../lib/etiquetas.js";
  import { numeroRegistro } from "../../lib/formato.js";

  let { alertas } = $props();

  const tono = (tipo) => (tipo === "deriva" ? "tinta" : "alerta");
</script>

<ul class="alertas">
  {#each alertas as alerta (alerta.tipo)}
    <li class="alerta">
      <Chip tono={tono(alerta.tipo)}>{etiquetaDe(ALERTAS, alerta.tipo)}</Chip>
      <Cifra>{alerta.id ? `N.º ${numeroRegistro(alerta.id)}` : "Ahora"}</Cifra>
      <p>{alerta.mensaje}</p>
    </li>
  {:else}
    <li class="ninguna">Sin alertas: los datos llegan completos y dentro de rango.</li>
  {/each}
</ul>

<style>
  .alertas {
    display: grid;
    grid-template-columns: max-content 1fr;
    gap: 8px 10px;
    margin-top: 14px;
    padding-top: 12px;
    border-top: 1px solid var(--separador);
  }
  .alerta { display: grid; grid-column: 1 / -1; grid-template-columns: subgrid; row-gap: 2px; font-size: 13px; }
  .alerta p { grid-column: 2; color: var(--tenue); }
  .ninguna { grid-column: 1 / -1; font-size: 13px; color: var(--tenue); }
</style>
