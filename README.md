# Actividad: DASHboards y Plotly

## Integrantes

| Nombre | Matrícula |
|---|---|
| Jose Vazquez Fabian | A01712328 |
| Diego Karim Valenzuela Irigoyen | A01711543 |

## Descripción del proyecto

En este proyecto analizamos las centrales eléctricas del mundo con **Plotly** y armamos un dashboard con **Dash**. Usamos la *Global Power Plant Database* del World Resources Institute, que tiene cerca de 35,000 centrales de 167 países con su combustible, capacidad, ubicación y año de operación.

* **Notebook (`Actividad_Dashboards_Plotly.ipynb`):** carga y exploración del dataset, limpieza mínima, cuatro esquemas de color propios (monocromático, complementario, triádico y divergente) con su justificación, y 10 gráficas distintas (barras, treemap, mapa coroplético, mapa de puntos, histograma con rug, líneas, heatmap, dispersión, violín y sunburst). Cada gráfica tiene tooltips personalizados y, donde ayudan, anotaciones. Debajo de cada una explicamos qué muestra y qué concluimos.
* **Dashboard (`app.py`):** usa el mismo CSV, las mismas 10 gráficas y los mismos colores. Con un menú desplegable (`dcc.Dropdown`) se elige la gráfica, y un solo callback actualiza el título, la figura (`dcc.Graph`) y la descripción (`dcc.Markdown`).

## Dataset

**Global Power Plant Database** (World Resources Institute, v1.3.0)
🔗 https://www.kaggle.com/datasets/dianaddx/global-power-plant-database

El archivo que se usa es `GlobalPowerPlantDB.csv` y va dentro de la carpeta `data/`.

## Estructura del repositorio

```
.
├── README.md
├── requirements.txt
├── Actividad_Dashboards_Plotly.ipynb   # análisis exploratorio y las 10 gráficas
├── app.py                              # dashboard de Dash
└── data/
    └── GlobalPowerPlantDB.csv          # dataset descargado de Kaggle
```

## Cómo ejecutar

### Notebook en Google Colab
1. Abrir `Actividad_Dashboards_Plotly.ipynb` en Google Colab.
2. Subir `GlobalPowerPlantDB.csv` al panel de archivos de Colab (ícono de carpeta, a la izquierda).
3. Ejecutar todo: *Entorno de ejecución → Ejecutar todas*.

El notebook busca el CSV en `data/GlobalPowerPlantDB.csv` y, si no lo encuentra, en la carpeta actual. Así funciona igual en Colab que dentro del repositorio.

### Dashboard en local
```bash
pip install -r requirements.txt
python app.py
```
Después abrir http://127.0.0.1:8050 en el navegador. El comando se ejecuta desde la carpeta raíz del repositorio para que `app.py` encuentre `data/GlobalPowerPlantDB.csv`.
