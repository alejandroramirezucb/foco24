<script>
  import Icono from "./Icono.svelte";

  let { titulo, etiqueta, icono, ayuda, atencion = false, destacado = false, children } = $props();

  const id = $props.id();
  let dialogo;
  let abierto = $state(false);

  function abrir() {
    abierto = true;
    dialogo.showModal();
  }

  const cerrarDesdeFondo = (evento) => evento.target === dialogo && dialogo.close();
</script>

<button type="button" class={["disparador", { destacado }]} aria-haspopup="dialog" title={ayuda} onclick={abrir}>
  <Icono nombre={icono} tamano={18} />
  <span class="texto">{etiqueta}</span>
  {#if atencion}<span class="punto" aria-label="con problemas"></span>{/if}
</button>

<dialog bind:this={dialogo} aria-labelledby="{id}-titulo" onclose={() => (abierto = false)} onclick={cerrarDesdeFondo}>
  <header>
    <h2 id="{id}-titulo">{titulo}</h2>
    <button type="button" class="cerrar" aria-label="Cerrar" onclick={() => dialogo.close()}><Icono nombre="cerrar" tamano={18} /></button>
  </header>
  {#if abierto}
    <div class="contenido">{@render children()}</div>
  {/if}
</dialog>

<style>
  .disparador, .cerrar {
    position: relative;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    height: 36px;
    padding: 0 12px;
    border: 1px solid var(--control-borde);
    border-radius: var(--radio-control);
    background: var(--control);
    color: var(--tinta);
    font-weight: 600;
    cursor: pointer;
    transition: background-color 150ms ease, transform 140ms var(--salida);
  }
  .disparador:active, .cerrar:active { transform: scale(0.95); }
  .destacado { border-color: var(--foco); background: color-mix(in oklch, var(--foco) 14%, var(--control)); }
  .cerrar { width: 36px; padding: 0; justify-content: center; }
  .punto { position: absolute; top: -3px; right: -3px; width: 10px; height: 10px; border-radius: 50%; background: var(--alerta); box-shadow: 0 0 0 2px var(--lienzo); }

  dialog {
    width: min(520px, 100vw);
    max-width: 100vw;
    height: 100dvh;
    max-height: 100dvh;
    margin: 0 0 0 auto;
    padding: 0;
    border: 0;
    border-left: 1px solid var(--contorno);
    background: var(--lienzo);
    color: var(--tinta);
    box-shadow: var(--sombra-flotante);
    overflow: hidden;
    overscroll-behavior: contain;
  }
  dialog[open] {
    display: flex;
    flex-direction: column;
    transition: transform 260ms var(--salida);
    @starting-style { transform: translateX(100%); }
  }
  dialog::backdrop { background: oklch(0 0 0 / 0.35); }
  header { display: flex; align-items: center; justify-content: space-between; padding: 14px 18px; border-bottom: 1px solid var(--contorno); }
  h2 { font-size: 17px; font-weight: 750; }
  .contenido { flex: 1; min-height: 0; display: flex; flex-direction: column; gap: 12px; padding: 16px; overflow-y: auto; overscroll-behavior: contain; }
  :global(html:has(dialog:modal)) { overflow: hidden; }

  @media (hover: hover) and (pointer: fine) {
    .disparador:hover, .cerrar:hover { background: var(--control-fuerte); }
  }

  @media (max-width: 600px) {
    .texto { display: none; }
    .disparador { width: 36px; padding: 0; justify-content: center; }
  }
</style>
