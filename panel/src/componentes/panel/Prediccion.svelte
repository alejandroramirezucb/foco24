<script>
  import Razones from "./Razones.svelte";
  import Chip from "../ui/Chip.svelte";
  import Codigo from "../ui/Codigo.svelte";
  import Modulo from "../ui/Modulo.svelte";
  import Vacio from "../ui/Vacio.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { ALERTAS, NIVELES, etiquetaDe } from "../../lib/etiquetas.js";
  import { fechaCorta, hora, porcentaje } from "../../lib/formato.js";
  import { problemaDelRegistro } from "../../lib/registros.js";

  const panel = usarPanel();

  let ultimo = $derived(panel.filtrados[0]);
  let titulo = $derived(panel.filtro.zona ? `Zona ${panel.filtro.zona}` : "Última predicción recibida");
  let nota = $derived(panel.filtro.zona ? "" : "Toca una zona del mapa para ver la suya");
</script>

<Modulo {titulo} {nota} area="pred" alerta={Boolean(ultimo && problemaDelRegistro(ultimo))}>
  {#if ultimo}
    <article class={["prediccion", ultimo.nivel]}>
      <p class="zona">
        {ultimo.provincia}
        <small>Zona {ultimo.zona} · para el {fechaCorta(ultimo.fecha)} · llegó a las {hora(ultimo.recibido_en)}</small>
      </p>
      <p class="numero">
        <strong>{porcentaje(ultimo.probabilidad)}</strong>
        <Chip tono={ultimo.nivel}>{NIVELES[ultimo.nivel]}</Chip>
      </p>
      <p class="porque">Lo que más pesó</p>
      <Razones razones={ultimo.razones} nivel={ultimo.nivel} />
      {#if ultimo.alertas.length}
        <p class="marcas">
          {#each ultimo.alertas as alerta (alerta.tipo)}
            <Chip tono={alerta.tipo === "deriva" ? "tinta" : "alerta"} titulo={alerta.mensaje}>
              {etiquetaDe(ALERTAS, alerta.tipo)}
            </Chip>
          {/each}
        </p>
      {/if}
    </article>
  {:else if panel.filtroActivo}
    <Vacio>Aún no hay predicciones para este filtro. El proveedor recorre todas las zonas en unos 15 minutos.</Vacio>
  {:else}
    <Vacio>Esperando el primer registro. Arranca <Codigo>python -m proveedor</Codigo>, o <Codigo>python -m proveedor --fuente sintetica</Codigo> para el generador.</Vacio>
  {/if}
</Modulo>

<style>
  .zona { font-size: 20px; font-weight: 700; line-height: 1.2; }
  .zona small { display: block; font-size: 13px; font-weight: 400; color: var(--tenue); }
  .numero { display: flex; align-items: baseline; flex-wrap: wrap; gap: 8px 14px; margin: 10px 0 14px; }
  .numero strong { font-size: 76px; font-weight: 800; line-height: 0.95; letter-spacing: -0.03em; }
  .alto .numero strong { color: var(--alto); }
  .porque { margin-bottom: 8px; font-size: 13px; font-weight: 700; color: var(--tenue); }
  .marcas { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }
</style>
