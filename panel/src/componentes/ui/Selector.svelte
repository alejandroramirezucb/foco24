<script>
  import { fade, scale } from "svelte/transition";
  import { cubicOut } from "svelte/easing";
  import { prefersReducedMotion } from "svelte/motion";
  import Campo from "./Campo.svelte";
  import Icono from "./Icono.svelte";
  import { alTocarFuera } from "../../lib/adjuntos.js";
  import { confirma, navegar } from "../../lib/teclas.js";

  let { etiqueta, opciones, valor, alCambiar } = $props();

  const id = $props.id();
  let abierto = $state(false);
  let activo = $state(0);
  let disparador;
  let elegida = $derived(opciones.find((opcion) => opcion.valor === valor) ?? opciones[0]);

  function abrir() {
    activo = Math.max(0, opciones.findIndex((opcion) => opcion.valor === valor));
    abierto = true;
  }

  function elegir(indice) {
    alCambiar(opciones[indice].valor);
    abierto = false;
    disparador.focus();
  }

  function teclado(evento) {
    if (evento.key === "Tab" || evento.key === "Escape") return (abierto = false);
    const destino = navegar(evento.key, activo, opciones.length);
    if (destino === null && !confirma(evento.key)) return;
    evento.preventDefault();
    if (!abierto) abrir();
    else if (destino === null) elegir(activo);
    else activo = destino;
  }
</script>

<Campo {etiqueta} id="{id}-etiqueta">
  <div class="selector" {@attach alTocarFuera(() => (abierto = false))}>
    <button
      bind:this={disparador}
      type="button"
      class="disparador"
      role="combobox"
      aria-haspopup="listbox"
      aria-expanded={abierto}
      aria-controls="{id}-lista"
      aria-labelledby="{id}-etiqueta {id}-valor"
      aria-activedescendant={abierto ? `${id}-${activo}` : undefined}
      onclick={() => (abierto ? (abierto = false) : abrir())}
      onkeydown={teclado}
    >
      <span id="{id}-valor">{elegida.texto}</span>
      <Icono nombre="chevron" tamano={12} />
    </button>
    {#if abierto}
      <ul class="lista" id="{id}-lista" role="listbox" tabindex="-1" aria-labelledby="{id}-etiqueta" onkeydown={teclado}
          in:scale={{ start: 0.96, duration: prefersReducedMotion.current ? 0 : 160, easing: cubicOut }}
          out:fade={{ duration: prefersReducedMotion.current ? 0 : 90 }}>
        {#each opciones as opcion, i (opcion.valor)}
          <li id="{id}-{i}" role="option" aria-selected={opcion.valor === valor} class={{ activa: i === activo }}
              onpointerenter={() => (activo = i)} onclick={() => elegir(i)} onkeydown={teclado}>
            <span class={["marca", { visible: opcion.valor === valor }]}><Icono nombre="check" /></span>{opcion.texto}
          </li>
        {/each}
      </ul>
    {/if}
  </div>
</Campo>

<style>
  .selector { position: relative; }
  .disparador {
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    width: 100%; min-width: 220px; min-height: 36px; padding: 0 12px;
    border: 1px solid var(--control-borde); border-radius: var(--radio-control);
    background: var(--control); font-size: 14px; cursor: pointer;
    transition: background-color 150ms ease, transform 140ms var(--salida);
  }
  .disparador:active { transform: scale(0.98); }
  .disparador[aria-expanded="true"] { background: var(--control-fuerte); }
  .lista {
    position: absolute; top: calc(100% + 6px); left: 0; z-index: 40;
    min-width: 100%; max-height: 320px; overflow: auto; padding: 6px; outline: none;
    border: 1px solid var(--contorno); border-radius: 14px;
    background: var(--material-solido);
    box-shadow: inset 0 1px 0 var(--brillo), var(--sombra-flotante); transform-origin: top left;
  }
  li { display: flex; align-items: center; gap: 8px; padding: 7px 10px; border-radius: 8px; font-size: 14px; white-space: nowrap; cursor: pointer; }
  .marca { display: inline-flex; opacity: 0; }
  .visible { opacity: 1; }
  .activa { background: var(--relleno-fuerte); }
  @media (hover: hover) and (pointer: fine) { .disparador:hover { background: var(--control-fuerte); } }
  @media (max-width: 600px) { .disparador { min-width: 0; } }
  @media (pointer: coarse) { .disparador { min-height: 44px; } li { padding-block: 11px; } }
</style>
