<script>
  import Chip from "../ui/Chip.svelte";
  import Cifra from "../ui/Cifra.svelte";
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
  let nota = $derived(ultimo ? `Zona ${ultimo.zona} · ${hora(ultimo.recibido_en)}` : "");
  let cantidad = $derived(grupos.reduce((suma, grupo) => suma + grupo.variables.length, 0));
</script>

<Modulo titulo="Datos del último registro" {nota} area="dato" alerta={marcadas.size > 0}>
  {#if ultimo}
    <details open={marcadas.size > 0}>
      <summary>Ver las {cantidad} variables que recibió el modelo</summary>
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
  summary { width: fit-content; font-size: 14px; color: var(--tenue); cursor: pointer; }
  details[open] summary { margin-bottom: 10px; }
  .grupos { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px 32px; align-items: start; }
  table { width: 100%; border-collapse: collapse; font-size: 14px; }
  caption { padding-bottom: 4px; text-align: left; font-size: 12px; font-weight: 700; }
  tr + tr { border-top: 1px solid var(--separador); }
  th { padding: 5px 8px 5px 0; text-align: left; font-weight: 400; color: var(--tenue); }
  td { padding: 5px 0; text-align: right; font-weight: 600; white-space: nowrap; }
  .unidad { font-weight: 400; color: var(--tenue); }
  .marca { width: 1%; padding-left: 8px; }
</style>
