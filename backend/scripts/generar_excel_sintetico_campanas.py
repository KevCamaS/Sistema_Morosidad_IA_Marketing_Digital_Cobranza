# -*- coding: utf-8 -*-
"""Generate synthetic Excel for fair demo (campaign results)."""
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data" / "campanas_resultados_sinteticos.xlsx"

rows = []
zonas = ["CENTRO", "SAN JOSE", "VILLA", "PAMPA", "CERRO AZUL", "IMPERIAL"]
canales = ["whatsapp", "sms", "email"]
for i in range(1, 121):
    riesgo = "ALTO" if i % 3 == 0 else ("MEDIO" if i % 3 == 1 else "BAJO")
    canal = canales[i % 3]
    abierto = i % 4 != 0
    resp = abierto and i % 5 == 0
    pago = resp and i % 7 == 0
    rows.append(
        {
            "id_campana": f"SYN{(i % 4) + 1:02d}",
            "contribuyente_id": 1000 + i,
            "nombre_sintetico": f"Contribuyente Sintetico {i}",
            "zona": zonas[i % len(zonas)],
            "nivel_riesgo": riesgo,
            "canal": canal,
            "deuda_referencial": round(80 + (i * 17.3) % 2200, 2),
            "abierto": abierto,
            "respondio": resp,
            "pago_registrado": pago,
            "origen_datos": "SINTETICO",
        }
    )

df = pd.DataFrame(rows)
OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_excel(OUT, index=False)
print("OK", OUT, "filas", len(df))
