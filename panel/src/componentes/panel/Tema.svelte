<script>
  import Icono from "../ui/Icono.svelte";
  import { contrario, guardarTema, leerTema, temaInicial } from "../../lib/tema.js";

  let tema = $state(temaInicial(leerTema(), matchMedia("(prefers-color-scheme: dark)").matches));
  let oscuro = $derived(tema === "oscuro");

  $effect(() => {
    document.documentElement.dataset.tema = tema;
  });

  function alternar() {
    tema = contrario(tema);
    guardarTema(tema);
  }
</script>

<button type="button" class="tema" aria-label="Modo oscuro" aria-pressed={oscuro} title={oscuro ? "Cambiar a modo claro" : "Cambiar a modo oscuro"} onclick={alternar}>
  <Icono nombre={oscuro ? "sol" : "luna"} tamano={18} />
</button>

<style>
  .tema {
    display: grid;
    place-items: center;
    width: 36px;
    height: 36px;
    border: 1px solid var(--control-borde);
    border-radius: var(--radio-control);
    background: var(--control);
    color: var(--tinta);
    cursor: pointer;
    transition: background-color 150ms ease, transform 140ms var(--salida);
  }
  .tema:active { transform: scale(0.95); }

  @media (hover: hover) and (pointer: fine) {
    .tema:hover { background: var(--control-fuerte); }
  }
</style>
