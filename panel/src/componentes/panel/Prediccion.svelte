<script>
  import Razones from "./Razones.svelte";
  import Chip from "../ui/Chip.svelte";
  import Cifra from "../ui/Cifra.svelte";
  import Codigo from "../ui/Codigo.svelte";
  import Modulo from "../ui/Modulo.svelte";
  import Vacio from "../ui/Vacio.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { ALERTAS, NIVELES, etiquetaDe } from "../../lib/etiquetas.js";
  import { coordenadas, enumerar, fechaCorta, hora, numeroRegistro, porcentaje } from "../../lib/formato.js";
  import { problemaDelRegistro } from "../../lib/registros.js";

  const panel = usarPanel();

  let ultimo = $derived(panel.filtrados[0]);
  let otras = $derived(ultimo ? panel.provinciasDe(ultimo).filter((nombre) => nombre !== ultimo.provincia) : []);
  let titulo = $derived(panel.filtro.zona ? `Última predicción de ${panel.filtro.zona}` : "Última predicción");
</script>

<Modulo {titulo} area="pred" alerta={Boolean(ultimo && problemaDelRegistro(ultimo))}>
  {#if ultimo}
    <article class={["prediccion", ultimo.nivel]}>
      <p class="cabeza">
        <Cifra>N.º {numeroRegistro(ultimo.id)} · {hora(ultimo.recibido_en)}</Cifra>
        <span>para el {fechaCorta(ultimo.fecha)}</span>
      </p>
      <p class="zona">
        {ultimo.provincia}
        <small>Zona {ultimo.zona} · {coordenadas(ultimo.latitud, ultimo.longitud)}{#if otras.length} · también {enumerar(otras)}{/if}</small>
      </p>
      <p class="numero">
        <strong>{porcentaje(ultimo.probabilidad)}</strong>
        <Chip tono={ultimo.nivel}>{NIVELES[ultimo.nivel]}</Chip>
      </p>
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
    <Vacio>Ningún registro coincide con los filtros elegidos.</Vacio>
  {:else}
    <Vacio>Esperando el primer registro. Arranca <Codigo>python -m proveedor</Codigo>, o <Codigo>python -m proveedor --fuente sintetica</Codigo> para el generador.</Vacio>
  {/if}
</Modulo>

<style>
  .cabeza { display: flex; justify-content: space-between; gap: 12px; font-size: 13px; color: var(--tenue); }
  .zona { margin-top: 6px; font-size: 20px; font-weight: 700; line-height: 1.2; }
  .zona small { display: block; font-size: 13px; font-weight: 400; color: var(--tenue); }
  .numero { display: flex; align-items: baseline; flex-wrap: wrap; gap: 8px 14px; margin: 10px 0 14px; }
  .numero strong { font-size: 76px; font-weight: 800; line-height: 0.95; letter-spacing: -0.03em; }
  .alto .numero strong { color: var(--alto); }
  .marcas { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }
</style>
