<script>
  import { prefersReducedMotion } from "svelte/motion";
  import { fly } from "svelte/transition";
  import Modulo from "../ui/Modulo.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { COLUMNAS_HISTORIAL } from "../../lib/columnas.js";
  import { problemaDelRegistro } from "../../lib/registros.js";

  const panel = usarPanel();

  let cantidad = $derived(panel.filtrados.length);
  let nota = $derived(panel.filtroActivo ? `${cantidad} registros con los filtros` : `${cantidad} registros más recientes`);
  let tope = 0;

  $effect(() => {
    tope = Math.max(tope, panel.filtrados[0]?.id ?? 0);
  });

  const entrada = (evento) => ({ y: -4, opacity: 0.6, duration: evento.id > tope && !prefersReducedMotion.current ? 200 : 0 });
</script>

<Modulo titulo="Historial de datos y predicciones" {nota} area="hist">
  <div class="envoltura">
    <table>
      <thead>
        <tr>
          {#each COLUMNAS_HISTORIAL as columna (columna.titulo)}
            <th class={[`prioridad-${columna.prioridad}`, { numerica: columna.numerica }]} scope="col">
              {#if columna.corto}<span class="largo">{columna.titulo}</span><abbr class="corto" title={columna.titulo}>{columna.corto}</abbr>{:else}{columna.titulo}{/if}
            </th>
          {/each}
        </tr>
      </thead>
      <tbody>
        {#each panel.filtrados as evento (evento.id)}
          <tr in:fly={entrada(evento)}>
            {#each COLUMNAS_HISTORIAL as columna (columna.titulo)}
              <td class={[`prioridad-${columna.prioridad}`, { numerica: columna.numerica, texto: columna.texto, aviso: columna.aviso && problemaDelRegistro(evento) }]}>{columna.valor(evento)}</td>
            {/each}
          </tr>
        {:else}
          <tr><td class="sin-registros" colspan={COLUMNAS_HISTORIAL.length}>Sin registros para mostrar.</td></tr>
        {/each}
      </tbody>
    </table>
  </div>
</Modulo>

<style>
  .envoltura { max-height: 440px; overflow: auto; margin: 0 -8px; padding: 0 8px; }
  table { width: 100%; border-collapse: separate; border-spacing: 0; font-size: 14px; }
  th {
    position: sticky;
    top: 0;
    z-index: 1;
    padding: 8px 6px;
    background: var(--material-solido);
    border-bottom: 1px solid var(--contorno);
    font: 600 12px var(--texto);
    color: var(--tenue);
    text-align: center;
    vertical-align: bottom;
    text-wrap: balance;
    hyphens: auto;
  }
  td { padding: 7px 6px; border-bottom: 1px solid var(--separador); text-align: center; white-space: nowrap; }
  td.texto { white-space: normal; }
  td.numerica { font-family: var(--cifras); font-variant-numeric: tabular-nums; }
  .aviso { color: var(--alerta); font-weight: 600; }
  .sin-registros { color: var(--tenue); }
  .corto { display: none; text-decoration: none; }

  @media (max-width: 1440px) {
    .prioridad-4 { display: none; }
  }

  @media (max-width: 900px) {
    .prioridad-3 { display: none; }
  }

  @media (max-width: 600px) {
    table { font-size: 13px; }
    th, td { padding-inline: 5px; }
    .prioridad-2 { display: none; }
    .largo { display: none; }
    .corto { display: inline; }
  }

  @media (hover: hover) and (pointer: fine) {
    tbody tr:hover td { background: var(--relleno-fuerte); }
  }
</style>
