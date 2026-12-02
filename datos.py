import random
import pandas as pd
from datetime import datetime, timedelta


def generar_datos(n=30):
    ahora = datetime.now()
    filas = []
    for i in range(n):
        filas.append({
            "hora": ahora - timedelta(minutes=(n - i)),
            "temperatura": round(random.uniform(18, 35), 1),
            "humedad": round(random.uniform(30, 90), 1),
            "co2": random.randint(400, 1500),
        })
    return pd.DataFrame(filas)