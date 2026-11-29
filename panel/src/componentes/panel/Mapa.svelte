<script>
  import Leyenda from "./Leyenda.svelte";
  import Tesela from "./Tesela.svelte";
  import Modulo from "../ui/Modulo.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { fechaCorta } from "../../lib/formato.js";
  import { fechaVigente } from "../../lib/registros.js";

  const panel = usarPanel();

  let zonas = $derived(panel.config.zonas);
  let vigente = $derived(fechaVigente(panel.ultimos.values()));
  let anteriores = $derived([...panel.ultimos.values()].filter((evento) => evento.fecha !== vigente).length);
  let titulo = $derived(vigente ? `Zonas · probabilidad de foco para el ${fechaCorta(vigente)}` : "Zonas · probabilidad de foco");
  let nota = $derived(`${panel.ultimos.size - anteriores} de ${zonas.length} zonas con predicción para esa fecha`);

  function atenuada(zona, evento) {
    const { provincia, nivel } = panel.filtro;
    return Boolean((provincia && zona.provincia !== provincia) || (nivel && evento?.nivel !== nivel));
  }

  function elegir(zona) {
    const otraProvincia = panel.filtro.provincia && panel.filtro.provincia !== zona.provincia;
    panel.filtrar({ zona: panel.filtro.zona === zona.id ? "" : zona.id, ...(otraProvincia ? { provincia: "" } : {}) });
  }
</script>

<Modulo {titulo} {nota} area="mapa">
  <div class="mapa">
    {#each zonas as zona (zona.id)}
      {@const evento = panel.ultimos.get(zona.id)}
      <Tesela
        {zona}
        {evento}
        anterior={Boolean(evento && evento.fecha !== vigente)}
        reciente={panel.reciente?.zona === zona.id}
        elegida={panel.filtro.zona === zona.id}
        atenuada={atenuada(zona, evento)}
        alElegir={elegir}
      />
    {/each}
  </div>
  <Leyenda umbrales={panel.config.umbrales} anteriores={anteriores > 0} />
</Modulo>

<style>
  .mapa {
    display: grid;
    grid-template-columns: repeat(15, minmax(0, 1fr));
    grid-template-rows: repeat(14, auto);
    gap: 3px;
  }
</style>
