<script>
  import { cubicOut } from "svelte/easing";
  import { Tween, prefersReducedMotion } from "svelte/motion";
  import Icono from "../ui/Icono.svelte";
  import { CAJA, ampliar, desplazar } from "../../lib/mapa.js";

  let { objetivo, children } = $props();

  const PASO = 1.5;
  const RUEDA = 1.2;
  const UMBRAL_PX = 4;

  let destino = $state(CAJA);
  let lamina;
  let arrastre = null;
  let movido = false;
  const vista = new Tween(CAJA, { easing: cubicOut });

  $effect(() => {
    destino = objetivo;
  });

  $effect(() => {
    vista.set(destino, { duration: prefersReducedMotion.current ? 0 : 300 });
  });

  let acercado = $derived(destino.ancho < CAJA.ancho - 0.5);

  function punto(evento) {
    const rect = lamina.getBoundingClientRect();
    return { x: destino.x + ((evento.clientX - rect.left) / rect.width) * destino.ancho, y: destino.y + ((evento.clientY - rect.top) / rect.height) * destino.alto };
  }

  const centro = () => ({ x: destino.x + destino.ancho / 2, y: destino.y + destino.alto / 2 });

  function rueda(evento) {
    evento.preventDefault();
    destino = ampliar(destino, evento.deltaY < 0 ? RUEDA : 1 / RUEDA, punto(evento));
  }

  function bajar(evento) {
    if (!acercado || evento.button !== 0) return;
    arrastre = { x: evento.clientX, y: evento.clientY };
    movido = false;
  }

  function mover(evento) {
    if (!arrastre) return;
    const dx = evento.clientX - arrastre.x;
    const dy = evento.clientY - arrastre.y;
    if (!movido && Math.hypot(dx, dy) < UMBRAL_PX) return;
    if (!movido) lamina.setPointerCapture(evento.pointerId);
    movido = true;
    const escala = destino.ancho / lamina.getBoundingClientRect().width;
    destino = desplazar(destino, -dx * escala, -dy * escala);
    arrastre = { x: evento.clientX, y: evento.clientY };
  }

  function soltarClic(evento) {
    if (movido) evento.stopPropagation();
    movido = false;
  }
</script>

<div class="visor">
<div class={["lamina", { acercado, arrastrando: movido }]} style:--proporcion={CAJA.ancho / CAJA.alto} bind:this={lamina}
     onwheel={rueda} onpointerdown={bajar} onpointermove={mover} onpointerup={() => (arrastre = null)}
     onpointercancel={() => (arrastre = null)} onclickcapture={soltarClic}>
  {@render children(vista.current)}
</div>
  <div class="controles" role="group" aria-label="Acercar o alejar el mapa">
    <button type="button" aria-label="Acercar" onclick={() => (destino = ampliar(destino, PASO, centro()))}><Icono nombre="mas" /></button>
    <button type="button" aria-label="Alejar" disabled={!acercado} onclick={() => (destino = ampliar(destino, 1 / PASO, centro()))}><Icono nombre="menos" /></button>
    <button type="button" aria-label="Ver todo el departamento" disabled={!acercado} onclick={() => (destino = CAJA)}><Icono nombre="encuadrar" /></button>
  </div>
</div>

<style>
  .visor { position: relative; }
  .lamina { position: relative; width: min(100%, max(380px, (100dvh - 220px) * var(--proporcion))); margin-inline: auto; }
  .acercado { overflow: hidden; border-radius: var(--radio-control); cursor: grab; touch-action: none; }
  .arrastrando { cursor: grabbing; }
  .controles { position: absolute; top: 8px; right: 8px; z-index: 2; display: grid; overflow: hidden; border: 1px solid var(--control-borde); border-radius: var(--radio-control); background: var(--material-solido); box-shadow: var(--sombra); }
  button { display: grid; place-items: center; width: 36px; height: 36px; border: 0; background: none; color: var(--tinta); cursor: pointer; transition: background-color 150ms ease; }
  button + button { border-top: 1px solid var(--separador); }
  button:disabled { color: var(--tenue); opacity: 0.5; cursor: default; }
  button:active:not(:disabled) { background: var(--control-fuerte); }

  @media (hover: hover) and (pointer: fine) {
    button:hover:not(:disabled) { background: var(--control); }
  }

  @media (pointer: coarse) {
    button { width: 44px; height: 44px; }
  }
</style>
