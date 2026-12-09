# -*- coding: utf-8 -*-
"""
Dashboard: Sismos significativos en el mundo (1965-2016)
Tarea 4 - Programación para el análisis de datos (UNAD, 203008069)
Autor: Javier Stiven Moncada - Grupo 203008069_34

Es la extensión comunicativa del EDA de la Tarea 3: mismos datos
(USGS, Significant Earthquakes 1965-2016), mismas transformaciones y
mismas conclusiones, presentadas para una audiencia no técnica.

Ejecución local:  streamlit run app.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from scipy import stats

# ---------------------------------------------------------------------------
# Configuración general
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title='Sismos significativos 1965-2016',
    page_icon='🌎',
    layout='wide',
)
sns.set_theme(style='whitegrid', palette='colorblind')

RUTA_DATOS = Path(__file__).parent / 'database.csv'
ETIQUETAS = ['Superficial', 'Intermedio', 'Profundo']
COLORES = {'Superficial': '#0173B2', 'Intermedio': '#DE8F05', 'Profundo': '#029E73'}
TIPOS = {
    'Earthquake': 'Sismo',
    'Nuclear Explosion': 'Explosión nuclear',
    'Explosion': 'Explosión',
    'Rock Burst': 'Estallido de roca',
}
ESTADOS = {'Reviewed': 'Revisado por un sismólogo', 'Automatic': 'Automático (sin revisión)'}
ZONAS = ['Todo el mundo', 'Recuadro alrededor de Colombia']
VALORES_INICIALES = {
    'zona': ZONAS[0],
    'tipos': list(TIPOS.values()),
    'categorias': ETIQUETAS,
    'estados': list(ESTADOS.values()),
    'anios': (1965, 2016),
    'magnitud': (5.5, 9.1),
}


# ---------------------------------------------------------------------------
# Carga y preparación de los datos (mismos pasos de la Tarea 3)
# ---------------------------------------------------------------------------
@st.cache_data
def cargar_datos(ruta=RUTA_DATOS):
    df = pd.read_csv(ruta)

    # Fecha: formato mes/día/año; 3 filas vienen como 1975-02-23T02:58:41.000Z
    fecha = pd.to_datetime(df['Date'], format='%m/%d/%Y', errors='coerce')
    filas_raras = fecha.isna()
    fecha[filas_raras] = pd.to_datetime(df.loc[filas_raras, 'Date'].str[:10])
    df['Fecha'] = fecha
    df['Anio'] = df['Fecha'].dt.year

    # Categoría de profundidad del USGS (Parte 2 de la Tarea 3)
    df['Categoria_profundidad'] = pd.cut(df['Depth'], bins=[-5, 70, 300, 700], labels=ETIQUETAS)

    # Nombres en español para la audiencia no técnica
    df['Tipo de evento'] = df['Type'].map(TIPOS)
    df['Estado'] = df['Status'].map(ESTADOS)

    # Recuadro aproximado alrededor de Colombia (Parte 4B de la Tarea 3)
    df['En_Colombia'] = df['Latitude'].between(-4.5, 13) & df['Longitude'].between(-80, -66)
    return df


@st.cache_data
def resumen_catalogo(df):
    """Cifras del catálogo completo que usa la sección de hallazgos (no cambian con los filtros)."""
    con_estaciones = df.dropna(subset=['Depth Seismic Stations'])
    grupos = pd.cut(con_estaciones['Magnitude'], bins=[5.4, 5.9, 6.4, 6.9, 9.2],
                    labels=['5.5 a 5.9', '6.0 a 6.4', '6.5 a 6.9', '7.0 o más'])
    return {
        'porcentajes': df['Categoria_profundidad'].value_counts(normalize=True).reindex(ETIQUETAS) * 100,
        'por_anio': df.groupby('Anio').size(),
        'fuertes': df[(df['Type'] == 'Earthquake') & (df['Magnitude'] >= 7.5)],
        'estaciones': con_estaciones.groupby(grupos, observed=True)['Depth Seismic Stations'].median(),
        'r_estaciones': con_estaciones['Magnitude'].corr(con_estaciones['Depth Seismic Stations']),
        'n_estaciones': len(con_estaciones),
    }


def mostrar(fig, contenedor=st):
    """Muestra una figura de matplotlib y la cierra para no acumular memoria en cada recarga."""
    contenedor.pyplot(fig)
    plt.close(fig)


def restablecer_filtros():
    for clave, valor in VALORES_INICIALES.items():
        st.session_state[clave] = valor


df = cargar_datos()
catalogo = resumen_catalogo(df)

# ---------------------------------------------------------------------------
# Sidebar: filtros
# ---------------------------------------------------------------------------
for clave, valor in VALORES_INICIALES.items():
    st.session_state.setdefault(clave, valor)

with st.sidebar:
    st.header('Filtros')
    st.caption('Todos los números y gráficos de las primeras tres pestañas se actualizan con estos filtros.')

    zona = st.selectbox('Zona del mundo', ZONAS, key='zona',
                        help='El recuadro de Colombia va de 4.5° S a 13° N y de 80° O a 66° O. '
                             'Incluye partes de Ecuador, Venezuela, Panamá y del mar.')
    tipos_sel = st.multiselect('Tipo de evento', list(TIPOS.values()), key='tipos',
                               help='El 99.2 % de los registros son sismos naturales. El resto son explosiones '
                                    'nucleares de prueba, otras explosiones y un estallido de roca en una mina.')
    categorias_sel = st.multiselect('Profundidad a la que se originó', ETIQUETAS, key='categorias',
                                    help='Clasificación del USGS: Superficial de 0 a 70 km, Intermedio de 70 a '
                                         '300 km y Profundo de 300 a 700 km bajo la superficie.')
    estados_sel = st.multiselect('Estado del registro', list(ESTADOS.values()), key='estados',
                                 help='"Revisado" quiere decir que un sismólogo verificó el dato. Los registros '
                                      'automáticos son casi todos de 1965 a 1979.')
    anios_sel = st.slider('Años', 1965, 2016, key='anios')
    mag_sel = st.slider('Magnitud (fuerza del sismo)', 5.5, 9.1, step=0.1, key='magnitud',
                        help='La escala de magnitud crece de forma muy rápida: un sismo de 7.5 libera unas '
                             '1,000 veces más energía que uno de 5.5.')
    st.button('Restablecer filtros', on_click=restablecer_filtros)

# Redondeo los extremos del slider para que 5.6 no se pierda por decimales de máquina
mag_min, mag_max = round(mag_sel[0], 1), round(mag_sel[1], 1)
mascara = (
    df['Tipo de evento'].isin(tipos_sel)
    & df['Categoria_profundidad'].isin(categorias_sel)
    & df['Estado'].isin(estados_sel)
    & df['Anio'].between(*anios_sel)
    & df['Magnitude'].between(mag_min, mag_max)
)
if zona == ZONAS[1]:
    mascara &= df['En_Colombia']
df_f = df[mascara]

# ---------------------------------------------------------------------------
# Encabezado y métricas clave
# ---------------------------------------------------------------------------
st.title('🌎 Sismos significativos en el mundo (1965-2016)')
st.markdown(
    '**¿Dónde ocurren los sismos fuertes, qué tan fuertes y qué tan profundos son, y qué tan confiables '
    'son los datos?** Este tablero resume el análisis exploratorio que hice en la Tarea 3 con el catálogo del '
    'Servicio Geológico de Estados Unidos (USGS), que reúne **23,412 eventos de magnitud 5.5 o más** '
    'registrados en todo el planeta. Use los filtros de la izquierda para explorar una zona, una época o un '
    'tipo de evento.'
)

if df_f.empty:
    st.warning('No hay eventos que cumplan todos los filtros. Amplíe alguno de ellos o use '
               '"Restablecer filtros" en la barra lateral.')
    st.stop()

desv = df_f['Magnitude'].std()
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric('Eventos', f'{len(df_f):,}', border=True,
          help=f'Número de registros con los filtros activos. El catálogo completo tiene {len(df):,}.')
c2.metric('Magnitud media', f"{df_f['Magnitude'].mean():.2f}", border=True,
          help='Fuerza promedio de los eventos filtrados. En el catálogo completo es 5.88.')
c3.metric('Desv. estándar', '—' if pd.isna(desv) else f'{desv:.2f}', border=True,
          help='Desviación estándar de la magnitud: qué tanto se alejan, en promedio, las magnitudes de la media. Un valor pequeño indica que '
               'la mayoría de los eventos tienen una fuerza parecida. En el catálogo completo es 0.42.')
c4.metric('Prof. mediana', f"{df_f['Depth'].median():.0f} km", border=True,
          help='Profundidad mediana: la mitad de los eventos se originó a menos de esta profundidad. En el catálogo completo es 33 km.')
c5.metric('Superficiales', f"{(df_f['Categoria_profundidad'] == 'Superficial').mean():.0%}", border=True,
          help='Porcentaje de eventos originados a menos de 70 km. En el catálogo completo es el 80 %.')

tab_exp, tab_vis, tab_val, tab_hal, tab_ace = st.tabs(
    ['📋 Exploración de datos', '📈 Visualizaciones', '🧪 Validación estadística', '💡 Hallazgos',
     'ℹ️ Acerca del análisis']
)

# ---------------------------------------------------------------------------
# Exploración de datos
# ---------------------------------------------------------------------------
with tab_exp:
    st.subheader('Exploración de datos')
    st.markdown('Cada fila es un evento. Puede ordenar la tabla haciendo clic en el nombre de una columna.')
    tabla = df_f[['Fecha', 'Latitude', 'Longitude', 'Tipo de evento', 'Magnitude', 'Magnitude Type',
                  'Depth', 'Categoria_profundidad', 'Estado']].rename(columns={
        'Latitude': 'Latitud', 'Longitude': 'Longitud', 'Magnitude': 'Magnitud',
        'Magnitude Type': 'Escala de magnitud', 'Depth': 'Profundidad (km)',
        'Categoria_profundidad': 'Categoría de profundidad'})
    st.dataframe(tabla, hide_index=True, height=350,
                 column_config={'Fecha': st.column_config.DateColumn('Fecha', format='YYYY-MM-DD')})
    st.download_button('Descargar los datos filtrados (CSV)', tabla.to_csv(index=False).encode('utf-8'),
                       file_name='sismos_filtrados.csv', mime='text/csv')

    st.markdown('**Resumen numérico de la magnitud y la profundidad con los filtros activos**')
    resumen = df_f[['Magnitude', 'Depth']].describe().T
    resumen.index = ['Magnitud', 'Profundidad (km)']
    resumen.columns = ['Conteo', 'Media', 'Desv. estándar', 'Mínimo', '25 %', 'Mediana', '75 %', 'Máximo']
    st.dataframe(resumen.round(2))
    st.caption('La profundidad media es mucho mayor que la mediana porque unos pocos sismos muy profundos '
               '(hasta 700 km) jalan el promedio hacia arriba. Por eso uso la mediana como valor típico.')

# ---------------------------------------------------------------------------
# Visualizaciones (gráficos de la Parte 3 de la Tarea 3, ahora con filtros)
# ---------------------------------------------------------------------------
with tab_vis:
    st.subheader('Visualizaciones')

    # Gráfico 8 de la Tarea 3: ubicación, magnitud y profundidad
    st.markdown('#### 1. ¿Dónde ocurren?')
    fig, ax = plt.subplots(figsize=(13, 6))
    datos_mapa = df_f.assign(Profundidad=df_f['Categoria_profundidad'].astype(str), Magnitud=df_f['Magnitude'])
    sns.scatterplot(data=datos_mapa, x='Longitude', y='Latitude', hue='Profundidad', hue_order=ETIQUETAS,
                    palette=COLORES, size='Magnitud', sizes=(5, 250), alpha=0.5, edgecolor='none', ax=ax)
    ax.set_title('Ubicación de los eventos: tamaño = magnitud, color = profundidad')
    ax.set_xlabel('Longitud (°)')
    ax.set_ylabel('Latitud (°)')
    if zona == ZONAS[0]:
        ax.set_xlim(-180, 180)
        ax.set_ylim(-90, 90)
    ax.legend(bbox_to_anchor=(1.01, 1), loc='upper left')
    mostrar(fig)
    st.caption('Cómo leerlo: cada punto es un evento ubicado como en un mapa. Con todos los datos, los puntos '
               'dibujan el borde del océano Pacífico (Cinturón de Fuego); los intermedios y profundos solo '
               'aparecen en algunas zonas, como bajo Suramérica y en el Pacífico occidental.')

    # Tendencia de la Parte 1 + Gráfico 7 de la Tarea 3
    st.markdown('#### 2. ¿Cómo cambia en el tiempo?')
    por_anio = df_f.groupby('Anio').agg(eventos=('Magnitude', 'size'), magnitud_media=('Magnitude', 'mean'))
    fig, ejes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    ejes[0].plot(por_anio.index, por_anio['eventos'], marker='o', markersize=3, label='Eventos por año')
    ejes[0].plot(por_anio.index, por_anio['eventos'].rolling(5, center=True).mean(), color='#C44E52',
                 linewidth=2.5, label='Promedio de 5 años')
    ejes[0].set_title('Número de eventos registrados por año')
    ejes[0].set_ylabel('Eventos')
    ejes[0].legend()
    ejes[1].plot(por_anio.index, por_anio['magnitud_media'], marker='o', markersize=3, color='#55A868',
                 label='Magnitud media del año')
    ejes[1].set_title('Magnitud media de los eventos de cada año')
    ejes[1].set_ylabel('Magnitud media')
    ejes[1].set_xlabel('Año')
    ejes[1].legend()
    fig.tight_layout()
    mostrar(fig)
    st.caption('Cómo leerlo: con todos los datos, los eventos registrados suben de unos 300 por año en los 60 a '
               'cerca de 500 desde los 90, con un pico en 2011 (sismo de Japón y sus réplicas). La magnitud '
               'media baja al inicio porque la red de estaciones empezó a detectar más sismos cercanos a 5.5.')

    # Gráfico 5 de la Tarea 3: violín
    st.markdown('#### 3. ¿Los sismos profundos son más fuertes?')
    presentes = [c for c in ETIQUETAS if c in set(df_f['Categoria_profundidad'])]
    fig, ax = plt.subplots(figsize=(12, 4.5))
    datos_cat = df_f.assign(Categoria=df_f['Categoria_profundidad'].astype(str))
    sns.violinplot(data=datos_cat, x='Categoria', y='Magnitude', hue='Categoria',
                   order=presentes, hue_order=presentes, palette=COLORES, inner='quartile', cut=0,
                   legend=False, ax=ax)
    ax.set_title('Distribución de la magnitud según la profundidad')
    ax.set_xlabel('Profundidad (Superficial: 0-70 km, Intermedio: 70-300 km, Profundo: 300-700 km)')
    ax.set_ylabel('Magnitud')
    mostrar(fig)
    medianas = df_f.groupby('Categoria_profundidad', observed=True)['Magnitude'].median().reindex(presentes)
    st.caption('Cómo leerlo: la parte más ancha de cada figura es donde hay más eventos. Magnitud típica '
               '(mediana) con estos filtros: ' + ', '.join(f'{c}: {m:.1f}' for c, m in medianas.items()) +
               '. Con todos los datos las tres figuras son casi iguales: la profundidad no anticipa la fuerza.')

    # Gráficos 3 y 2 de la Tarea 3: torta y boxplot
    st.markdown('#### 4. ¿Qué tan profundos son?')
    col_a, col_b = st.columns(2)
    conteo = df_f['Categoria_profundidad'].value_counts().reindex(presentes)
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(conteo.values, labels=conteo.index, autopct='%1.1f%%', startangle=90,
           colors=[COLORES[c] for c in presentes], wedgeprops={'edgecolor': 'white', 'linewidth': 2})
    ax.set_title('Proporción de eventos por categoría de profundidad')
    mostrar(fig, col_a)
    fig, ax = plt.subplots(figsize=(6, 6))
    sns.boxplot(data=datos_cat, x='Categoria', y='Depth', hue='Categoria', order=presentes,
                hue_order=presentes, palette=COLORES, legend=False, ax=ax)
    ax.set_title('Profundidad por categoría')
    ax.set_xlabel('Categoría de profundidad')
    ax.set_ylabel('Profundidad (km)')
    mostrar(fig, col_b)
    st.caption('Cómo leerlo: la torta muestra qué parte del total cae en cada grupo; la caja muestra entre qué '
               'profundidades está la mitad central de los eventos de cada grupo, y los puntos sueltos son los '
               'casos más alejados.')

    # Gráfico 1 de la Tarea 3: barras de Magnitude Type
    st.markdown('#### 5. ¿Con qué escala se midió la magnitud?')
    frecuencias = df_f['Magnitude Type'].value_counts()
    fig, ax = plt.subplots(figsize=(10, 4))
    sns.barplot(x=frecuencias.index, y=frecuencias.values, color='#4C72B0', ax=ax)
    ax.bar_label(ax.containers[0], fmt='%d', fontsize=9)
    ax.set_title('Eventos según la escala de magnitud')
    ax.set_xlabel('Escala de magnitud')
    ax.set_ylabel('Número de eventos')
    mostrar(fig)
    st.caption('Cómo leerlo: no todas las magnitudes se calcularon igual. Las escalas que empiezan por MW son '
               'las más confiables para sismos grandes; MB y MS son escalas más antiguas. Comparar magnitudes de '
               'distintas épocas tiene, por eso, cierto margen de error.')

# ---------------------------------------------------------------------------
# Validación estadística (prueba t de la Parte 1 de la Tarea 3)
# ---------------------------------------------------------------------------
with tab_val:
    st.subheader('Validación estadística')
    st.markdown(
        '**Pregunta:** los registros automáticos (que ningún sismólogo revisó) muestran una magnitud promedio '
        'más alta que los revisados. **¿Esa diferencia es real o puede ser casualidad?** Para responder uso '
        'la misma prueba de la Tarea 3 (prueba t), que compara los promedios de dos grupos.'
    )
    auto = df_f.loc[df_f['Status'] == 'Automatic', 'Magnitude']
    rev = df_f.loc[df_f['Status'] == 'Reviewed', 'Magnitude']

    if len(auto) < 2 or len(rev) < 2:
        st.info(f'Con los filtros actuales hay {len(auto):,} registros automáticos y {len(rev):,} revisados. '
                'Se necesitan al menos 2 en cada grupo para comparar. Amplíe los años o el estado del registro.')
    else:
        t_stat, p_valor = stats.ttest_ind(auto, rev)
        t_welch, p_welch = stats.ttest_ind(auto, rev, equal_var=False)
        n1, n2 = len(auto), len(rev)
        desv_comb = np.sqrt(((n1 - 1) * auto.var() + (n2 - 1) * rev.var()) / (n1 + n2 - 2))
        d_cohen = (auto.mean() - rev.mean()) / desv_comb if desv_comb > 0 else 0.0
        tamano = 'pequeña' if abs(d_cohen) < 0.5 else ('mediana' if abs(d_cohen) < 0.8 else 'grande')
        antiguos = (df_f.loc[df_f['Status'] == 'Automatic', 'Anio'] < 1980).mean()

        v1, v2, v3 = st.columns(3)
        v1.metric('Magnitud media: automáticos', f'{auto.mean():.2f}', border=True, help=f'{n1:,} registros')
        v2.metric('Magnitud media: revisados', f'{rev.mean():.2f}', border=True, help=f'{n2:,} registros')
        v3.metric('Diferencia', f'{auto.mean() - rev.mean():+.2f}', border=True)

        if p_valor < 0.05:
            st.success(
                f'**Sí, la diferencia es real:** si los dos grupos tuvieran en el fondo la misma magnitud, '
                f'sería prácticamente imposible ver por azar una diferencia como esta. Pero es una diferencia '
                f'**{tamano}**: {abs(auto.mean() - rev.mean()):.2f} puntos de magnitud.'
            )
        else:
            st.info(
                'Con estos filtros **no hay evidencia suficiente** de que los dos grupos sean diferentes: '
                'la diferencia que se ve podría ser casualidad.'
            )
        st.markdown(
            f'**¿Quiere decir que revisar un registro le baja la magnitud? No.** El {antiguos:.0%} de los '
            f'registros automáticos de esta selección es anterior a 1980 (gráfico de abajo). En esos años había '
            f'menos estaciones y se usaban otras escalas, así que solo se alcanzaban a registrar bien los sismos '
            f'más fuertes. La diferencia la explica sobre todo **la época del registro**, no la revisión.'
        )

    decadas = pd.crosstab(df_f['Anio'] // 10 * 10, df_f['Estado'])
    fig, ax = plt.subplots(figsize=(12, 3.8))
    colores_estado = {ESTADOS['Automatic']: '#DE8F05', ESTADOS['Reviewed']: '#0173B2'}
    decadas.plot(kind='bar', stacked=True, ax=ax, color=[colores_estado[c] for c in decadas.columns], rot=0)
    ax.set_xticklabels([f'{int(d)}s' for d in decadas.index])
    ax.set_xlabel('Década')
    ax.set_ylabel('Número de registros')
    ax.set_title('¿De qué época son los registros automáticos y los revisados?')
    ax.legend(title='Estado del registro')
    mostrar(fig)

    with st.expander('Detalle técnico (para quien quiera ver los números de la prueba)'):
        if len(auto) >= 2 and len(rev) >= 2:
            st.markdown(
                f'- Prueba t de Student para muestras independientes (`scipy.stats.ttest_ind`), α = 0.05.\n'
                f'- H0: la magnitud media de los registros automáticos y la de los revisados son iguales.\n'
                f'- t = {t_stat:.3f}, p-value = {p_valor:.3e} (con todos los datos: t = 15.952, p = 5.479e-57, '
                f'igual que en la Tarea 3).\n'
                f'- Prueba de Welch (sin suponer varianzas iguales): t = {t_welch:.2f}, p-value = {p_welch:.2e}.\n'
                f'- Tamaño del efecto (d de Cohen) = {d_cohen:.2f}.'
            )
        sismos = df_f.loc[df_f['Type'] == 'Earthquake', 'Magnitude']
        nucleares = df_f.loc[df_f['Type'] == 'Nuclear Explosion', 'Magnitude']
        if len(sismos) >= 2 and len(nucleares) >= 2:
            t2, p2 = stats.ttest_ind(sismos, nucleares)
            st.markdown(
                f'**Segunda prueba de la Tarea 3: sismos frente a explosiones nucleares.** t = {t2:.3f}, '
                f'p-value = {p2:.4f}. ' + (
                    'Como p > 0.05, la magnitud por sí sola no permite distinguir una explosión nuclear de un '
                    'sismo; lo que las diferencia es la profundidad, casi cero en las explosiones.'
                    if p2 >= 0.05 else 'Con estos filtros la diferencia sí es significativa.')
            )

# ---------------------------------------------------------------------------
# Hallazgos (narrativa para audiencia no técnica). Usa TODO el catálogo,
# sin filtros, porque son las conclusiones de la Tarea 3.
# ---------------------------------------------------------------------------
with tab_hal:
    st.subheader('Hallazgos: lo que dicen los datos, en palabras sencillas')
    st.caption('Esta sección describe el catálogo completo (sin filtros), que es el que analicé en la Tarea 3.')

    st.markdown('### 1. ¿Qué analicé?')
    st.markdown(
        'Analicé el catálogo de sismos fuertes del Servicio Geológico de Estados Unidos (USGS): **23,412 eventos '
        'de magnitud 5.5 o más registrados en todo el mundo entre 1965 y 2016**. Un sismo de 5.5 ya puede dañar '
        'construcciones débiles. De cada evento se sabe la fecha, el lugar, qué tan fuerte fue (su magnitud), a '
        'qué profundidad bajo la tierra se originó y si un sismólogo revisó el dato. Me interesa porque estudio '
        'ingeniería y Colombia está en una zona de mucha actividad sísmica.'
    )

    st.markdown('### 2. ¿Qué encontré?')
    st.markdown(
        '- **Cuatro de cada cinco sismos fuertes nacen cerca de la superficie**, a menos de 70 km de profundidad.\n'
        '- **La profundidad no anticipa la fuerza.** Los sismos superficiales, intermedios y profundos tienen casi '
        'la misma fuerza típica (alrededor de 5.7 a 5.8). Eso sí, los dos más fuertes del periodo (9.1 en Sumatra '
        'en 2004 y en Japón en 2011) fueron superficiales.\n'
        '- **Los sismos más fuertes siguen el borde del océano Pacífico**, el llamado Cinturón de Fuego. En un '
        'recuadro alrededor de Colombia hubo 221 sismos fuertes en 52 años, y 75 de ellos se originaron a '
        'profundidad intermedia.\n'
        '- **Cada año aparecen más sismos registrados** (de unos 300 en los años 60 a cerca de 500 desde los 90), '
        'pero con estos datos no se puede saber si hoy tiembla más: lo más probable es que la red de '
        'estaciones que los mide haya crecido y hoy detecte más eventos.'
    )

    g1, g2 = st.columns(2)
    porcentajes = catalogo['porcentajes']
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    nombres = ['Cerca de la superficie\n(0 a 70 km)', 'Profundidad intermedia\n(70 a 300 km)', 'Muy profundos\n(300 a 700 km)']
    barras = ax.barh(nombres[::-1], porcentajes.values[::-1], color=[COLORES[c] for c in ETIQUETAS][::-1])
    ax.bar_label(barras, fmt='%.0f %%', padding=3)
    ax.set_title('¿A qué profundidad nacen los sismos fuertes?')
    ax.set_xlabel('Porcentaje de los sismos (%)')
    ax.set_xlim(0, 100)
    fig.tight_layout()
    mostrar(fig, g1)

    por_anio_total = catalogo['por_anio']
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    ax.plot(por_anio_total.index, por_anio_total.values, color='#0173B2', marker='o', markersize=3)
    ax.annotate('2011: sismo de Japón\ny sus réplicas', xy=(2011, por_anio_total[2011]), xytext=(1975, 640),
                arrowprops={'arrowstyle': '->'})
    ax.set_title('Sismos fuertes registrados cada año')
    ax.set_xlabel('Año')
    ax.set_ylabel('Sismos registrados')
    fig.tight_layout()
    mostrar(fig, g2)

    fuertes = catalogo['fuertes']
    fig, ax = plt.subplots(figsize=(13, 5.5))
    ax.scatter(df['Longitude'], df['Latitude'], s=2, color='#BBBBBB', label='Sismos de 5.5 a 7.4')
    ax.scatter(fuertes['Longitude'], fuertes['Latitude'], s=(fuertes['Magnitude'] - 7) * 60, color='#D55E00',
               alpha=0.7, edgecolor='white', label='Sismos de 7.5 o más')
    ax.set_title('Los sismos más fuertes siguen el borde del océano Pacífico')
    ax.set_xlabel('Oeste  ←  Longitud (°)  →  Este')
    ax.set_ylabel('Sur  ←  Latitud (°)  →  Norte')
    ax.set_xlim(-180, 180)
    ax.set_ylim(-90, 90)
    ax.legend(loc='lower left')
    fig.tight_layout()
    mostrar(fig)

    st.markdown('#### Un hallazgo sobre la calidad de los datos')
    estaciones = catalogo['estaciones']
    h1, h2 = st.columns([3, 2])
    h1.markdown(
        f'**Los sismos más fuertes quedan registrados por más estaciones de medición.** En la mitad de los '
        f'sismos de 5.5 a 5.9 participaron menos de {estaciones.iloc[0]:.0f} estaciones; en los de 7.0 o más, la '
        f'cifra típica sube a unas {estaciones.iloc[-1]:.0f}. Tiene sentido: un sismo grande sacude una zona más '
        f'amplia y alcanza estaciones más lejanas.\n\n'
        f'Pero la relación es solo moderada: hay sismos de la misma fuerza que registraron pocas estaciones y '
        f'otros que registraron muchas, porque también influye dónde ocurrió el sismo y en qué año (la red ha '
        f'crecido). Y va en un solo sentido: **poner más estaciones no vuelve los sismos más fuertes**, solo '
        f'hace que se midan mejor.\n\n'
        f'**Qué hacer con esto:** antes de comparar sismos de distintas épocas o regiones, revisar cuántas '
        f'estaciones los midieron; un sismo con pocas estaciones tiene un dato menos confiable.'
    )
    fig, ax = plt.subplots(figsize=(5.5, 4))
    barras = ax.bar(estaciones.index.astype(str), estaciones.values, color='#56B4E9')
    ax.bar_label(barras, fmt='%.0f', padding=2)
    ax.set_ylim(0, estaciones.max() * 1.15)
    ax.set_title('Estaciones que registraron\nun sismo típico, según su fuerza')
    ax.set_xlabel('Magnitud del sismo')
    ax.set_ylabel('Estaciones (valor típico)')
    fig.tight_layout()
    mostrar(fig, h2)
    st.caption(f'Calculado con los {catalogo["n_estaciones"]:,} sismos que tienen el dato de estaciones.')

    st.markdown('### 3. ¿Qué significa?')
    st.markdown(
        '- Como la mayoría de los sismos fuertes nacen cerca de la superficie, que es donde están las '
        'construcciones, **son el escenario principal para diseñar edificaciones**.\n'
        '- Como la profundidad no anticipa la fuerza, **un sismo profundo no debe tomarse como inofensivo** solo '
        'por ser profundo.\n'
        '- Colombia está junto al Cinturón de Fuego, así que **el riesgo sísmico es real y frecuente**, y no viene '
        'solo de sismos superficiales.\n'
        '- Como hoy se mide mejor que en 1965, **comparar décadas sin cuidado puede llevar a conclusiones '
        'equivocadas**, por ejemplo creer que los sismos han aumentado.'
    )

    st.markdown('### 4. ¿Qué se recomendaría?')
    st.markdown(
        '1. **Priorizar los sismos superficiales** en el diseño y refuerzo de edificaciones, sin descartar los de '
        'profundidad intermedia, que en la zona de Colombia son una parte grande (75 de 221).\n'
        '2. **Usar la magnitud, no la profundidad,** para dimensionar el peligro de un sismo.\n'
        '3. **Comparar periodos solo con datos medidos de forma parecida**, por ejemplo desde 1980, cuando casi '
        'todos los registros ya eran revisados por un sismólogo.\n'
        '4. **Para decisiones en Colombia, complementar este catálogo** con los datos del Servicio Geológico '
        'Colombiano y con las zonas de amenaza sísmica de la norma de construcción NSR-10.'
    )

# ---------------------------------------------------------------------------
# Acerca del análisis
# ---------------------------------------------------------------------------
with tab_ace:
    st.subheader('Acerca del análisis')
    st.markdown(
        '- **Datos:** U.S. Geological Survey (2017). *Significant Earthquakes, 1965-2016* [conjunto de datos]. '
        'Kaggle. https://www.kaggle.com/datasets/usgs/earthquake-database (archivo `database.csv`, 23,412 filas '
        'y 21 columnas).\n'
        '- **Preparación (igual que en la Tarea 3):** corrección de 3 fechas con otro formato, creación del año, '
        'clasificación de la profundidad según el USGS (0-70, 70-300 y 300-700 km) y recuadro aproximado '
        'alrededor de Colombia (4.5° S a 13° N, 80° O a 66° O).\n'
        '- **Limitaciones:** solo incluye sismos de magnitud 5.5 o más; las magnitudes se calcularon con 10 '
        'escalas distintas; las columnas de calidad (errores, estaciones) están vacías en buena parte de los '
        'registros antiguos; y el recuadro de Colombia incluye zonas de países vecinos y del mar.\n'
        '- **Herramientas:** Python, pandas, Matplotlib, Seaborn, SciPy y Streamlit.\n'
        '- **Autor:** Javier Stiven Moncada, grupo 203008069_34. Curso Programación para el análisis de datos '
        '(203008069), Universidad Nacional Abierta y a Distancia (UNAD), 2026.\n'
        '- **Uso de IA:** usé Claude (Anthropic) como apoyo para el código y la revisión del tablero; el uso está '
        'documentado en el notebook de la Tarea 4.'
    )
