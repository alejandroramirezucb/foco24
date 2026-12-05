<script>
  import Ficha from "./Ficha.svelte";
  import Leyenda from "./Leyenda.svelte";
  import Territorio from "./Territorio.svelte";
  import Visor from "./Visor.svelte";
  import Modulo from "../ui/Modulo.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { fechaCorta } from "../../lib/formato.js";
  import { encuadre, focosPorZona } from "../../lib/mapa.js";
  import { fechaVigente } from "../../lib/registros.js";

  const panel = usarPanel();

  let senalada = $state(null);

  let zonas = $derived(panel.config.zonas);
  let focos = $derived(panel.proveedor.focos);
  let conFocos = $derived(Boolean(focos.actualizado_en));
  let conteos = $derived(focosPorZona(focos.puntos, zonas));
  let vigente = $derived(fechaVigente(panel.ultimos.values()));
  let anteriores = $derived([...panel.ultimos.values()].filter((evento) => evento.fecha !== vigente).length);
  let provincia = $derived(panel.filtro.provincia);
  let lugar = $derived(provincia ? ` en ${provincia}` : "");
  let titulo = $derived(vigente ? `Riesgo de fuego${lugar} para el ${fechaCorta(vigente)}` : `Riesgo de fuego${lugar}`);
  let nota = $derived([
    `${panel.ultimos.size - anteriores} de ${zonas.length} zonas calculadas`,
    ...(conFocos ? [`${focos.puntos.length} focos en 24 h`] : []),
  ].join(" · "));
  let caja = $derived(encuadre(zonas.filter((zona) => zona.provincias.includes(provincia))));
  let eventoSenalado = $derived(senalada && panel.ultimos.get(senalada.id));
</script>

<Modulo {titulo} {nota} area="mapa" llenar>
  <div class="centro">
    <Visor objetivo={caja}>
      {#snippet children(vista)}
        <Territorio caja={vista} {vigente} {conteos} puntos={focos.puntos} {conFocos} {senalada} alSenalar={(zona) => (senalada = zona)} />
        {#if senalada}
          <Ficha zona={senalada} caja={vista} evento={eventoSenalado} focos={conFocos ? (conteos.get(senalada.id) ?? 0) : null}
                 anterior={Boolean(eventoSenalado && eventoSenalado.fecha !== vigente)} />
        {/if}
      {/snippet}
    </Visor>
  </div>
  <Leyenda umbrales={panel.config.umbrales} anteriores={anteriores > 0} focos={conFocos} />
</Modulo>

<style>
  .centro { flex: 1; display: grid; align-content: center; }
</style>
