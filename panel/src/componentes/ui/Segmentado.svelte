<script>
  import Campo from "./Campo.svelte";

  let { etiqueta, opciones, valor, alCambiar, enLinea = false } = $props();

  const id = $props.id();
  const PASOS = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 };
  let botones = $state([]);
  let indice = $derived(Math.max(0, opciones.findIndex((opcion) => opcion.valor === valor)));

  function flechas(evento) {
    const paso = PASOS[evento.key];
    if (!paso) return;
    evento.preventDefault();
    const siguiente = (indice + paso + opciones.length) % opciones.length;
    alCambiar(opciones[siguiente].valor);
    botones[siguiente].focus();
  }
</script>

<Campo {etiqueta} {enLinea} id="{id}-etiqueta">
  <div class="segmentado" role="radiogroup" aria-labelledby="{id}-etiqueta" style:--opciones={opciones.length}>
    <span class="indicador" style:transform={`translateX(${indice * 100}%)`} aria-hidden="true"></span>
    {#each opciones as opcion, i (opcion.valor)}
      <button
        bind:this={botones[i]}
        type="button"
        role="radio"
        aria-checked={opcion.valor === valor}
        tabindex={opcion.valor === valor ? 0 : -1}
        onclick={() => alCambiar(opcion.valor)}
        onkeydown={flechas}
      >
        {#if opcion.nivel}<i data-nivel={opcion.nivel} aria-hidden="true"></i>{/if}
        {opcion.texto}
      </button>
    {/each}
  </div>
</Campo>

<style>
  .segmentado {
    position: relative;
    display: grid;
    grid-template-columns: repeat(var(--opciones), minmax(0, 1fr));
    min-height: 36px;
    padding: 3px;
    border: 1px solid var(--control-borde);
    border-radius: var(--radio-control);
    background: var(--control-fuerte);
  }
  .indicador {
    position: absolute;
    inset: 3px auto 3px 3px;
    width: calc((100% - 6px) / var(--opciones));
    border-radius: 7px;
    background: var(--material-solido);
    box-shadow: var(--sombra-indicador);
    transition: transform 220ms var(--salida);
  }
  button {
    position: relative;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    padding: 0 12px;
    border: 0;
    background: none;
    font-size: 14px;
    font-weight: 600;
    color: var(--tenue);
    white-space: nowrap;
    cursor: pointer;
    transition: color 150ms ease;
  }
  button[aria-checked="true"] { color: var(--tinta); }
  @media (max-width: 420px) { button { padding: 0 6px; font-size: 13px; } }
  @media (pointer: coarse) { .segmentado { min-height: 44px; } }
  i { width: 8px; height: 8px; border-radius: 50%; }
  i[data-nivel="alto"] { background: var(--alto); }
  i[data-nivel="medio"] { background: var(--medio); }
  i[data-nivel="bajo"] { background: var(--bajo); box-shadow: inset 0 0 0 1px var(--contorno); }
</style>
