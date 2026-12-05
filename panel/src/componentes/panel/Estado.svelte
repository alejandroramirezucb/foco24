<script>
  import DatosRecibidos from "./DatosRecibidos.svelte";
  import Fuentes from "./Fuentes.svelte";
  import Sistema from "./Sistema.svelte";
  import Cajon from "../ui/Cajon.svelte";
  import { usarPanel } from "../../estado/contexto.js";

  const panel = usarPanel();

  let atencion = $derived(panel.conexion === "silencio" || panel.conexion === "reconectando");
</script>

<Cajon titulo="Estado del sistema" etiqueta="Estado" icono="actividad" ayuda="Estado del sistema y fuentes de datos" {atencion}>
  <Sistema />
  <Fuentes />
  <DatosRecibidos />
</Cajon>
