<script>
  import DatosRecibidos from "./DatosRecibidos.svelte";
  import Fuentes from "./Fuentes.svelte";
  import Sistema from "./Sistema.svelte";
  import Icono from "../ui/Icono.svelte";
  import { usarPanel } from "../../estado/contexto.js";

  const panel = usarPanel();

  let dialogo;
  let abierto = $state(false);
  let atencion = $derived(panel.conexion === "silencio" || panel.conexion === "reconectando");

  function abrir() {
    abierto = true;
    dialogo.showModal();
  }

  const cerrarDesdeFondo = (evento) => evento.target === dialogo && dialogo.close();
</script>

<button type="button" class="disparador" aria-haspopup="dialog" title="Estado del sistema y fuentes de datos" onclick={abrir}>
  <Icono nombre="actividad" tamano={18} />
  <span class="texto">Estado</span>
  {#if atencion}<span class="punto" aria-label="con problemas"></span>{/if}
</button>

<dialog bind:this={dialogo} aria-labelledby="titulo-estado" onclose={() => (abierto = false)} onclick={cerrarDesdeFondo}>
  <header>
    <h2 id="titulo-estado">Estado del sistema</h2>
    <button type="button" class="cerrar" aria-label="Cerrar" onclick={() => dialogo.close()}><Icono nombre="cerrar" tamano={18} /></button>
  </header>
  {#if abierto}
    <div class="contenido">
      <Sistema />
      <Fuentes />
      <DatosRecibidos />
    </div>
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
  .contenido { display: flex; flex-direction: column; gap: 12px; padding: 16px; overflow-y: auto; }

  @media (hover: hover) and (pointer: fine) {
    .disparador:hover, .cerrar:hover { background: var(--control-fuerte); }
  }

  @media (max-width: 600px) {
    .texto { display: none; }
    .disparador { width: 36px; padding: 0; justify-content: center; }
  }
</style>
