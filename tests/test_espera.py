from proveedor.espera import esperar


def test_la_espera_entre_envios_se_corta_apenas_cambia_la_calibracion():
    dormido = []
    avisos = iter([False, False, True])
    esperar(10, lambda: next(avisos), dormido.append, paso=0.5)
    assert sum(dormido) == 1.0


def test_sin_cambios_espera_el_intervalo_completo():
    dormido = []
    esperar(2.2, lambda: False, dormido.append, paso=0.5)
    assert round(sum(dormido), 6) == 2.2
