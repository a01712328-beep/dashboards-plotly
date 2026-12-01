"""Dashboard: Centrales eléctricas del mundo (Global Power Plant Database).

Actividad: DASHboards y Plotly
Jose Vazquez Fabian - A01712328
Diego Karim Valenzuela Irigoyen - A01711543

Ejecutar con:  python app.py   y abrir http://127.0.0.1:8050
"""
import os
import numpy as np
import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output, callback

px.defaults.template = 'plotly_white'   # fondo limpio, como en las notas
px.defaults.width = 900
px.defaults.height = 520

# ---------------- Esquemas de color (los mismos del notebook)
# Monocromático: un solo tono (azul) de claro a oscuro -> magnitudes
MONOCROMATICO = ['#DEEBF7', '#ADCCEB', '#74A8DC', '#3B85CE', '#2966A3', '#1D4772', '#122E49']
# Complementario: azul y naranja, opuestos en el círculo cromático -> resaltar un caso contra el resto
COMPLEMENTARIO = {'Resto': '#2966A3', 'México': '#C9731D'}
# Triádico: tres tonos separados 120° (verde, ámbar, morado) -> las tres familias de combustible
TRIADICO = {'Renovable': '#159369', 'Fósil': '#B8800F', 'Otras': '#9346B9'}
# Divergente: los polos del triádico con un gris neutro al centro -> balance renovable vs fósil
DIVERGENTE = [TRIADICO['Fósil'], '#E0E0E0', TRIADICO['Renovable']]
orden_cat = {'categoria': list(TRIADICO)}   # mismo orden de categorías en todas las gráficas

# ---------------- Carga y limpieza (igual que en el notebook)
# La ruta se arma desde la carpeta de app.py, así funciona aunque se ejecute desde otra carpeta
ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'GlobalPowerPlantDB.csv')
plantas = pd.read_csv(ruta, low_memory=False)

columnas = ['country', 'country_long', 'name', 'capacity_mw', 'latitude', 'longitude',
            'primary_fuel', 'commissioning_year', 'generation_gwh_2019']
plantas = plantas[columnas].copy()

combustibles = {'Solar': 'Solar', 'Hydro': 'Hidroeléctrica', 'Wind': 'Eólica', 'Biomass': 'Biomasa',
                'Geothermal': 'Geotérmica', 'Wave and Tidal': 'Mareomotriz',
                'Coal': 'Carbón', 'Gas': 'Gas', 'Oil': 'Petróleo', 'Petcoke': 'Coque de petróleo',
                'Nuclear': 'Nuclear', 'Storage': 'Almacenamiento', 'Waste': 'Residuos',
                'Cogeneration': 'Cogeneración', 'Other': 'Otro'}
renovables = ['Solar', 'Hidroeléctrica', 'Eólica', 'Biomasa', 'Geotérmica', 'Mareomotriz']
fosiles = ['Carbón', 'Gas', 'Petróleo', 'Coque de petróleo']

plantas['combustible'] = plantas['primary_fuel'].map(combustibles)
plantas['categoria'] = np.where(plantas['combustible'].isin(renovables), 'Renovable',
                                np.where(plantas['combustible'].isin(fosiles), 'Fósil', 'Otras'))
plantas['anio'] = np.floor(plantas['commissioning_year']).astype('Int64')   # año entero de operación

# Etiquetas legibles, reutilizables con labels=etiquetas (como en las notas)
etiquetas = {'capacity_mw': 'Capacidad (MW)', 'capacidad_gw': 'Capacidad (GW)', 'country_long': 'País',
             'name': 'Central', 'combustible': 'Combustible', 'categoria': 'Categoría',
             'anio': 'Año de entrada en operación', 'generation_gwh_2019': 'Generación 2019 (GWh)',
             'factor_planta': 'Factor de planta', 'log_capacidad': 'Capacidad (MW, escala log)'}

# ---------------- Las 10 gráficas del notebook
# Gráfica 1
por_pais = plantas.groupby('country_long', as_index=False)['capacity_mw'].sum()
por_pais['capacidad_gw'] = por_pais['capacity_mw'] / 1000
top16 = por_pais.nlargest(16, 'capacidad_gw').sort_values('capacidad_gw')
top16['grupo'] = np.where(top16['country_long'] == 'Mexico', 'México', 'Resto')

fig1 = px.bar(top16, x='capacidad_gw', y='country_long', orientation='h', color='grupo',
              color_discrete_map=COMPLEMENTARIO, text_auto=',.0f',
              hover_data={'grupo': False, 'capacidad_gw': ':,.1f'}, labels=etiquetas,
              title='China y EE. UU. suman más capacidad que los otros 14 países juntos')
fig1.add_annotation(x=top16['capacidad_gw'].min() + 50, y='Mexico', text='México: lugar 16 del mundo',
                    showarrow=True, arrowhead=2, ax=140, ay=0, font=dict(color=COMPLEMENTARIO['México']))
fig1.update_traces(textposition='outside')
fig1.update_layout(showlegend=False)

# Gráfica 2
fig2 = px.treemap(plantas, path=[px.Constant('Mundo'), 'categoria', 'combustible'], values='capacity_mw',
                  color='categoria', color_discrete_map={**TRIADICO, '(?)': '#D9D9D9'},
                  title='Casi dos tercios de la capacidad mundial son fósiles; carbón y gas encabezan',
                  height=600)
fig2.update_traces(texttemplate='%{label}<br>%{percentRoot:.1%}',
                   hovertemplate='<b>%{label}</b><br>Capacidad: %{value:,.0f} MW'
                                 '<br>%{percentRoot:.1%} del total mundial<extra></extra>')

# Gráfica 3
sin_ata = plantas[plantas['country'] != 'ATA']   # quitamos la Antártida (solo 2 generadores)
mezcla = sin_ata.pivot_table(index=['country', 'country_long'], columns='categoria',
                             values='capacity_mw', aggfunc='sum', fill_value=0)
mezcla = mezcla.div(mezcla.sum(axis=1), axis=0).mul(100).reset_index()
mezcla['balance'] = mezcla['Renovable'] - mezcla['Fósil']

fig3 = px.choropleth(mezcla, locations='country', color='balance', hover_name='country_long',
                     hover_data={'country': False, 'Renovable': ':.0f', 'Fósil': ':.0f', 'Otras': ':.0f',
                                 'balance': ':.0f'},
                     color_continuous_scale=DIVERGENTE, range_color=[-100, 100],
                     labels={'balance': '% renovable - % fósil', 'Renovable': '% renovable',
                             'Fósil': '% fósil', 'Otras': '% otras'},
                     title='La mayoría de los países depende más de fósiles; Brasil, Canadá y Noruega son excepciones')
fig3.update_geos(projection_type='natural earth', projection_rotation_lon=0)

# Gráfica 4
grandes = plantas[plantas['capacity_mw'] >= 500]

fig4 = px.scatter_geo(grandes, lat='latitude', lon='longitude', color='categoria', size='capacity_mw',
                      size_max=16, opacity=0.7, color_discrete_map=TRIADICO, category_orders=orden_cat,
                      hover_name='name',
                      hover_data={'country_long': True, 'combustible': True, 'capacity_mw': ':,.0f',
                                  'latitude': False, 'longitude': False},
                      labels=etiquetas,
                      title='Las centrales de 500 MW o más se agrupan en EE. UU., Europa, India y el este de China')
fig4.update_geos(projection_type='natural earth', showcountries=True)

# Gráfica 5
mexico = plantas[plantas['country'] == 'MEX'].copy()
mexico['log_capacidad'] = np.log10(mexico['capacity_mw'])

fig5 = px.histogram(mexico, x='log_capacidad', color='categoria', nbins=20, marginal='rug',
                    hover_name='name', hover_data=['combustible', 'capacity_mw'],
                    color_discrete_map=TRIADICO, category_orders=orden_cat, labels=etiquetas,
                    title='En México las renovables son muchas centrales chicas; las fósiles, menos pero más grandes')
fig5.update_xaxes(tickvals=[0, 1, 2, 3], ticktext=['1 MW', '10 MW', '100 MW', '1,000 MW'])
fig5.update_layout(yaxis_title='Número de centrales')

# Gráfica 6
por_anio = (plantas[plantas['anio'] >= 1950]
            .pivot_table(index='anio', columns='categoria', values='capacity_mw', aggfunc='sum', fill_value=0)
            .div(1000).reset_index()
            .melt(id_vars='anio', value_name='capacidad_gw'))

fig6 = px.line(por_anio, x='anio', y='capacidad_gw', color='categoria',
               color_discrete_map=TRIADICO, category_orders=orden_cat, labels=etiquetas,
               title='Entre 2000 y 2016 entró cada año más capacidad fósil que renovable, aunque la renovable creció')
fig6.update_xaxes(range=[1950, 2021])
fig6.update_layout(legend=dict(x=0.01, y=0.98, bgcolor='rgba(255,255,255,0.8)'))
fig6.add_vrect(x0=2016.5, x1=2020.5, fillcolor='gray', opacity=0.15, line_width=0,
               annotation_text='Registros incompletos', annotation_position='top left')
pico = por_anio[por_anio['categoria'] == 'Fósil'].nlargest(1, 'capacidad_gw').iloc[0]
fig6.add_annotation(x=pico['anio'], y=pico['capacidad_gw'],
                    text=f"Máximo fósil: {pico['capacidad_gw']:.0f} GW ({pico['anio']})",
                    showarrow=True, arrowhead=2, ax=-80, ay=-10)

# Gráfica 7
top12 = por_pais.nlargest(12, 'capacity_mw')['country_long']
principales = ['Carbón', 'Gas', 'Petróleo', 'Nuclear', 'Hidroeléctrica', 'Eólica', 'Solar']
sub = plantas[plantas['country_long'].isin(top12)].copy()
sub['combustible'] = sub['combustible'].where(sub['combustible'].isin(principales), 'Otros')

matriz = pd.crosstab(sub['country_long'], sub['combustible'], values=sub['capacity_mw'],
                     aggfunc='sum', normalize='index').fillna(0).mul(100)
matriz = matriz.loc[top12, principales + ['Otros']]

fig7 = px.imshow(matriz, text_auto='.0f', aspect='auto', color_continuous_scale=MONOCROMATICO,
                 labels=dict(x='Combustible', y='País', color='% de la capacidad'),
                 title='Cada país tiene su propia mezcla: carbón en China e India, nuclear en Francia')

# Gráfica 8
eua = plantas[(plantas['country'] == 'USA') & (plantas['generation_gwh_2019'] > 0)].copy()
eua['factor_planta'] = eua['generation_gwh_2019'] / (eua['capacity_mw'] * 8.76)   # 8.76 GWh = 1 MW todo el año

fig8 = px.scatter(eua, x='capacity_mw', y='generation_gwh_2019', color='categoria', log_x=True, log_y=True,
                  opacity=0.5, color_discrete_map=TRIADICO, category_orders=orden_cat, hover_name='name',
                  hover_data={'combustible': True, 'factor_planta': ':.0%'}, labels=etiquetas,
                  title='En EE. UU. (2019), a más capacidad más generación, pero no todas las centrales rinden igual')
fig8.add_scatter(x=[1, 7000], y=[8.76, 7000 * 8.76], mode='lines', name='Máximo teórico (100%)',
                 line=dict(color='gray', dash='dash'))

# Gráfica 9
eua_fp = eua[(eua['factor_planta'] <= 1) & eua['combustible'].isin(
    eua['combustible'].value_counts()[lambda s: s >= 30].index)]
orden_fp = eua_fp.groupby('combustible')['factor_planta'].median().sort_values(ascending=False).index

fig9 = px.violin(eua_fp, x='combustible', y='factor_planta', color='categoria', box=True,
                 points=False,
                 color_discrete_map=TRIADICO, category_orders={**orden_cat, 'combustible': list(orden_fp)},
                 hover_name='name', labels=etiquetas,
                 title='La nuclear opera casi todo el año; solar y eólica, solo una parte (EE. UU., 2019)')
fig9.update_traces(spanmode='hard')   # el violín no se sale del rango real (0% a 100%)
fig9.update_layout(violinmode='overlay', yaxis_tickformat='.0%')
mediana_nuc = eua_fp.loc[eua_fp['combustible'] == 'Nuclear', 'factor_planta'].median()
fig9.add_annotation(x='Nuclear', y=1.04, text=f'Mediana nuclear: {mediana_nuc:.0%}', showarrow=False, xanchor='left')

# Gráfica 10
fig10 = px.sunburst(plantas, path=['categoria', 'combustible'], color='categoria',
                    color_discrete_map=TRIADICO, height=600,
                    title='Por número de centrales, 7 de cada 10 son renovables (solar es la más común)')
fig10.update_traces(texttemplate='%{label}<br>%{percentRoot:.0%}',
                    hovertemplate='<b>%{label}</b><br>%{value:,} centrales'
                                  '<br>%{percentRoot:.1%} del total<extra></extra>')

# ---------------- Opción del dropdown -> (título, figura, descripción)
GRAFICAS = {
    'g1': ('1. Capacidad instalada por país (barras)', fig1, """Son los 16 países con más capacidad instalada, en GW. México va en naranja y el resto en azul
(esquema complementario) para ubicarlo rápido. China (1,415 GW) y Estados Unidos (1,205 GW) están
muy por encima de los demás, y después de India (316 GW) las diferencias son pequeñas. México está
en el lugar 16 con 62 GW.

Conclusión: la capacidad está muy concentrada en dos países y México tiene un peso moderado."""),
    'g2': ('2. Capacidad mundial por combustible (treemap)', fig2, """El área de cada rectángulo es la capacidad mundial de cada combustible. Lo fósil ocupa casi dos
tercios: el carbón (34.4%) y el gas (26.2%) son los más grandes. En renovables domina la
hidroeléctrica (18.5%), muy por encima de la eólica (4.6%) y la solar (3.3%).

Conclusión: el mundo todavía depende sobre todo del carbón y del gas."""),
    'g3': ('3. Balance renovable vs. fósil por país (mapa)', fig3, """Cada país está coloreado según su porcentaje renovable menos su porcentaje fósil: ámbar si domina lo
fósil, verde si dominan las renovables y gris si están parejos. Quitamos la Antártida porque solo
tiene dos generadores. Casi todo el mapa es ámbar, incluido México (el tooltip marca 68% fósil y 29%
renovable). Las excepciones grandes son Brasil, Canadá, Noruega y varios países de África central y
del este.

Conclusión: la mayoría de los países depende más de fósiles, y los que no suelen tener mucha
hidroeléctrica."""),
    'g4': ('4. Ubicación de las grandes centrales (mapa de puntos)', fig4, """Cada punto es una central de 500 MW o más; el tamaño es su capacidad y el color, su categoría. Las
fósiles se concentran en el este de Estados Unidos, Europa, India y el este de China. Las moradas,
casi todas nucleares, están en Estados Unidos, Europa, Japón y Corea. Las renovables grandes
aparecen en Brasil, Canadá, el centro de China y Siberia.

Conclusión: las grandes centrales están en las zonas más industrializadas del hemisferio norte;
África y Oceanía casi no tienen."""),
    'g5': ('5. Tamaño de las centrales de México (histograma)', fig5, """Número de centrales de México según su capacidad, con el eje en escala logarítmica. El rug de arriba
marca cada central y con el cursor se ve su nombre. Las renovables son más, pero casi todas están
entre 1 y 100 MW, mientras que las fósiles pasan de 100 MW. La barra morada es Laguna Verde, la
única nuclear.

Conclusión: en México hay más centrales renovables, pero la mayor parte de la capacidad viene de
pocas centrales fósiles grandes."""),
    'g6': ('6. Capacidad nueva por año (líneas)', fig6, """Son los GW que entraron en operación cada año desde 1950. Solo la mitad de las centrales tiene año
registrado y la base se actualizó en 2021, así que la caída después de 2016 (zona gris) es falta de
registros. Después del 2000 lo fósil se disparó hasta 128 GW en 2002. Lo renovable subió hasta cerca
de 40 GW en 2013, pero entre 2000 y 2016 siempre quedó abajo.

Conclusión: el boom de construcción de los 2000 fue sobre todo fósil."""),
    'g7': ('7. Mezcla de combustibles por país (heatmap)', fig7, """Porcentaje de la capacidad de cada país por combustible (cada fila suma 100%). China (68%) e India
(65%) dependen del carbón, Estados Unidos (45%) y Rusia (47%) del gas, Arabia Saudita del petróleo
(59%), Brasil (66%) y Canadá (56%) de la hidroeléctrica y Francia de la nuclear (57%). La solar no
pasa de 9% en ningún país.

Conclusión: no hay una mezcla típica; cada país usa el recurso que tiene."""),
    'g8': ('8. Capacidad vs. generación en EE. UU. (dispersión)', fig8, """Solo Estados Unidos reporta generación real (2019), por eso usamos sus centrales. Los ejes están en
escala logarítmica y la línea punteada es lo máximo que podría generar una central trabajando todo
el año. A más capacidad hay más generación, pero las nucleares quedan pegadas a la línea y muchas
fósiles muy abajo. Los pocos puntos arriba de la línea probablemente son errores de registro.

Conclusión: tener capacidad instalada no significa generar lo mismo; depende del tipo de central."""),
    'g9': ('9. Factor de planta en EE. UU. (violín)', fig9, """El factor de planta es la energía generada entre lo máximo que se pudo generar en el año (Estados
Unidos, 2019). La nuclear es la más alta, con mediana de 88%. La eólica queda cerca de 30% y la
solar cerca de 20%, porque dependen del viento y del sol. El petróleo está casi en 0% porque se usa
de respaldo.

Conclusión: para generar la misma energía se necesita más capacidad solar o eólica que nuclear."""),
    'g10': ('10. Número de centrales por categoría (sunburst)', fig10, """Aquí contamos centrales en lugar de capacidad. Las renovables son el 71% de las centrales y la solar
sola el 31%; las fósiles son el 25%.

Conclusión: si lo comparamos con el treemap, las renovables son muchas centrales pequeñas y las
fósiles, pocas pero grandes.""")
}

# ---------------- Dashboard
app = Dash()
app.title = 'Centrales eléctricas del mundo'

app.layout = [
    html.H1('Centrales eléctricas del mundo'),
    dcc.Markdown("""
**Integrantes:** Jose Vazquez Fabian (A01712328) y Diego Karim Valenzuela Irigoyen (A01711543)

Datos: [Global Power Plant Database (Kaggle)](https://www.kaggle.com/datasets/dianaddx/global-power-plant-database)
"""),
    html.Label('Elige una gráfica:'),
    dcc.Dropdown(id='selector', options=[{'label': t, 'value': k} for k, (t, _, _) in GRAFICAS.items()],
                 value='g1', clearable=False),
    html.H2(id='titulo'),
    dcc.Graph(id='grafica'),
    dcc.Markdown(id='descripcion'),
]


@callback(Output('titulo', 'children'), Output('grafica', 'figure'), Output('descripcion', 'children'),
          Input('selector', 'value'))
def actualizar(opcion):
    titulo, figura, descripcion = GRAFICAS[opcion]
    return titulo, figura, descripcion


if __name__ == '__main__':
    app.run(debug=True)
