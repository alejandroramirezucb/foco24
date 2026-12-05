<script>
  import Calibracion from "./Calibracion.svelte";
  import Efecto from "./Efecto.svelte";
  import Cajon from "../ui/Cajon.svelte";
  import { usarPanel } from "../../estado/contexto.js";

  const proveedor = usarPanel().proveedor;
</script>

{#if proveedor.sintetico}
  <Cajon titulo="Generador de datos" etiqueta="Generador" icono="ajustes" ayuda="Elegir qué datos inventa el generador">
    <Calibracion />
    <Efecto />
  </Cajon>
{/if}
