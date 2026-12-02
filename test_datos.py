from datos import generar_datos


def test_generar_datos():
    df = generar_datos(10)
    assert len(df) == 10
    assert df["co2"].between(400, 1500).all()
    assert df["humedad"].between(30, 90).all()