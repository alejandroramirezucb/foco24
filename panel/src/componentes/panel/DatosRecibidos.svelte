<script>
  import Chip from "../ui/Chip.svelte";
  import Cifra from "../ui/Cifra.svelte";
  import Icono from "../ui/Icono.svelte";
  import Modulo from "../ui/Modulo.svelte";
  import Vacio from "../ui/Vacio.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { ALERTAS } from "../../lib/etiquetas.js";
  import { cifra, hora, unidad } from "../../lib/formato.js";
  import { agrupar } from "../../lib/variables.js";

  const panel = usarPanel();

  let grupos = $derived(agrupar(panel.config.variables));
  let ultimo = $derived(panel.filtrados[0]);
  let marcadas = $derived(new Map(
    (ultimo?.alertas ?? []).filter((alerta) => alerta.tipo !== "deriva")
      .flatMap((alerta) => alerta.variables.map((variable) => [variable, alerta.tipo])),
  ));
  let nota = $derived(ultimo ? `Zona ${ultimo.zona} | ${hora(ultimo.recibido_en)}` : "");
  let cantidad = $derived(grupos.reduce((suma, grupo) => suma + grupo.variables.length, 0));
  let abierto = $state(false);
</script>

<Modulo titulo="Datos del último registro" {nota} area="dato" alerta={marcadas.size > 0}>
  {#if ultimo}
    <details bind:open={abierto}>
      <summary>
        <Icono nombre="chevron" />{abierto ? "Ocultar" : "Ver"} las {cantidad} variables
        {#if marcadas.size}<Chip tono="alerta">{marcadas.size} con alerta</Chip>{/if}
      </summary>
      <div class="grupos">
        {#each grupos as grupo (grupo.titulo)}
          <table>
            <caption>{grupo.titulo}</caption>
            <tbody>
              {#each grupo.variables as variable (variable.nombre)}
                <tr>
                  <th scope="row">{variable.etiqueta}</th>
                  <td><Cifra>{cifra(ultimo.datos[variable.nombre], 2)}</Cifra> <span class="unidad">{unidad(variable.unidad, ultimo.datos[variable.nombre])}</span></td>
                  <td class="marca">
                    {#if marcadas.has(variable.nombre)}<Chip tono="alerta">{ALERTAS[marcadas.get(variable.nombre)]}</Chip>{/if}
                  </td>
                </tr>
              {/each}
            </tbody>
          </table>
        {/each}
      </div>
    </details>
  {:else}
    <Vacio>Todavía no llegó ningún registro.</Vacio>
  {/if}
</Modulo>

<style>
  summary {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    min-height: 36px;
    padding: 0 12px;
    border: 1px solid var(--control-borde);
    border-radius: var(--radio-control);
    background: var(--control);
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    list-style: none;
  }
  summary::-webkit-details-marker { display: none; }
  summary :global(svg) { transform: rotate(-90deg); transition: transform 160ms var(--salida); }
  details[open] summary :global(svg) { transform: none; }
  details[open] summary { margin-bottom: 14px; }
  .grupos { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 250px), 1fr)); gap: 12px; align-items: start; }
  table { width: 100%; border-collapse: collapse; font-size: 14px; }
  caption { padding: 0 0 6px; text-align: left; font-size: 13px; font-weight: 700; }
  tr + tr { border-top: 1px solid var(--separador); }
  th { padding: 6px 8px 6px 0; text-align: left; font-weight: 400; color: var(--tenue); }
  td { padding: 6px 0; text-align: right; font-weight: 600; white-space: nowrap; }
  .unidad { font-weight: 400; color: var(--tenue); }
  .marca { width: 1%; padding-left: 8px; }
  .marca:empty { padding: 0; }

  @media (pointer: coarse) { summary { min-height: 44px; } }
  @media (hover: hover) and (pointer: fine) { summary:hover { background: var(--control-fuerte); } }
</style>
