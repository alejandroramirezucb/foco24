<script>
  import Calibracion from "./Calibracion.svelte";
  import Chip from "../ui/Chip.svelte";
  import Cifra from "../ui/Cifra.svelte";
  import Codigo from "../ui/Codigo.svelte";
  import Dato from "../ui/Dato.svelte";
  import Modulo from "../ui/Modulo.svelte";
  import Vacio from "../ui/Vacio.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { FUENTES, VIGENCIAS, etiquetaDe } from "../../lib/etiquetas.js";
  import { hora, milisegundos } from "../../lib/formato.js";
  import { duracion, edad, proxima, vigencia } from "../../lib/fuentes.js";

  const proveedor = usarPanel().proveedor;

  let ahora = $state(Date.now());

  $effect(() => {
    const reloj = setInterval(() => (ahora = Date.now()), 1000);
    return () => clearInterval(reloj);
  });

  let estados = $derived(proveedor.fuentes.map((fuente) => ({ ...fuente, vigencia: vigencia(fuente, ahora) })));
  let problema = $derived(estados.some((fuente) => fuente.vigencia !== "al-dia"));
  let nota = $derived(proveedor.sintetico ? "Muestra del entrenamiento" : "");
</script>

<Modulo titulo="Fuentes de datos" {nota} area="fuen" alerta={problema}>
  {#each estados as fuente (fuente.nombre)}
    <section class="fuente">
      <p class="cabeza">
        <span>{etiquetaDe(FUENTES, fuente.nombre)}</span>
        <Chip tono={fuente.vigencia === "al-dia" ? "neutro" : "alerta"}>{VIGENCIAS[fuente.vigencia]}</Chip>
      </p>
      <p class="resumen">
        {#if fuente.respuesta_en}Respondió hace {duracion(edad(fuente.respuesta_en, ahora))}{:else}Sin respuesta{/if}
        <span class="tenue">· consulta cada {duracion(fuente.cada_s)}</span>
      </p>
      <details>
        <summary>Detalle</summary>
        <dl>
          <Dato etiqueta="Recibido" disposicion="en-linea">{fuente.resumen}</Dato>
          <Dato etiqueta="Última respuesta" disposicion="en-linea">
            {#if fuente.respuesta_en}<Cifra>{hora(fuente.respuesta_en)}</Cifra>{:else}Sin respuesta{/if}
          </Dato>
          <Dato etiqueta="Próxima consulta" disposicion="en-linea">en {duracion(proxima(fuente, ahora))}</Dato>
          {#if fuente.intervalo_s !== null}
            <Dato etiqueta="Intervalo real" disposicion="en-linea">cada <Cifra>{duracion(fuente.intervalo_s)}</Cifra></Dato>
          {/if}
          <Dato etiqueta="Duración de la consulta" disposicion="en-linea"><Cifra>{milisegundos(fuente.duracion_ms)}</Cifra></Dato>
        </dl>
      </details>
      {#if fuente.nombre === "generador"}<Calibracion />{/if}
    </section>
  {:else}
    <Vacio>Esperando el informe del proveedor, que lo repite cada minuto. Si no llega, arráncalo con <Codigo>python -m proveedor</Codigo>.</Vacio>
  {/each}
</Modulo>

<style>
  .fuente + .fuente { margin-top: 14px; padding-top: 14px; border-top: 1px solid var(--separador); }
  .cabeza { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 2px; font-weight: 700; }
  .resumen { font-size: 14px; }
  details { margin-top: 6px; }
  summary { width: fit-content; font-size: 13px; color: var(--tenue); cursor: pointer; }
  dl { display: grid; gap: 4px; margin-top: 6px; }
  .tenue { font-weight: 400; color: var(--tenue); }
</style>
