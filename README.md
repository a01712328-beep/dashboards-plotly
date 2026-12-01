# Actividad: DASHboards y Plotly

## Integrantes

| Nombre | Matrícula |
|---|---|
| Jose Vazquez Fabian | A01712328 |
| Diego Karim Valenzuela Irigoyen | A01711543 |

## Descripción

Análisis de las centrales eléctricas del mundo con Plotly y un dashboard en Dash. El notebook incluye la exploración del dataset, cuatro esquemas de color (monocromático, complementario, triádico y divergente) y 10 gráficas con su interpretación. El dashboard muestra las mismas 10 gráficas: se elige una en el dropdown y se actualizan el título, la gráfica y la descripción.

## Dataset

Global Power Plant Database (World Resources Institute, v1.3.0):
https://www.kaggle.com/datasets/dianaddx/global-power-plant-database

## Estructura

```
README.md
requirements.txt
Actividad_Dashboards_Plotly.ipynb   # notebook con el análisis y las 10 gráficas
app.py                              # dashboard
data/GlobalPowerPlantDB.csv         # dataset
```

## Cómo ejecutar

**Notebook:** abrirlo en Google Colab, subir `GlobalPowerPlantDB.csv` al panel de archivos y ejecutar todas las celdas.

**Dashboard:** desde la carpeta del repositorio:

```bash
pip install -r requirements.txt
python app.py
```

Luego abrir http://127.0.0.1:8050 en el navegador.
