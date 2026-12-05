<script>
  import { untrack } from "svelte";
  import Chip from "../ui/Chip.svelte";
  import Cifra from "../ui/Cifra.svelte";
  import Vacio from "../ui/Vacio.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { ALERTAS, NIVELES_CORTOS, etiquetaDe } from "../../lib/etiquetas.js";
  import { hora, porcentaje } from "../../lib/formato.js";
  import { contarNiveles, posteriores } from "../../lib/registros.js";

  const MUESTRA = 20;
  const panel = usarPanel();
  const generador = panel.generador;

  let desde = $state(null);
  let muestra = $derived(posteriores(panel.recientes, desde, MUESTRA));

  $effect(() => {
    if (generador.cambios) desde = untrack(() => panel.recientes[0]?.id ?? 0);
  });
  let cuentas = $derived(contarNiveles(muestra));
</script>

<section class="resultado" aria-labelledby="titulo-efecto">
  <h3 id="titulo-efecto">Lo que predice el modelo</h3>
  {#if muestra.length}
    <div class="barra" role="img" aria-label="De {muestra.length} registros: {cuentas.alto} en alto, {cuentas.medio} en medio y {cuentas.bajo} en bajo">
      {#each ["alto", "medio", "bajo"] as nivel (nivel)}
        <span data-nivel={nivel} style:flex-grow={cuentas[nivel]}></span>
      {/each}
    </div>
    <p class="cuentas">
      {desde === null ? `Últimos ${muestra.length}` : `Desde tu último cambio, ${muestra.length}`}:
      {#each ["alto", "medio", "bajo"] as nivel (nivel)}
        <span><i data-nivel={nivel}></i><Cifra fuerte>{cuentas[nivel]}</Cifra> {NIVELES_CORTOS[nivel].toLowerCase()}</span>
      {/each}
    </p>
    <ol>
      {#each muestra.slice(0, 5) as evento (evento.id)}
        <li>
          <Cifra tenue>{hora(evento.recibido_en)}</Cifra>
          <span class="zona">{evento.zona} <small>{evento.provincia}</small></span>
          {#each evento.alertas as alerta (alerta.tipo)}<Chip tono={alerta.tipo === "deriva" ? "tinta" : "alerta"} titulo={alerta.mensaje}>{etiquetaDe(ALERTAS, alerta.tipo)}</Chip>{/each}
          <Cifra fuerte>{porcentaje(evento.probabilidad)}</Cifra>
          <Chip tono={evento.nivel}>{NIVELES_CORTOS[evento.nivel]}</Chip>
        </li>
      {/each}
    </ol>
  {:else}
    <Vacio>
      {desde === null ? "Aquí aparecen los registros apenas el generador envíe el primero."
                      : "Esperando el primer registro con el nuevo ajuste. Llega en unos segundos."}
    </Vacio>
  {/if}
</section>

<style>
  .resultado { display: grid; gap: 10px; padding-top: 16px; border-top: 1px solid var(--separador); }
  h3 { font-size: 15px; font-weight: 700; }
  .barra { display: flex; height: 10px; overflow: hidden; border-radius: 999px; background: var(--relleno); }
  .barra span { flex-basis: 0; transition: flex-grow 400ms var(--salida); }
  .cuentas { display: flex; flex-wrap: wrap; gap: 4px 14px; font-size: 13px; color: var(--tenue); }
  .cuentas span { display: inline-flex; align-items: center; gap: 5px; color: var(--tinta); }
  i { width: 8px; height: 8px; border-radius: 50%; }
  [data-nivel="alto"] { background: var(--alto); }
  [data-nivel="medio"] { background: var(--medio); }
  [data-nivel="bajo"] { background: var(--bajo); }
  i[data-nivel="bajo"] { box-shadow: inset 0 0 0 1px var(--contorno); }
  ol { display: grid; margin: 0; padding: 0; list-style: none; }
  li { display: flex; align-items: center; gap: 8px; padding: 7px 0; font-size: 14px; }
  li + li { border-top: 1px solid var(--separador); }
  .zona { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-weight: 600; }
  small { font-weight: 400; color: var(--tenue); }
</style>
