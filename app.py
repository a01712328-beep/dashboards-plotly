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
ruta = 'data/GlobalPowerPlantDB.csv' if os.path.exists('data/GlobalPowerPlantDB.csv') else 'GlobalPowerPlantDB.csv'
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
                     labels={'balance': '% renovable − % fósil', 'Renovable': '% renovable',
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
                      title='Las grandes centrales (≥ 500 MW) se agrupan en EE. UU., Europa, India y el este de China')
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
    'g1': ('1. Capacidad instalada por país (barras)', fig1, """Aquí vemos los 16 países con más capacidad instalada en la base de datos, en gigawatts (GW). Usamos
el esquema **complementario**: todos los países van en azul y México en naranja, para que se
encuentre de inmediato. China (1,415 GW) y Estados Unidos (1,205 GW) están muy lejos del resto, y
juntos suman más que los otros 14 países de la lista. Después sigue India con 316 GW, y de ahí para
abajo las diferencias entre países son mucho más chicas. México aparece en el lugar 16 con 62 GW.

**Conclusión:** la capacidad eléctrica del mundo está muy concentrada en dos países. México tiene un
peso moderado: está en el grupo de los 20 más grandes, pero muy por debajo de las potencias."""),
    'g2': ('2. Capacidad mundial por combustible (treemap)', fig2, """Cada rectángulo es un tipo de combustible y su área es proporcional a la capacidad instalada en todo
el mundo. Los colores son el esquema **triádico**: verde para renovables, ámbar para fósiles y
morado para otras fuentes. Al pasar el cursor se ve la capacidad en MW y el porcentaje del total.

El bloque fósil ocupa cerca de dos tercios del área. El carbón (34.4%) y el gas (26.2%) son, por
mucho, los dos combustibles más grandes. Dentro de las renovables, la hidroeléctrica (18.5%) es
mucho mayor que la eólica (4.6%) y la solar (3.3%). En "Otras" casi todo es nuclear (7.1%).

**Conclusión:** en capacidad instalada el mundo sigue dependiendo sobre todo del carbón y del gas, y
la renovable más importante todavía es la hidroeléctrica, no la solar ni la eólica."""),
    'g3': ('3. Balance renovable vs. fósil por país (mapa coroplético)', fig3, """El mapa colorea cada país según la diferencia entre su porcentaje de capacidad renovable y su
porcentaje fósil. Usamos una escala **divergente**: ámbar cuando domina lo fósil, verde cuando
dominan las renovables y gris cuando están más o menos parejos (cerca de 0). Quitamos la Antártida
porque solo tiene dos generadores de una estación científica y ocupaba mucha área del mapa. El
tooltip muestra los tres porcentajes de cada país.

La mayor parte del mapa se ve en tonos ámbar: Estados Unidos, Rusia, China, India, Australia, Medio
Oriente y el norte de África dependen más de fósiles. México también queda del lado fósil (al pasar
el cursor vemos cerca de 68% fósil contra 29% renovable). Las zonas verdes son pocas pero grandes:
Brasil, Canadá, Noruega y varios países de África central y del este.

**Conclusión:** la mayoría de los países todavía tiene más capacidad fósil que renovable; los que se
salen de la regla suelen tener mucha hidroeléctrica."""),
    'g4': ('4. Ubicación de las grandes centrales (mapa de puntos)', fig4, """Cada punto es una central de 500 MW o más. El tamaño del punto es su capacidad y el color, su
categoría (esquema **triádico**). El tooltip da el nombre de la central, el país, el combustible y
la capacidad.

Las grandes centrales fósiles (ámbar) se amontonan en el este de Estados Unidos, Europa, India y el
este de China. Las moradas, que en su mayoría son nucleares, aparecen sobre todo en el este de
Estados Unidos, Europa (en especial Francia) y en Japón y Corea. Las grandes renovables (verde) son
menos y están más repartidas: Brasil, Canadá, el centro de China y Siberia, que son zonas con
grandes ríos. África y Oceanía tienen muy pocas centrales de este tamaño.

**Conclusión:** la generación a gran escala está concentrada en el hemisferio norte y en las zonas
más industrializadas; las renovables grandes dependen de la geografía (ríos)."""),
    'g5': ('5. Tamaño de las centrales de México (histograma con rug)', fig5, """El histograma muestra cuántas centrales hay en México según su capacidad. El eje horizontal está en
escala logarítmica (1, 10, 100 y 1,000 MW) porque hay centrales de 1 MW y otras de más de 2,000 MW.
Arriba agregamos un **rug**: cada rayita es una central y, al pasar el cursor, aparece su nombre,
combustible y capacidad. Los colores son los del esquema **triádico**.

Las renovables (verde) son las más numerosas, pero casi todas están entre 1 y 100 MW. Las fósiles
(ámbar) todas pasan de 100 MW y llegan a los valores más altos de la gráfica. La única barra morada
es Laguna Verde, la central nuclear del país.

**Conclusión:** en México hay más centrales renovables que fósiles, pero son mucho más pequeñas; la
mayor parte de la capacidad la ponen pocas centrales fósiles grandes."""),
    'g6': ('6. Capacidad nueva por año (líneas)', fig6, """La gráfica muestra cuántos GW entraron en operación cada año desde 1950, separados por categoría
(esquema **triádico**). Ojo: solo cerca de la mitad de las centrales tiene registrado su año, y la
base se actualizó por última vez en 2021, así que la caída después de 2016 (zona gris) refleja
registros incompletos y no una caída real.

Entre 1970 y mediados de los noventa entraban cada año entre 15 y 40 GW fósiles y casi siempre menos
de 20 GW renovables. Después del 2000 la capacidad fósil nueva se disparó y tuvo su máximo en 2002
con 128 GW (anotación). La renovable también creció, de menos de 10 GW a cerca de 40 GW por año
hacia 2013, pero entre 2000 y 2016 siempre quedó por debajo de la fósil. La línea morada tiene su
pico a mediados de los ochenta.

**Conclusión:** con estos registros, el boom de construcción de centrales en los 2000 fue sobre todo
fósil; las renovables crecieron, pero no lo suficiente para alcanzarla en esos años."""),
    'g7': ('7. Mezcla de combustibles en los 12 países más grandes (heatmap)', fig7, """Cada celda dice qué porcentaje de la capacidad de un país corresponde a cada combustible (cada fila
suma 100%). Usamos el esquema **monocromático** en azul: entre más oscuro, mayor porcentaje.

Saltan a la vista patrones muy distintos: China (68%) e India (65%) dependen del carbón; Estados
Unidos (45%) y Rusia (47%) del gas; Arabia Saudita del petróleo (59%) y del gas (41%); Brasil (66%)
y Canadá (56%) de la hidroeléctrica; y Francia de la nuclear (57%). Reino Unido es el país con más
peso de la eólica (24%), y la solar no pasa de 9% en ninguno.

**Conclusión:** no hay una sola "mezcla típica": cada país depende del recurso que tiene a la mano y
de sus decisiones de política energética."""),
    'g8': ('8. Capacidad vs. generación en EE. UU. (dispersión)', fig8, """Solo Estados Unidos reporta generación real para 2019 en esta base, así que esta gráfica usa sus
centrales. Cada punto es una central; los dos ejes están en escala logarítmica y el color es la
categoría (esquema **triádico**). La línea punteada es el máximo teórico: lo que generaría una
central funcionando al 100% todo el año. El tooltip incluye el nombre, el combustible y el factor de
planta.

Hay una relación clara: a más capacidad, más generación. Pero la distancia a la línea cambia mucho.
Los puntos morados más grandes (las nucleares) quedan pegados al máximo teórico, mientras que muchas
fósiles quedan muy por debajo, lo que indica centrales que solo se prenden algunas horas. Unos
cuantos puntos quedan arriba de la línea, lo cual no es físicamente posible; probablemente son
errores de registro.

**Conclusión:** la capacidad instalada no es lo mismo que la energía generada; el uso real depende
mucho del tipo de central."""),
    'g9': ('9. Factor de planta por combustible en EE. UU. (violín)', fig9, """El factor de planta es la energía que generó una central dividida entre lo máximo que pudo haber
generado en el año. Usamos las centrales de Estados Unidos de 2019, quitamos los pocos valores
mayores a 100% y los combustibles con menos de 30 centrales. Los violines están ordenados de mayor a
menor mediana, con la caja adentro, y el color es la categoría (esquema **triádico**).

La nuclear es la más alta y la más compacta (la anotación marca su mediana de 88%). Le siguen
residuos, biomasa y geotermia, con medianas de entre 50% y 62%. La eólica queda cerca de 30% y la
solar cerca de 20%, porque dependen del viento y del sol. El gas tiene la caja más ancha (de casi 0%
a más de 50%) y el petróleo está pegado a 0%, porque se usa como respaldo.

**Conclusión:** para producir la misma energía se necesita instalar más capacidad solar o eólica que
nuclear; por eso comparar solo capacidad instalada subestima el reto de la transición."""),
    'g10': ('10. Número de centrales por categoría (sunburst)', fig10, """A diferencia del treemap, aquí contamos **centrales** y no capacidad. El anillo interior es la
categoría y el exterior el combustible, con los colores del esquema **triádico**.

Las renovables son el 71% de todas las centrales de la base, y la solar sola es el 31%, lo que la
convierte en el tipo de central más común. Las fósiles son el 25% y "Otras", el 4%.

**Conclusión:** si lo comparamos con el treemap (donde lo fósil era cerca de dos tercios de la
capacidad), queda claro que las renovables son muchas centrales pequeñas y las fósiles, pocas
centrales grandes. Contar centrales y medir capacidad cuentan historias muy diferentes.""")
}

# ---------------- Dashboard
app = Dash()
app.title = 'Centrales eléctricas del mundo'

app.layout = [
    html.H1('Centrales eléctricas del mundo: ¿de dónde sale nuestra electricidad?'),
    dcc.Markdown("""
**Integrantes:** Jose Vazquez Fabian (A01712328) · Diego Karim Valenzuela Irigoyen (A01711543)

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
