# 🌎 Sismos significativos en el mundo (1965-2016) — Dashboard interactivo

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://sismos-dashboard-5pbx8thpfxhbjergyb4uwh.streamlit.app)

## Descripción del proyecto

Este proyecto es la fase final del curso **Programación para el análisis de datos** (UNAD). Convierte el análisis exploratorio de datos (EDA) que hice en la Tarea 3 en un **tablero interactivo publicado en internet**, pensado para personas que toman decisiones y no son especialistas en datos. El tablero no es un análisis nuevo: usa los mismos datos, las mismas transformaciones y las mismas conclusiones de la Tarea 3, presentadas de forma interactiva y en lenguaje sencillo.

Usé el catálogo **Significant Earthquakes, 1965-2016** del Servicio Geológico de Estados Unidos (USGS), publicado en Kaggle. Reúne **23,412 eventos de magnitud 5.5 o más** registrados en todo el mundo, con su fecha, ubicación, magnitud, profundidad, tipo de evento y estado de revisión. Lo elegí porque Colombia está en una zona de alta actividad sísmica y, en ingeniería, los sismos son una de las cargas más importantes para diseñar edificaciones.

El tablero responde: ¿dónde ocurren los sismos fuertes?, ¿qué tan fuertes y qué tan profundos son?, ¿cambia algo con el tiempo? y ¿qué tan confiables son los datos? Tiene filtros por zona (todo el mundo o un recuadro alrededor de Colombia), tipo de evento, profundidad, estado del registro, años y magnitud.

## Captura del dashboard

![Dashboard funcionando](dashboard_inicio.png)

![Sección de hallazgos](dashboard_hallazgos.png)

## Dashboard publicado

👉 **https://sismos-dashboard-5pbx8thpfxhbjergyb4uwh.streamlit.app**

## Hallazgos principales

1. **4 de cada 5 sismos fuertes son superficiales** (0 a 70 km de profundidad), que son los que más afectan a las construcciones.
2. **La profundidad no anticipa la fuerza:** la magnitud típica es casi igual en sismos superficiales, intermedios y profundos, y los dos más fuertes del periodo (9.1 en 2004 y 2011) fueron superficiales.
3. **Los sismos más fuertes siguen el borde del océano Pacífico** (Cinturón de Fuego). En un recuadro alrededor de Colombia hubo 221 sismos fuertes, 75 de ellos a profundidad intermedia.
4. **Más registros no significa necesariamente más sismos:** los eventos por año suben de unos 300 a cerca de 500; con estos datos no se puede saber si hoy tiembla más, y lo más probable es que la red de estaciones creció y detecta más eventos.
5. **Los registros automáticos tienen una magnitud media algo mayor que los revisados (6.01 frente a 5.87)**. La diferencia es real pero pequeña, y se explica por la época: el 98 % de los automáticos es anterior a 1980.

## Estructura del repositorio

```
├── app.py                 # Código del dashboard
├── database.csv           # Datos del USGS (2.4 MB)
├── requirements.txt       # Librerías necesarias
├── .streamlit/config.toml # Tema de colores
├── dashboard_*.png        # Capturas de pantalla
└── README.md
```

## Instalación y ejecución local

1. Instalar Python 3.10 o superior.
2. Clonar el repositorio:
   ```bash
   git clone https://github.com/jstiven0107-jpg/sismos-dashboard.git
   cd sismos-dashboard
   ```
3. (Opcional) Crear un entorno virtual:
   ```bash
   python -m venv venv
   source venv/bin/activate      # En Windows: venv\Scripts\activate
   ```
4. Instalar las librerías:
   ```bash
   pip install -r requirements.txt
   ```
5. Ejecutar el dashboard:
   ```bash
   streamlit run app.py
   ```
6. Abrir en el navegador **http://localhost:8501**.

El archivo `database.csv` ya está en el repositorio (2.4 MB, por debajo del límite de 100 MB de GitHub). Si se quiere descargar de la fuente original: https://www.kaggle.com/datasets/usgs/earthquake-database

## Autor

- **Estudiante:** Javier Stiven Moncada — Grupo 203008069_34
- **Curso:** Programación para el análisis de datos (203008069)
- **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD), Escuela de Ciencias Básicas, Tecnología e Ingeniería (ECBTI)
- **Fecha:** diciembre de 2026

Datos: U.S. Geological Survey (2017). *Significant Earthquakes, 1965-2016* [conjunto de datos]. Kaggle. Uso de IA declarado: Claude (Anthropic) como apoyo en el código y la revisión.
