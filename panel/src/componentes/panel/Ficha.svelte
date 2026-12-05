<script>
  import Chip from "../ui/Chip.svelte";
  import Cifra from "../ui/Cifra.svelte";
  import { NIVELES, ORIGEN } from "../../lib/etiquetas.js";
  import { esGenerado } from "../../lib/registros.js";
  import { cifra, enumerar, fechaCorta, porcentaje } from "../../lib/formato.js";
  import { posicionEnCaja, rectanguloDe } from "../../lib/mapa.js";

  let { zona, caja, evento, focos = null, anterior = false } = $props();

  const LIMITE_SUPERIOR = 28;

  let posicion = $derived(posicionEnCaja(rectanguloDe(zona), caja));
  let debajo = $derived(posicion.arriba < LIMITE_SUPERIOR);
  let reparto = $derived(zona.provincias.length < 2 ? ""
    : `Abarca ${enumerar(zona.provincias.map((nombre, i) => `${nombre} (${cifra(zona.porcentajes[i], 2, true)} %)`))}`);
  let textoFocos = $derived(
    focos === null ? "" : focos === 0 ? "Sin focos detectados en las últimas 24 h"
      : `${focos} ${focos === 1 ? "foco detectado" : "focos detectados"} en las últimas 24 h`,
  );
</script>

<div
  class={["ficha", { debajo }]}
  style:--izquierda="{posicion.izquierda}%"
  style:top="{debajo ? posicion.abajo : posicion.arriba}%"
  aria-hidden="true"
>
  <p class="cabeza"><strong>{zona.provincia}</strong> <Cifra tenue>{zona.id}</Cifra></p>
  {#if evento}
    <p class="riesgo"><span class="cifra">{porcentaje(evento.probabilidad)}</span><Chip tono={evento.nivel}>{NIVELES[evento.nivel]}</Chip></p>
    <p class="detalle">Para el {fechaCorta(evento.fecha)}{anterior ? ", de un día anterior" : ""}</p>
    {#if esGenerado(evento)}<p class="detalle"><Chip tono="neutro">{ORIGEN.sintetica}</Chip></p>{/if}
  {:else}
    <p class="detalle">Todavía sin predicción</p>
  {/if}
  {#if textoFocos}<p class="detalle">{textoFocos}</p>{/if}
  {#if reparto}<p class="detalle reparto">{reparto}</p>{/if}
</div>

<style>
  .ficha {
    position: absolute;
    left: clamp(120px, var(--izquierda), calc(100% - 120px));
    z-index: 5;
    width: max-content;
    max-width: 240px;
    padding: 10px 12px;
    border: 1px solid var(--contorno);
    border-radius: var(--radio-control);
    background: var(--material-solido);
    box-shadow: var(--sombra-flotante);
    font-size: 13px;
    pointer-events: none;
    transform: translate(-50%, calc(-100% - 8px));
    animation: aparecer 140ms var(--salida);
  }
  .debajo { transform: translate(-50%, 8px); }
  .cabeza { display: flex; justify-content: space-between; gap: 12px; }
  .riesgo { display: flex; align-items: center; gap: 8px; margin: 6px 0 4px; }
  .riesgo .cifra { font: 800 24px/1 var(--texto); letter-spacing: -0.02em; }
  .detalle { color: var(--tenue); }
  .reparto { margin-top: 4px; padding-top: 4px; border-top: 1px solid var(--separador); }

  @keyframes aparecer { from { opacity: 0; } }
</style>
