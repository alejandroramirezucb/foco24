<script>
  import BarraProgreso from "../ui/BarraProgreso.svelte";
  import Cifra from "../ui/Cifra.svelte";
  import { cifra, unidad } from "../../lib/formato.js";

  let { razones, nivel } = $props();

  let maximo = $derived(Math.max(...razones.map((razon) => Math.abs(razon.aporte)), 0.1));

  const tono = (aporte) => (aporte < 0 ? "tenue" : nivel === "alto" ? "alto" : "tinta");
  const efecto = (aporte) => (aporte >= 0 ? "Sube el riesgo" : "Baja el riesgo");
</script>

<ul class="razones" aria-label="Variables que más movieron la probabilidad">
  {#each razones as razon (razon.variable)}
    <li class="razon">
      <span>{razon.etiqueta} <span class="valor"><Cifra tenue>{cifra(razon.valor, 2)}</Cifra> <span class="unidad">{unidad(razon.unidad, razon.valor)}</span></span></span>
      <span class={["efecto", { sube: razon.aporte >= 0 }]} title="{cifra(razon.aporte, 2, true)} puntos">{efecto(razon.aporte)}</span>
      <span class="barra">
        <BarraProgreso valor={Math.abs(razon.aporte) / maximo} tono={tono(razon.aporte)} minimo={0.04} />
      </span>
    </li>
  {/each}
</ul>

<style>
  .razones { display: grid; gap: 8px; }
  .razon { display: grid; grid-template-columns: 1fr auto; gap: 2px 12px; font-size: 14px; }
  .valor { white-space: nowrap; }
  .unidad { color: var(--tenue); }
  .barra { grid-column: 1 / -1; }
  .efecto { font-size: 13px; color: var(--tenue); }
  .sube { font-weight: 700; color: var(--tinta); }
</style>
