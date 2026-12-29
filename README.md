# API MIRAE · Guía de acceso a los datos

Este repositorio documenta cómo consultar en **Arduino Cloud** las mediciones de aire y suelo de las diez estaciones **MIRAE** del **Proyecto Corea–Chile**. Incluye dos herramientas para obtener la última lectura de cada variable o revisar el historial de un período.

La [colección de Postman](#postman) permite examinar los parámetros de cada solicitud y la respuesta de la API en formato JSON. Desde la [página HTML](#html) puedes elegir una estación en el mapa, graficar sus mediciones y descargar los datos. También puedes [comparar la humedad del suelo](#html-resultados) antes y después de aplicar el filtro y la calibración.

Para revisar la red, consulta el [gráfico semanal](#comunicacion-semanal), el [diagnóstico por estación](#estado-actual) y la [bitácora de intervenciones](#bitacora).

Para consultar Arduino Cloud necesitas las credenciales `client_id` y `client_secret`, que se entregan por separado.

<a id="indice"></a>

## Índice

1. [Estaciones MIRAE](#estaciones)

   - [1.1. Ubicación de las estaciones en terreno](#ubicacion-estaciones)
   - [1.2. Estado de comunicación de la última semana](#comunicacion-semanal)
   - [1.3. Estado actual de las estaciones](#estado-actual)

2. [Diccionario de la API](#diccionario-api)

   - [2.1. Estación e identificador API](#identificadores)
   - [2.2. URL para cada consulta](#api-estructura)
   - [2.3. Variables meteorológicas](#api-meteorologia)
   - [2.4. Variables de suelo](#api-suelo)
   - [2.5. Identificadores de las variables por estación](#propiedades-por-estacion)

3. [Acceso a la API mediante Postman](#postman)

   - [3.1. Importar la colección](#postman-importar)
   - [3.2. Autenticación y selección de variables](#postman-configurar)
   - [3.3. Realizar consultas](#postman-consultar)
   - [3.4. Revisión de la respuesta](#postman-respuesta)

4. [Acceso a la API mediante HTML](#html)

   - [4.1. Abrir la página en Windows](#html-abrir)
   - [4.2. Elegir la estación y consultar](#html-consultar)
   - [4.3. Humedad del suelo, filtro y calibración](#html-resultados)
   - [4.4. Descargar los datos](#html-descargas)

5. [Bitácora](#bitacora)

   - [5.1. INDEF · Chile4](#registro-chile4)
   - [5.2. INDEF · Chile8](#registro-chile8)
   - [5.3. Las Nieves · Chile3](#registro-chile3)
   - [5.4. Las Nieves · Chile7](#registro-chile7)
   - [5.5. Los Peumos · Chile2](#registro-chile2)
   - [5.6. Los Peumos · Chile5](#registro-chile5)
   - [5.7. Los Peumos · Chile6](#registro-chile6)
   - [5.8. Santa Rosa · Chile](#registro-chile)
   - [5.9. Laboratorio Quilamapu · Chile add 1](#registro-chile-add-1)
   - [5.10. Laboratorio Quilamapu · Chile add 2](#registro-chile-add-2)

*Se puede hacer clic en cualquier imagen para verla en tamaño completo.*

<a id="estaciones"></a>

## 1. Estaciones MIRAE

Las estaciones MIRAE permiten seguir las condiciones del ambiente y del suelo en los huertos. La red descrita en esta guía reúne 8 equipos en cuatro predios ubicados entre las regiones de Biobío y Maule: dos en INDEF comuna de Los Ángeles, dos en Las Nieves comuna de Pinto, tres en Los Peumos comuna de Linares y uno en Santa Rosa comuna de Chillán. También incluye dos equipos utilizados en el Laboratorio Quilamapu para ensayos de sensores de humedad del suelo, que próximamente serán instalados en terreno.

En terreno, la instalación cuenta con un mástil, un panel solar y un gabinete para los equipos. El panel y la batería permiten mantener su funcionamiento durante el día y la noche.

Las estaciones MIRAE envían sus mediciones a Arduino Cloud. Esta guía explica cómo consultar la API desde Postman y desde la interfaz HTML desarrollada para el proyecto.

El sensor ambiental RS485 mide la temperatura y la humedad relativa del aire. El sensor infrarrojo RS485 mide la temperatura de la hoja. El sensor de suelo registra la temperatura, la humedad y la conductividad eléctrica.

<table>
  <tr>
    <td align="center" valign="top" width="33%">
      <a href="./imagenes/sensor01.png"><img src="./imagenes/sensor01.png" alt="Sensor de temperatura y humedad relativa del aire" width="280"></a><br>
      <strong>Figura 1.</strong> Sensor ambiental RS485.
    </td>
    <td align="center" valign="top" width="33%">
      <a href="./imagenes/sensor02.png"><img src="./imagenes/sensor02.png" alt="Sensor infrarrojo de temperatura foliar" width="280"></a><br>
      <strong>Figura 2.</strong> Sensor infrarrojo RS485 para medir la temperatura de la hoja.
    </td>
    <td align="center" valign="top" width="33%">
      <a href="./imagenes/sensor03.png"><img src="./imagenes/sensor03.png" alt="Sensor de suelo MIRAE" width="310"></a><br>
      <strong>Figura 3.</strong> Sensor de humedad, temperatura y conductividad eléctrica del suelo.
    </td>
  </tr>
</table>

<a id="ubicacion-estaciones"></a>

### 1.1. Ubicación de las estaciones en terreno

<details open>
<summary><strong>Ver los mapas de los cuatro predios</strong></summary>

<table>
  <tr>
    <td align="center" valign="top" width="50%">
      <a href="./imagenes/mirae_indef.png"><img src="./imagenes/mirae_indef.png" alt="Ubicación de las dos estaciones de INDEF" width="387"></a><br>
      <strong>Figura 4.</strong> INDEF, Los Ángeles. Estaciones Chile4 y Chile8.
    </td>
    <td align="center" valign="top" width="50%">
      <a href="./imagenes/mirae_las_nieves.png"><img src="./imagenes/mirae_las_nieves.png" alt="Ubicación de las dos estaciones de Las Nieves" width="387"></a><br>
      <strong>Figura 5.</strong> Las Nieves, Pinto. Estaciones Chile3 y Chile7.
    </td>
  </tr>
  <tr>
    <td align="center" valign="top" width="50%">
      <a href="./imagenes/mirae_los_peumos.png"><img src="./imagenes/mirae_los_peumos.png" alt="Ubicación de las tres estaciones de Los Peumos" width="387"></a><br>
      <strong>Figura 6.</strong> Los Peumos, Linares. Estaciones Chile2, Chile5 y Chile6.
    </td>
    <td align="center" valign="top" width="50%">
      <a href="./imagenes/mirae_santa_rosa.png"><img src="./imagenes/mirae_santa_rosa.png" alt="Ubicación de la estación de Santa Rosa" width="387"></a><br>
      <strong>Figura 7.</strong> Santa Rosa, Chillán. Estación Chile.
    </td>
  </tr>
</table>

</details>

<a id="comunicacion-semanal"></a>

### 1.2. Estado de comunicación de la última semana

![Última revisión del 21/12/2026](https://img.shields.io/badge/Última_revisión-21%2F12%2F2026-007ec6)

Arduino Cloud registró **16.270 lecturas únicas** en siete días. El gráfico incluye las ocho estaciones MIRAE en terreno. Los dos equipos del Laboratorio Quilamapu se revisan por separado.

El reporte abarca **168 horas**, desde el 14/12/2026 a las 12:40:47 hasta el 21/12/2026 a las 12:40:47, hora de Chile (UTC−3).

<p align="center">
  <a href="./imagenes/estado-estaciones-mirae.png"><img src="./imagenes/estado-estaciones-mirae.png" alt="Gráfico semanal de MIRAE. Chile4, Chile5, Chile6 y Chile8 tenían lecturas recientes. Chile2 dejó de enviar y Chile, Chile3 y Chile7 no registraron datos en la semana." width="1000"></a>
</p>

**Figura 8.** Continuidad de los envíos de las ocho estaciones MIRAE para el último periodo de 7 días.

**Cómo leer el gráfico**

- **Verde** indica que entre una lectura y la siguiente transcurrieron 15 minutos o menos.
- **Rojo** marca un intervalo de más de 15 minutos entre dos lecturas.
- **Amarillo** indica que pasaron más de 15 minutos desde la última lectura hasta el corte sin que se recibiera otra.
- **Gris** cubre el período anterior al primer registro. Si ocupa toda la fila, no hay lecturas en los siete días.

Consulta el [diagnóstico de cada estación](#estado-actual) y su [bitácora](#bitacora) para interpretar los intervalos sin datos.

<a id="estado-actual"></a>

### 1.3. Estado actual de las estaciones

![Última revisión del 21/12/2026](https://img.shields.io/badge/Última_revisión-21%2F12%2F2026-007ec6)

Al cierre del **21 de diciembre de 2026 a las 12:40:47**, cuatro estaciones estaban en línea. **Chile2** llevaba 2 h 27 min sin transmitir. **Chile, Chile3 y Chile7** no registraron lecturas en toda la semana.

Una estación figura **EN LÍNEA** si su última lectura tenía 15 minutos o menos al cierre. Figura **FUERA DE LÍNEA** si la lectura era más antigua o si no hubo registros en toda la semana. La causa de una interrupción requiere verificación en terreno.

**Cuadro 1.** Estado de las estaciones MIRAE al corte del reporte. Selecciona una estación para ver su diagnóstico.

| Predio o ubicación | Estación | Última lectura (hora de Chile) | Estado al corte |
| --- | --- | --- | --- |
| INDEF | [Chile4](#actual-chile4) | 21/12/2026 12:39:51 | En línea |
| INDEF | [Chile8](#actual-chile8) | 21/12/2026 12:39:16 | En línea |
| Las Nieves | [Chile3](#actual-chile3) | Sin registros | Fuera de línea |
| Las Nieves | [Chile7](#actual-chile7) | Sin registros | Fuera de línea |
| Los Peumos | [Chile2](#actual-chile2) | 21/12/2026 10:13:30 | Fuera de línea |
| Los Peumos | [Chile5](#actual-chile5) | 21/12/2026 12:39:54 | En línea |
| Los Peumos | [Chile6](#actual-chile6) | 21/12/2026 12:39:32 | En línea |
| Santa Rosa | [Chile](#actual-chile) | Sin registros | Fuera de línea |
<a id="actual-chile4"></a>

#### INDEF · Chile4 ![EN LÍNEA](https://img.shields.io/badge/EN_LÍNEA-22863a)

Mantuvo la continuidad de las lecturas durante los siete días. La última lectura fue a las **12:39:51**, 56 segundos antes del corte.

[Ver bitácora de Chile4](#registro-chile4) · [Volver al resumen](#estado-actual)

<a id="actual-chile8"></a>

#### INDEF · Chile8 ![EN LÍNEA](https://img.shields.io/badge/EN_LÍNEA-22863a)

Registró lecturas durante toda la semana sin interrupciones superiores a 15 minutos. La última lectura fue a las **12:39:16**.

[Ver bitácora de Chile8](#registro-chile8) · [Volver al resumen](#estado-actual)

<a id="actual-chile3"></a>

#### Las Nieves · Chile3 ![FUERA DE LÍNEA](https://img.shields.io/badge/FUERA_DE_LÍNEA-d73a49)

Resolver temas de comunicación con el módem.

[Ver bitácora de Chile3](#registro-chile3) · [Volver al resumen](#estado-actual)

<a id="actual-chile7"></a>

#### Las Nieves · Chile7 ![FUERA DE LÍNEA](https://img.shields.io/badge/FUERA_DE_LÍNEA-d73a49)

Resolver temas de comunicación con el módem.

[Ver bitácora de Chile7](#registro-chile7) · [Volver al resumen](#estado-actual)

<a id="actual-chile2"></a>

#### Los Peumos · Chile2 ![EN LÍNEA](https://img.shields.io/badge/EN_LÍNEA-22863a)

Esta estación al momento de la visita el Jueves 17 de diciembre tenia conexión, sin embargo la perdió a las 10 AM el 21 de diciembre.

[Ver bitácora de Chile2](#registro-chile2) · [Volver al resumen](#estado-actual)

<a id="actual-chile5"></a>

#### Los Peumos · Chile5 ![EN LÍNEA](https://img.shields.io/badge/EN_LÍNEA-22863a)

Se realizó una visita a terreno el día Jueves  17 de diciembre y se reconfiguró la conexión Wifi en la tarjeta MIRAE.

[Ver bitácora de Chile5](#registro-chile5) · [Volver al resumen](#estado-actual)

<a id="actual-chile6"></a>

#### Los Peumos · Chile6 ![EN LÍNEA](https://img.shields.io/badge/EN_LÍNEA-22863a)

Se realizó una visita a terreno el día Jueves  17 de diciembre y se reconfiguró la conexión Wifi en la tarjeta MIRAE.

[Ver bitácora de Chile6](#registro-chile6) · [Volver al resumen](#estado-actual)

<a id="actual-chile"></a>

#### Santa Rosa · Chile ![FUERA DE LÍNEA](https://img.shields.io/badge/FUERA_DE_LÍNEA-d73a49)

La estación de Santa Rosa deberá volver a instalarse, originalmente esta tarjeta presento problemas en laboratorio. [historial anterior al 14/12](#html-consultar).

[Ver bitácora de Chile](#registro-chile) · [Volver al resumen](#estado-actual)

<a id="actual-chile-add-1"></a>

<a id="diccionario-api"></a>

## 2. Diccionario de la API

Esta sección reúne los identificadores de las estaciones, las propiedades de medición y las etiquetas que aparecen en la respuesta JSON de la API de Arduino Cloud en la colección **MIRAE | Arduino Cloud API (v04)**. Los nombres de los campos se mantienen tal como se entregan en la API o se definen en la colección para que puedan reconocerse al revisar la consulta y el JSON devuelto.

La base de la API utilizada por la colección es [https://api2.arduino.cc/iot/](https://api2.arduino.cc/iot/). Para autenticarse, la colección no utiliza una API Key manual en cabecera: gestiona el acceso automáticamente mediante Client Credentials ([https://api2.arduino.cc/iot/v1/clients/token](https://api2.arduino.cc/iot/v1/clients/token)) a partir de client_id y client_secret (y organization_id si corresponde), configurados en las Variables de la colección y entregados de forma externa.

La API trabaja con marcas de tiempo en formato ISO 8601 UTC (por ejemplo, AAAA-MM-DDTHH:mm:ssZ o con milisegundos y Z). En las consultas históricas, las fechas de inicio y término se indican en UTC. El campo `times` de la respuesta también conserva las fechas en UTC. El [cuadro 9](#postman-version-anterior) describe cómo se presentaba la hora de Santiago en la versión anterior de la colección.

> **Colección v04**
>
> Las fechas se editan en **Body → raw → JSON** con los campos `from` y `to`. Esta versión conserva las horas en UTC. Para verlas en hora local, abre el JSON en la [página HTML](#html-descargas) y selecciona **Santiago**.

<a id="identificadores"></a>

### 2.1. Estación e identificador API

El `thing_id` identifica la estación. El `property_id` identifica una variable de esa estación. Las diez estaciones usan los mismos seis nombres de variable en la colección v04, pero **cada combinación de estación y variable tiene un `property_id` propio**.

Por ejemplo, tanto **Chile** (Santa Rosa) como **Chile2** (Los Peumos) miden la humedad del suelo con el nombre `soil1_wet`. Para consultar Chile2, usa el identificador de `soil1_wet` de [Chile2](#propiedades-chile2). Si cambias de estación, selecciona su carpeta en Postman o busca sus identificadores en la [sección 2.5](#propiedades-por-estacion). En el visor HTML basta con elegir el equipo.

**Cuadro 2.** Estaciones MIRAE y sus identificadores en Arduino Cloud. Selecciona el nombre de una estación para ir a su lista de propiedades.

| Predio o ubicación | Nombre (`thing_name`) | Identificador (`thing_id`) |
| --- | --- | --- |
| INDEF | [`Chile4`](#propiedades-chile4) | `5aa359a2-52ad-483f-a730-d7655bfe798c` |
| INDEF | [`Chile8`](#propiedades-chile8) | `54ddf55b-a471-4df9-b759-2226cf0ab921` |
| Las Nieves | [`Chile3`](#propiedades-chile3) | `771a7700-e02c-4b41-9a5b-539ef583b21f` |
| Las Nieves | [`Chile7`](#propiedades-chile7) | `0046f3eb-1543-430c-9e53-b7041f580d62` |
| Los Peumos | [`Chile2`](#propiedades-chile2) | `5695076e-0b98-43c6-ba10-42cf9c3fa9e6` |
| Los Peumos | [`Chile5`](#propiedades-chile5) | `d405bc8c-f869-4eeb-83a1-06f2ae1be82c` |
| Los Peumos | [`Chile6`](#propiedades-chile6) | `5daaa681-939a-46b5-a89a-c542c0fc722c` |
| Santa Rosa | [`Chile`](#propiedades-chile) | `7da1821a-77a6-4472-aab1-6f911dbdbee8` |
| Laboratorio Quilamapu | [`Chile add 1`](#propiedades-chile-add-1) | `85f08a19-b31e-4103-9600-4e1442fa1ce7` |
| Laboratorio Quilamapu | [`Chile add 2`](#propiedades-chile-add-2) | `446aac41-ed71-4287-bc3a-7ff558e81874` |

En la [colección de Postman](./MIRAE-Postman-documentado.json), la descripción general contiene el **Catálogo de estaciones** y las **Propiedades por estación**. La descripción de cada carpeta también incluye los identificadores de ese equipo.

<a id="api-estructura"></a>

### 2.2. URL para cada consulta

**Cuadro 3.** Métodos y rutas de Arduino Cloud para obtener el token y consultar las mediciones.

| Operación | Método y ruta |
| --- | --- |
| Obtener el token de acceso | `POST /v1/clients/token` |
| Consultar el historial | `POST /v2/series/batch_query_raw` |
| Consultar el último dato de cada variable | `POST /v2/series/batch_query_raw/lastvalue` |

**Historial desde una fecha o entre fechas**

En la colección v04, define el período con `from` y `to` en UTC. El ejemplo solicita hasta **1.000 lecturas por bloque** con `series_limit` y [divide los cinco días en dos tramos](#postman-consultar) por variable.

```text
https://api2.arduino.cc/iot/v2/series/batch_query_raw
```

<details>
<summary><strong>Ejemplo anterior de historial con un límite de 10.000 registros</strong></summary>

**Historial desde una fecha o entre fechas:** Permite obtener las mediciones desde un momento determinado hasta el momento actual, sujeto al límite de registros o desde una fecha a otra. Se indica la fecha inicial en `from`. En este ejemplo se solicitan hasta `10000` registros, y si se quiere, se determina fecha final en `to`:

```text
https://api2.arduino.cc/iot/v2/series/batch_query_raw
```

</details>

**Última lectura:** Permite obtener la medición más reciente disponible. No requiere fechas. La lectura puede ser anterior al momento de la consulta, por lo que conviene revisar su fecha y hora.

```text
https://api2.arduino.cc/iot/v2/series/batch_query_raw/lastvalue
```

<a id="variables"></a>

<a id="api-meteorologia"></a>

### 2.3. Variables meteorológicas

**Cuadro 4.** Nombres comunes de las variables de aire y del campo pendiente de identificación. Consulta los [identificadores por estación](#propiedades-por-estacion).

| Nombre de la variable | Medición |
| --- | --- |
| `air1_temp` | Temperatura del aire |
| `air1_humi` | Humedad relativa del aire |
| `non_temp` | La colección v04 aún no confirma qué mide este campo. |

<a id="api-suelo"></a>

### 2.4. Variables de suelo

**Cuadro 5.** Nombres comunes de las variables de suelo. Consulta los [identificadores por estación](#propiedades-por-estacion).

| Nombre de la variable | Medición |
| --- | --- |
| `soil1_wet` | Humedad del suelo. El visor HTML la presenta en porcentaje volumétrico (% v/v). |
| `soil1_temp` | Temperatura del suelo |
| `soil1_ec` | Conductividad eléctrica del suelo |

<a id="propiedades-por-estacion"></a>

### 2.5. Identificadores de las variables por estación

Abre la ficha de la estación que quieres consultar. Cada ficha reúne el `thing_id` del equipo y los seis `property_id` que utiliza la colección v04. Si integras estos datos en una aplicación, busca la variable por su nombre dentro de la estación elegida.

| Consulta | Cómo usar los identificadores |
| --- | --- |
| **Históricos** | Escribe en `q` el prefijo `property.` seguido del `property_id`. Usa el mismo valor de `q` para todos los tramos de esa variable en la misma estación. |
| **Últimos datos** | En cada bloque de `requests`, usa el `thing_id` y el `property_id` de la misma ficha. |

Para comprobar los identificadores en Arduino Cloud, usa `GET https://api2.arduino.cc/iot/v2/things/{thing_id}/properties` con el token de acceso. Reemplaza `{thing_id}` por el identificador de la estación. Busca el nombre de la variable en la respuesta y toma su campo `id` como `property_id`.

<a id="propiedades-chile4"></a>

<details>
<summary><strong>Chile4 · INDEF</strong></summary>

**Estación (`thing_id`)**  `5aa359a2-52ad-483f-a730-d7655bfe798c`

| Variable de Chile4 | `property_id` |
| --- | --- |
| `soil1_wet` | `806c8bcc-34c5-4706-a2a2-be7fb8010ea4` |
| `soil1_temp` | `d481bcb0-20b5-4302-b857-1a8bb16ee135` |
| `soil1_ec` | `0fa5b613-a3f2-49fd-8f4a-47ad4b394424` |
| `air1_temp` | `9f128815-0b25-42f9-8e02-7f044e998a7c` |
| `air1_humi` | `4c2708c3-31d0-4a3b-b159-66db9812dc9d` |
| `non_temp` | `b6fa8f5b-6fb6-42d6-b4f8-da414f4cb476` |

[Volver al cuadro de estaciones](#identificadores)

</details>

<a id="propiedades-chile8"></a>

<details>
<summary><strong>Chile8 · INDEF</strong></summary>

**Estación (`thing_id`)**  `54ddf55b-a471-4df9-b759-2226cf0ab921`

| Variable de Chile8 | `property_id` |
| --- | --- |
| `soil1_wet` | `b856708b-04e8-4e13-9bb1-1e13eb4725ed` |
| `soil1_temp` | `3a4d374e-7102-4d47-bedd-f10e03528246` |
| `soil1_ec` | `fdff112a-b5ee-40ed-8a12-5697cbf47662` |
| `air1_temp` | `6378e36c-1d18-4bd8-9e3d-888c97e5a10d` |
| `air1_humi` | `1b1ab899-1737-41c1-b48c-b197cb2fec4c` |
| `non_temp` | `26957f6f-2077-4d3b-929d-1f096d1b8571` |

[Volver al cuadro de estaciones](#identificadores)

</details>

<a id="propiedades-chile3"></a>

<details>
<summary><strong>Chile3 · Las Nieves</strong></summary>

**Estación (`thing_id`)**  `771a7700-e02c-4b41-9a5b-539ef583b21f`

| Variable de Chile3 | `property_id` |
| --- | --- |
| `soil1_wet` | `ad6f2633-f848-4885-9468-f3ecb1e44bb1` |
| `soil1_temp` | `cabfba63-60a1-4901-8ba3-d73422e410c8` |
| `soil1_ec` | `b976b81a-65bd-48ce-a575-48a14f6e9b45` |
| `air1_temp` | `ca6622f2-3f44-4735-a36e-be2a4c1f4ba7` |
| `air1_humi` | `db74762c-5a8c-40fa-b31b-6712e7747f1c` |
| `non_temp` | `46ad5ea2-9070-4689-b7be-af1ee8846374` |

[Volver al cuadro de estaciones](#identificadores)

</details>

<a id="propiedades-chile7"></a>

<details>
<summary><strong>Chile7 · Las Nieves</strong></summary>

**Estación (`thing_id`)**  `0046f3eb-1543-430c-9e53-b7041f580d62`

| Variable de Chile7 | `property_id` |
| --- | --- |
| `soil1_wet` | `72307351-9227-454e-ad4e-c4be9b05fa38` |
| `soil1_temp` | `231eeb55-e3f5-4f19-98e0-3a7274736c82` |
| `soil1_ec` | `897252fa-8d3c-4842-be0d-311e7decf828` |
| `air1_temp` | `2790a2a1-dd59-40a8-8020-d9f64485e95e` |
| `air1_humi` | `5040ba1d-2c34-4552-aaa2-e360d9e20b18` |
| `non_temp` | `ea266cca-d836-4ea6-a46a-d09efb0af9cf` |

[Volver al cuadro de estaciones](#identificadores)

</details>

<a id="propiedades-chile2"></a>

<details>
<summary><strong>Chile2 · Los Peumos</strong></summary>

**Estación (`thing_id`)**  `5695076e-0b98-43c6-ba10-42cf9c3fa9e6`

| Variable de Chile2 | `property_id` |
| --- | --- |
| `soil1_wet` | `c666ad35-392a-4810-94b1-de092210e362` |
| `soil1_temp` | `deaac57a-8606-417f-868b-5e5d0adefa9c` |
| `soil1_ec` | `78da68dd-6081-40cd-a327-e8fc05c87836` |
| `air1_temp` | `6ad15088-7049-4365-8ad7-417663e4c568` |
| `air1_humi` | `7cb1f99d-e2b6-4252-9727-64ed6e147254` |
| `non_temp` | `d7a2fe61-881e-468c-ae69-90a8993dfb52` |

[Volver al cuadro de estaciones](#identificadores)

</details>

<a id="propiedades-chile5"></a>

<details>
<summary><strong>Chile5 · Los Peumos</strong></summary>

**Estación (`thing_id`)**  `d405bc8c-f869-4eeb-83a1-06f2ae1be82c`

| Variable de Chile5 | `property_id` |
| --- | --- |
| `soil1_wet` | `f2a3f684-844c-47c4-8353-0fc475b98a2d` |
| `soil1_temp` | `c92a6021-7d9a-4161-941c-97cc9d74824f` |
| `soil1_ec` | `ed63cbc6-0dd8-41f6-8fe5-5517d8894a1e` |
| `air1_temp` | `2fed5fda-7f1d-406e-a342-20a1d6a5911f` |
| `air1_humi` | `286e55a7-232d-42ba-8c30-219ef28e0bdd` |
| `non_temp` | `cc9819d2-f7fa-4276-af1e-c07a112beddd` |

[Volver al cuadro de estaciones](#identificadores)

</details>

<a id="propiedades-chile6"></a>

<details>
<summary><strong>Chile6 · Los Peumos</strong></summary>

**Estación (`thing_id`)**  `5daaa681-939a-46b5-a89a-c542c0fc722c`

| Variable de Chile6 | `property_id` |
| --- | --- |
| `soil1_wet` | `44ab41cb-e55d-46d6-ba37-19f8909c1f25` |
| `soil1_temp` | `37c49ab4-efa9-4d3d-b502-75be91805614` |
| `soil1_ec` | `b65fe71d-e290-4e72-a1c8-4fba107d0637` |
| `air1_temp` | `6a3b13f3-2056-425a-89e4-f5313ef37985` |
| `air1_humi` | `9e6ffb31-be9c-483b-b9de-eb6cdc1ca8fe` |
| `non_temp` | `1313271c-9eb5-41e1-8ac4-dde85c750d17` |

[Volver al cuadro de estaciones](#identificadores)

</details>

<a id="propiedades-chile"></a>

<details>
<summary><strong>Chile · Santa Rosa</strong></summary>

**Estación (`thing_id`)**  `7da1821a-77a6-4472-aab1-6f911dbdbee8`

| Variable de Chile | `property_id` |
| --- | --- |
| `soil1_wet` | `29c2006d-7d98-444a-b994-a02241ce4f09` |
| `soil1_temp` | `005ab522-76cb-4af4-ad23-e3ec8248566d` |
| `soil1_ec` | `bd7d7252-d73e-4c27-9a8c-88fc3ebbafe5` |
| `air1_temp` | `4be69490-6a80-4582-b88a-af6558c0a3e0` |
| `air1_humi` | `47d885da-1914-4e43-8de9-c81b1c5b1784` |
| `non_temp` | `e2fe95d7-baad-4759-9ea0-0213f03a18c7` |

[Volver al cuadro de estaciones](#identificadores)

</details>

<a id="propiedades-chile-add-1"></a>

<details>
<summary><strong>Chile add 1 · Laboratorio Quilamapu</strong></summary>

**Estación (`thing_id`)**  `85f08a19-b31e-4103-9600-4e1442fa1ce7`

| Variable de Chile add 1 | `property_id` |
| --- | --- |
| `soil1_wet` | `6d33f723-ba82-4ac5-a64c-db8ca5f3ec3e` |
| `soil1_temp` | `c113ae76-b415-426e-a1cd-6d570798f04b` |
| `soil1_ec` | `31205c58-b744-43fc-8db9-9059716d0a83` |
| `air1_temp` | `859e5da4-220c-4d35-87f9-2bf8abdc8dc3` |
| `air1_humi` | `eb02cce0-52eb-4a52-8f3e-c55109ed2d29` |
| `non_temp` | `173a13af-2351-454e-b37c-790d6f1ff194` |

[Volver al cuadro de estaciones](#identificadores)

</details>

<a id="propiedades-chile-add-2"></a>

<details>
<summary><strong>Chile add 2 · Laboratorio Quilamapu</strong></summary>

**Estación (`thing_id`)**  `446aac41-ed71-4287-bc3a-7ff558e81874`

| Variable de Chile add 2 | `property_id` |
| --- | --- |
| `soil1_wet` | `2f5c5654-d01e-4f47-998e-d606d07ba3da` |
| `soil1_temp` | `a29fe948-10d8-47b8-ad86-ab7113a4780b` |
| `soil1_ec` | `bbb1a20e-c347-49f7-8653-3c702ccdf6f8` |
| `air1_temp` | `65f33b1b-7a82-4ace-bc52-5c9941558759` |
| `air1_humi` | `b0e5ef9d-b4ef-477e-9328-3e7e7ccbaa2d` |
| `non_temp` | `3968b698-a592-422d-a368-7eeae8953793` |

[Volver al cuadro de estaciones](#identificadores)

</details>

<a id="postman"></a>

## 3. Acceso a la API mediante Postman

Para facilitar las pruebas y comprender el funcionamiento de la API, se ha propuesto utilizar **Postman**. A continuación se presenta una guía con los pasos de configuración y una **colección de consultas desarrollada para la API MIRAE**, que simplifica las pruebas y el acceso a los datos de las estaciones.

**Postman** es una aplicación que permite consultar una API y revisar sus respuestas sin necesidad de escribir un programa. En esta guía se utiliza para obtener la última lectura o consultar el historial de una estación MIRAE.

Se puede descargar la aplicación de escritorio desde el [sitio oficial de Postman](https://www.postman.com/downloads/), seleccionando la opción correspondiente al sistema operativo utilizado: Windows, macOS o Linux. En Windows, se debe abrir el archivo `.exe` descargado para instalarla. Luego se podrá importar la colección de consultas proporcionada y configurar la clave de acceso.

Para facilitar el trabajo con Postman, se desarrolló una colección con las dos consultas a la API MIRAE: última lectura, historial desde una fecha o un intervalo de fechas determinado. La colección incluye las consultas configuradas y las instrucciones para utilizarlas.

Para comenzar, se debe descargar el archivo [MIRAE-Postman-documentado.json](./MIRAE-Postman-documentado.json) e importarlo en el espacio de trabajo de Postman. Más abajo se explican los pasos para configurar la colección y consultar los datos.

Las instrucciones de esta sección corresponden a **Postman 12** y se revisaron el **11 de diciembre de 2026**. Los pasos siguientes explican cómo importar la colección, ingresar las credenciales de Arduino Cloud y realizar las consultas.

> **Colección v04**
>
> Cada estación tiene dos solicitudes. **01 | Históricos** reúne las dos opciones de fechas y **02 | Últimos datos** obtiene la lectura más reciente de cada variable. El acceso se configura con `client_id` y `client_secret`.

<a id="postman-importar"></a>

### 3.1. Importar la colección

Necesitas Postman y el archivo [MIRAE-Postman-documentado.json](./MIRAE-Postman-documentado.json).

1. Abre Postman e ingresa a **Workspaces**.
2. Abre tu espacio de trabajo. Si necesitas uno nuevo, selecciona **Create workspace**, escribe `proyecto-corea`, y deja el resto de las opciones por defecto.
3. Dentro del espacio, abre **Import**. Según la versión, puede estar dentro de **Use resources or import**. Selecciona `MIRAE-Postman-documentado.json`; también puedes arrastrarlo a la ventana de importación.
4. Busca **MIRAE | Arduino Cloud API (v04)** en **Collections**. Verás una carpeta por estación.

<details>
<summary><strong>Creación del espacio de trabajo</strong></summary>

<table>
  <tr>
    <td align="center" valign="top" width="50%">
      <a href="./imagenes/postman01.png"><img src="./imagenes/postman01.png" alt="Acceso al menú Workspaces de Postman" width="360"></a><br>
      <strong>Figura 9.</strong> Acceso a <em>Workspaces</em> desde Postman.
    </td>
    <td align="center" valign="top" width="50%">
      <a href="./imagenes/postman02.png"><img src="./imagenes/postman02.png" alt="Listado de espacios y botón Create workspace" width="360"></a><br>
      <strong>Figura 10.</strong> Opción <em>Create workspace</em> en la lista de espacios.
    </td>
  </tr>
  <tr>
    <td align="center" valign="top" width="50%">
      <a href="./imagenes/postman03.png"><img src="./imagenes/postman03.png" alt="Opciones Internal y Blank workspace de Postman" width="360"></a><br>
      <strong>Figura 11.</strong> Configuración de <em>proyecto-corea</em> como espacio interno y en blanco.
    </td>
    <td align="center" valign="top" width="50%">
      <a href="./imagenes/postman04.PNG"><img src="./imagenes/postman04.PNG" alt="Espacio de trabajo de Postman listo para importar" width="360"></a><br>
      <strong>Figura 12.</strong> Espacio <em>proyecto-corea</em> antes de importar la colección.
    </td>
  </tr>
</table>

</details>

<details>
<summary><strong>Así se veía la colección anterior después de importarla</strong></summary>

<p align="center">
  <a href="./imagenes/postman07.png"><img src="./imagenes/postman07.png" alt="Consulta de históricos en la colección anterior de Postman" width="720"></a>
</p>

**Figura 13.** Consultas de la colección anterior de MIRAE. En la versión v04, las solicitudes se agrupan en una carpeta por estación.

</details>

<a id="postman-configurar"></a>

### 3.2. Autenticación y selección de variables

Para la autenticación no necesitas generar tokens manualmente ni repetir este proceso en cada consulta. Una vez que guardes tus credenciales, la colección obtiene y renueva el acceso de forma automática cada vez que presiones Send.

Paso a paso para ingresar tus credenciales:

1. Abre la colección en Postman: En el panel izquierdo **Collections**, haz clic sobre el nombre de esta colección.
2. Ve a la pestaña de **variables**: En la vista principal de la colección, selecciona la pestaña **Variables**.
3. Ingresa tus llaves de acceso como **valores locales**. Deja vacíos los valores compartidos.

   - client_id: Pega aquí el identificador de cliente facilitado.
   - client_secret: Pega aquí la clave secreta facilitada.
   - organization_id: (Opcional) Déjalo vacío, salvo que te indiquen un ID de organización específico.

4. Guarda los cambios: Presiona Ctrl + S (o haz clic en el botón Save en la esquina superior derecha). Este paso es indispensable; si no guardas, la consulta se detendrá por falta de credenciales.

Si tu cuenta requiere una organización, activa también `X-Organization` en **Headers**.

¿Cómo funciona después de guardar? Cada vez que ejecutes una consulta, la colección validará automáticamente si tienes un pase temporal (token) activo. Si no tienes uno o está por vencer, solicitará uno nuevo a Arduino Cloud usando tu `client_id` y `client_secret` sin que tengas que hacer nada adicional. Por seguridad, las credenciales solo se envían a la API oficial de Arduino Cloud (https://api2.arduino.cc/iot/).

Así mismo, para la selección de estación, deberás ingresar a la carpeta que tenga el nombre de dicha estación dentro de la colección, y seleccionar la consulta deseada.

<details>
<summary><strong>Ver cómo ingresar las credenciales y elegir el equipo</strong></summary>

<table>
  <tr>
    <td align="center" valign="top" width="50%">
      <a href="./imagenes/postman05.png"><img src="./imagenes/postman05.png" alt="Variables de acceso de la colección MIRAE en Postman" width="360"></a><br>
      <strong>Figura 14.</strong> Ingreso de las credenciales de Arduino Cloud.
    </td>
    <td align="center" valign="top" width="50%">
      <a href="./imagenes/postman06.png"><img src="./imagenes/postman06.png" alt="Selección de la estación en la colección anterior de MIRAE" width="360"></a><br>
      <strong>Figura 15.</strong> Selección del equipo por variable en la versión anterior. La v04 usa carpetas por estación.
    </td>
  </tr>
</table>

</details>

<details>
<summary><strong>Referencia para versiones de Postman con las columnas Current value e Initial value</strong></summary>

Ingresa `client_id` y `client_secret` en la columna **Current value**. Deja **Initial value** vacío para evitar que la clave quede incluida al exportar la colección.

</details>

<a id="postman-consultar"></a>

### 3.3. Realizar consultas

En el panel izquierdo de Postman, abre la carpeta de la estación y selecciona **01 | Históricos** o **02 | Últimos datos**. La descripción de cada solicitud explica cómo editar el cuerpo de la consulta. Las figuras 16 y 17 muestran ambos ejemplos.

> **Colección v04**
>
> En **Body → raw → JSON** encontrarás los identificadores de las seis variables seleccionadas para esa estación. Si cambias de equipo, abre su carpeta. Puedes comprobar cada identificador en la [sección 2.5](#propiedades-por-estacion).

**01 · Históricos**

El ejemplo de cinco días contiene 12 bloques en `requests`, dos por cada una de las seis variables. Las dos solicitudes de una misma variable comparten el valor de `q` y cubren intervalos consecutivos. La figura 16 muestra el ejemplo de Chile4.

<p align="center">
  <a href="./imagenes/postman10.png"><img src="./imagenes/postman10.png" alt="Bloques de la solicitud de datos históricos en Postman" width="560"></a>
</p>

**Figura 16.** Cuerpo de la consulta de históricos de Chile4. Cada bloque identifica una variable y un intervalo.

- `q` identifica la propiedad. Para consultar `soil1_wet` en Chile4, usa `property.806c8bcc-34c5-4706-a2a2-be7fb8010ea4`.
- `from` y `to` indican el inicio y el término del tramo en UTC.
- `sort` define el orden solicitado y `series_limit` fija el máximo de lecturas por bloque.

**¿Por qué se repite una variable en el historial?** El ejemplo de cinco días divide la consulta en un tramo de tres días y otro de dos. Así se pueden recuperar más de 1.000 lecturas de una misma variable en un envío.

Por ejemplo, el 12 de diciembre de 2026 a las 09:00 en Santiago corresponde a `2026-12-12T12:00:00Z` en UTC.

**02 · Últimos datos**

La consulta devuelve la última lectura disponible de cada variable y su fecha. En `requests` hay seis bloques, uno por variable, sin intervalo de tiempo. Todos comparten el `thing_id` de la estación y cada uno lleva un `property_id` distinto.

<p align="center">
  <a href="./imagenes/postman11.png"><img src="./imagenes/postman11.png" alt="Solicitud de últimos datos en Postman" width="560"></a>
</p>

**Figura 17.** Cuerpo de la consulta de últimos datos con los identificadores de la estación y de la variable.

**Cuadro 6.** Pasos para consultar el historial y los últimos datos en Postman.

| Consulta | Pasos |
| --- | --- |
| 01 · Históricos | En **Body**, conserva los dos bloques de cada variable que te interese para cubrir los cinco días del ejemplo. Para cambiar el período, ajusta `from` y `to` en cada tramo. Haz coincidir el final del primero con el inicio del segundo. Pulsa **Send**. |
| 02 · Últimos datos | Abre **Body** en la carpeta de la estación. Conserva los bloques de las variables que necesites y pulsa **Send**. Para obtener las seis, envía la consulta tal como viene configurada. |

Usa el formato `AAAA-MM-DDTHH:mm:ssZ` para las fechas. La `Z` indica que están en UTC.

**Cuadro 7.** Fechas en UTC y límite de lecturas de un bloque del historial.

| Parámetro | Valor de ejemplo | Significado |
| --- | --- | --- |
| `from` | `2026-11-16T03:00:00Z` | Inicio del período seleccionado. |
| `to` | `2026-11-17T03:00:00Z` | Término del período seleccionado. |
| `series_limit` | `1000` | Cantidad máxima de lecturas por bloque del historial. |

<a id="postman-respuesta"></a>

### 3.4. Revisión de la respuesta

Si aparece **200 OK**, abre **Body** y revisa `responses`. Cada bloque corresponde a una variable y, en el historial, a un tramo de tiempo.

**Cuadro 8.** Campos de la respuesta JSON y su interpretación.

| Campo | Cómo leerlo |
| --- | --- |
| `property_id` | Identifica la variable dentro de la estación consultada. Compruébalo en la [ficha de esa estación](#propiedades-por-estacion). |
| `times` | Fechas y horas de las lecturas en UTC. |
| `values` | El primer valor corresponde a la primera fecha, el segundo a la segunda y así sucesivamente. |
| `status` | Permite revisar si la API procesó el bloque correctamente. |

Un cero es una lectura recibida. Una lista vacía indica que ese bloque no devolvió mediciones.

<a id="postman-version-anterior"></a>

<details>
<summary><strong>Cómo se leían los resultados en Visualize y Console</strong></summary>

*Esta explicación corresponde a la versión que generaba resúmenes. La colección v04 entrega el JSON original en **Body** y utiliza el script solo para gestionar el acceso.*

Si aparece 200 OK, la solicitud se completó correctamente. En Body verás el JSON devuelto por Arduino Cloud (batch_query_raw o batch_query_raw/lastvalue), en Visualize un resumen en horario de Santiago (America/Santiago) y en Console la tabla o los mensajes de advertencia/error.

**Cuadro 9.** Campos y estadísticas de la versión anterior de la colección de Postman.

| Campo/dato | ¿Qué indica? |
| --- | --- |
| Responses | Arreglo con los resultados por propiedad consultada (en el JSON crudo de Body) |
| Property_id | Identificador único de la propiedad dentro de cada objeto en responses (se asocia internamente al nombre de la variable en la colección).|
| Times | Lista de marcas de tiempo (timestamps) en formato ISO/UTC correspondientes a cada lectura devuelta. Ejemplos: ["2026-11-19T03:00:00Z", "2026-11-19T03:10:00Z"] indica lecturas cada ~10 min en UTC (que Visualize convierte a America/Santiago |
| Values | Lista con los valores medidos en el mismo orden y cantidad que times. Ejemplos: [18.4, 18.6] muestra valores numéricos variables; [0, 0, 0] o [21.5, 21.5] (cuando Valores distintos = 1) indica valor repetido o constante en ese tramo (puede ser lectura real estable o anomalía/falla de sensor o comunicación, por lo que conviene revisar el dashboard); [] indica ausencia de datos. |
| Status | Estado general devuelto por la API en el JSON raíz (por ejemplo, "ok" cuando la consulta se procesa correctamente). Si en Visualize no aparece información para una propiedad solicitada, el script muestra "Sin respuesta". |
| Registros/valores distintos | En Visualize y Console, muestran cuántas mediciones llegaron (values.length) y cuántos valores únicos hay en el arreglo (new Set(...)). |
| Primera fecha / ultima fecha | En Visualize y Console, muestran la fecha más antigua y la más reciente de times convertidas a hora de Santiago (America/Santiago). |
| Mínimo/Máximo | En Visualize y Console, muestran el valor numérico mínimo y máximo entre los números finitos de values (o — si no hay números). |

</details>

<a id="html"></a>

## 4. Acceso a la API mediante HTML

Desde el navegador puedes consultar Arduino Cloud, comparar mediciones y descargar los resultados.

<a id="html-abrir"></a>

### 4.1. Abrir la página en Windows

1. Descomprime [MIRAE-Windows_v05.zip](./MIRAE-Windows_v05.zip) y haz doble clic en **`Abrir-MIRAE.exe`**. Si Windows oculta las extensiones, elige el archivo de tipo **Aplicación**.
2. El programa inicia un **servidor local** en tu computador y abre la página en el navegador. Deja la ventana del programa abierta mientras consultas los datos.
3. Comprueba que aparezca **Conexión local**. Ingresa el **Client ID** y el **Client Secret**. Usa **Recordar en este navegador** solo en tu equipo personal.

<p align="center">
  <a href="./imagenes/html01.png"><img src="./imagenes/html01.png" alt="Aplicación Abrir-MIRAE en la carpeta descomprimida" width="654"></a>
</p>

**Figura 18.** Carpeta del visor de MIRAE en Windows con la aplicación `Abrir-MIRAE.exe` seleccionada.

El servidor local conecta la página con Arduino Cloud a través de Internet. Si el navegador no se abre, entra en [http://127.0.0.1:41863/](http://127.0.0.1:41863/) con el programa en ejecución. Al terminar, cierra la pestaña y la ventana del programa.

<a id="html-consultar"></a>

### 4.2. Elegir la estación y consultar

Elige el equipo en **Estación / predio** o en el mapa. Selecciona las **Variables** y el **Tipo de consulta**. Luego pulsa **Consultar**.

**Cuadro 10.** Consultas disponibles en el visor HTML de MIRAE.

| Opción | Qué muestra |
| --- | --- |
| **Últimos datos** | La lectura más reciente de cada variable con su fecha y hora. |
| **Historial** | Los últimos **5 días** por defecto. Puedes elegir **6 h**, **24 h**, **5 d**, **15 d** o ingresar las fechas en hora local. |

<p align="center">
  <a href="./imagenes/html02.png"><img src="./imagenes/html02.png" alt="Vista del mapa y del período de consulta de Chile2" width="780"></a>
</p>

**Figura 19.** Consulta de 15 días para Chile2, en Los Peumos, con la estación seleccionada en el mapa.

<a id="html-resultados"></a>

### 4.3. Humedad del suelo, filtro y calibración

Después de consultar el **Historial**, abre la vista **Tabla** y elige **Humedad del suelo** en el gráfico. Arriba verás los datos originales y abajo podrás comparar las dos curvas procesadas.

**Cuadro 11.** Series de humedad del suelo que se pueden comparar en el visor.

| Curva | Qué representa |
| --- | --- |
| **Gris · Original** | Las lecturas recibidas desde Arduino Cloud. |
| **Azul · Filtrada** | El [filtro Hampel adaptado](https://github.com/Agricultura-Digital/data-filters-korea-project) detecta caídas bruscas al comparar cada lectura con las siete últimas aceptadas. Los valores descartados dejan un espacio en la curva. |
| **Roja · Filtrada y calibrada** | La [calibración MIRAE](https://github.com/Agricultura-Digital/sensor-calibration-korea-project) ajusta la humedad filtrada tomando como referencia el TEROS10. Se aplica la misma fórmula a todos los valores filtrados de las diez estaciones. |

> **Evaluación en terreno**
>
> El filtro y la calibración ya funcionan en la página. Estamos evaluando si en los huertos dan resultados similares a los obtenidos en el laboratorio con Chile3 y Chile7.

<p align="center">
  <a href="./imagenes/html03.png"><img src="./imagenes/html03.png" alt="Comparación de las series de humedad del suelo de Chile2 en Los Peumos" width="780"></a>
</p>

**Figura 20.** Humedad del suelo en Chile2. La curva gris muestra los datos originales, la azul los filtrados y la roja los filtrados y calibrados.

En el ejemplo de la figura 20, el filtro conservó 4.132 de las 4.254 lecturas de humedad del suelo y descartó 122. Las casillas permiten mostrar u ocultar cada curva.

<a id="html-descargas"></a>

### 4.4. Descargar los datos

Usa **Descargar PNG** para guardar las curvas visibles. **CSV filtrado** conserva los valores originales y filtrados. **CSV calibración** incluye también los valores corregidos.

Para revisar una consulta sin conexión, guarda la respuesta con **Descargar JSON completo**. Después abre `MIRAE-consulta_v05.html` y pulsa **Abrir JSON**. En ese caso puedes trabajar sin iniciar el servidor.

<a id="bitacora"></a>

## 5. Bitácora

![Última revisión del 21/12/2026](https://img.shields.io/badge/Última_revisión-21%2F12%2F2026-007ec6)

Abre el registro de una estación para revisar sus interrupciones, mantenciones y acciones realizadas. Las fechas de las observaciones corresponden al [reporte de comunicación](#comunicacion-semanal). La fecha de una intervención puede diferir de la primera lectura registrada después de ella.

<a id="registro-chile4"></a>

<details>
<summary><strong>5.1. INDEF · Chile4</strong></summary>


| Fecha | Situación e impacto en los datos | Acción realizada y resultado |
| --- | --- | --- |
| 14–21/12/2026 | Lecturas continuas durante la semana. | No se observaron intervalos de más de 15 minutos. |

[Volver al diagnóstico de Chile4](#actual-chile4)

</details>

<a id="registro-chile8"></a>

<details>
<summary><strong>5.2. INDEF · Chile8</strong></summary>


| Fecha | Situación e impacto en los datos | Acción realizada y resultado |
| --- | --- | --- |
| 14–21/12/2026 | Lecturas continuas durante la semana. | No se observaron intervalos de más de 15 minutos. |

[Volver al diagnóstico de Chile8](#actual-chile8)

</details>

<a id="registro-chile3"></a>

<details>
<summary><strong>5.3. Las Nieves · Chile3</strong></summary>


| Fecha | Situación e impacto en los datos | Acción realizada y resultado |
| --- | --- | --- |
| 14–21/12/2026 | Sin lecturas en los siete días del reporte. | Causa pendiente de verificación. |

[Volver al diagnóstico de Chile3](#actual-chile3)

</details>

<a id="registro-chile7"></a>

<details>
<summary><strong>5.4. Las Nieves · Chile7</strong></summary>


| Fecha | Situación e impacto en los datos | Acción realizada y resultado |
| --- | --- | --- |
| 14–21/12/2026 | Sin lecturas en los siete días del reporte. | Causa pendiente de verificación. |

[Volver al diagnóstico de Chile7](#actual-chile7)

</details>

<a id="registro-chile2"></a>

<details>
<summary><strong>5.5. Los Peumos · Chile2</strong></summary>


| Fecha | Situación e impacto en los datos | Acción realizada y resultado |
| --- | --- | --- |
| 21/12/2026 | Última lectura a las 10:13:30. A las 12:40:47 todavía no se recibía un nuevo registro. | Quedó pendiente comprobar si se reanudaron los envíos. |

[Volver al diagnóstico de Chile2](#actual-chile2)

</details>

<a id="registro-chile5"></a>

<details>
<summary><strong>5.6. Los Peumos · Chile5</strong></summary>


| Fecha | Situación e impacto en los datos | Acción realizada y resultado |
| --- | --- | --- |
| Por confirmar | Falla del equipo físico n.º 5. | Se instaló el equipo de repuesto n.º 44 con la tarjeta SD del n.º 5. En Arduino Cloud se mantuvo el nombre `chile_750_system 5`. |
| 17/12/2026 | Primera lectura del período a las 15:43:43. No hay registros anteriores en la semana. | Se dejó batería de 7 Ah y se actualizó Wifi. Se obtuvieron lecturas continuas desde esa hora hasta el corte del 21/12. |

[Volver al diagnóstico de Chile5](#actual-chile5)

</details>

<a id="registro-chile6"></a>

<details>
<summary><strong>5.7. Los Peumos · Chile6</strong></summary>


| Fecha | Situación e impacto en los datos | Acción realizada y resultado |
| --- | --- | --- |
| 17/12/2026 | Primera lectura del período a las 14:29:42. No hay registros anteriores en la semana. | Se cambió batería de 5 Ah a 12 Ah y se reconfiguró el Wifi de la tarjeta. Se obtuvo lecturas continuas desde esa hora hasta el corte del 21/12. |


[Volver al diagnóstico de Chile6](#actual-chile6)

</details>

<a id="registro-chile"></a>

<details>
<summary><strong>5.8. Santa Rosa · Chile</strong></summary>


| Fecha | Situación e impacto en los datos | Acción realizada y resultado |
| --- | --- | --- |
| 14–21/12/2026 | Sin lecturas en los siete días del reporte. | Causa pendiente de verificación. |

[Volver al diagnóstico de Chile](#actual-chile)




</details>

[Volver al estado de las estaciones](#estado-actual) · [Volver al índice](#indice)
