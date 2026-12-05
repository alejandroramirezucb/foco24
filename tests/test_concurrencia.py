import sys
import threading

from servicio.fuentes import EstadoFuente, Fuentes


def test_listar_fuentes_mientras_otro_hilo_registra_una_nueva_no_falla():
    previo = sys.getswitchinterval()
    sys.setswitchinterval(1e-4)
    fuentes, errores = Fuentes(), []

    def registrar(hilo):
        for numero in range(300):
            fuentes.registrar(EstadoFuente(nombre=f"f{hilo}-{numero}", estado="actualizada", duracion_ms=1, cada_s=60,
                                           resumen="", intento_en="2026-12-05T00:00:00Z"))

    def listar():
        for _ in range(600):
            try:
                fuentes.listar()
            except RuntimeError as error:
                errores.append(error)
                return

    hilos = [threading.Thread(target=registrar, args=(hilo,)) for hilo in range(3)]
    hilos += [threading.Thread(target=listar) for _ in range(3)]
    try:
        [hilo.start() for hilo in hilos]
        [hilo.join() for hilo in hilos]
    finally:
        sys.setswitchinterval(previo)
    assert errores == []
    assert len(fuentes.listar()) == 900
