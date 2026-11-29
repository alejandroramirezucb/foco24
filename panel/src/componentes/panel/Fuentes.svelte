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
  import { cifra, hora } from "../../lib/formato.js";
  import { duracion, edad, vigencia } from "../../lib/fuentes.js";

  const proveedor = usarPanel().proveedor;

  let ahora = $state(Date.now());

  $effect(() => {
    const reloj = setInterval(() => (ahora = Date.now()), 1000);
    return () => clearInterval(reloj);
  });

  let estados = $derived(proveedor.fuentes.map((fuente) => ({ ...fuente, vigencia: vigencia(fuente, ahora) })));
  let problema = $derived(estados.some((fuente) => fuente.vigencia !== "al-dia"));
</script>

<Modulo titulo="Proveedor de datos" area="fuen" alerta={problema}>
  {#each estados as fuente (fuente.nombre)}
    <section class="fuente">
      <p class="cabeza">
        <span>{etiquetaDe(FUENTES, fuente.nombre)}</span>
        <Chip tono={fuente.vigencia === "al-dia" ? "ok" : "alerta"}>{VIGENCIAS[fuente.vigencia]}</Chip>
      </p>
      <dl>
        <Dato etiqueta="Última respuesta" disposicion="en-linea">
          {#if fuente.respuesta_en}<Cifra>{hora(fuente.respuesta_en)} · hace {duracion(edad(fuente.respuesta_en, ahora))}</Cifra>{:else}Sin respuesta{/if}
        </Dato>
        <Dato etiqueta="Responde cada" disposicion="en-linea">
          {#if fuente.intervalo_s === null}Falta una segunda respuesta{:else}<Cifra>{duracion(fuente.intervalo_s)}</Cifra>{/if}
          <span class="tenue">programado cada {duracion(fuente.cada_s)}</span>
        </Dato>
        <Dato etiqueta="Duración de la consulta" disposicion="en-linea"><Cifra>{cifra(fuente.duracion_ms, 0)} ms</Cifra></Dato>
        <Dato etiqueta="Recibido" disposicion="en-linea">{fuente.resumen}</Dato>
      </dl>
      {#if fuente.nombre === "generador"}<Calibracion />{/if}
    </section>
  {:else}
    <Vacio>Esperando el informe del proveedor, que lo repite cada minuto. Si no llega, arráncalo con <Codigo>python -m proveedor</Codigo>.</Vacio>
  {/each}
</Modulo>

<style>
  .fuente + .fuente { margin-top: 14px; padding-top: 14px; border-top: 1px solid var(--separador); }
  .cabeza { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 6px; font-weight: 700; }
  dl { display: grid; gap: 4px; }
  .tenue { font-weight: 400; color: var(--tenue); }
</style>
