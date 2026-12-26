Tarea 4 – Seguridad y control operativo de contenedores Docker

Estudiante: Evelyn Valencia
Proyecto: Portal de pedidos – Comercial Andina

1. Objetivo

Implementar controles de seguridad y funcionamiento que permitan evaluar la aplicación mediante comprobaciones automatizadas.

El proyecto utiliza imágenes Docker publicadas en GitHub Container Registry (GHCR), parametrización mediante variables de entorno y controles operativos automatizados con GitHub Actions.

Se busca verificar la disponibilidad, funcionalidad y rendimiento de la aplicación, identificar vulnerabilidades en la imagen Docker y demostrar la detección y recuperación de una configuración incorrecta sin reconstruir la imagen.

2. Implementación de la aplicación

Se desarrollaron dos versiones de la aplicación:

Versión	Límite predeterminado
1.0	10 pedidos
2.0	20 pedidos

La variable LIMITE_PEDIDOS permite personalizar el límite de pedidos y tiene prioridad sobre el valor predeterminado.

Variables de entorno
Variable	Descripción
APP_VERSION	Identifica la versión de la aplicación.
APP_ENV	Identifica el entorno de ejecución.
LIMITE_PEDIDOS	Establece el límite personalizado de pedidos.
MAINTENANCE_MODE	Controla el modo de mantenimiento.
PORT	Establece el puerto de escucha.

El modo de mantenimiento se mantiene desactivado durante las pruebas.

Endpoints
Ruta	Función
/	Información de la aplicación.
/salud	Comprueba el estado del servicio.
/pedidos/limite	Consulta el límite de pedidos configurado.
3. Archivos de configuración

El proyecto contiene los siguientes archivos principales:

Dockerfile: define la imagen Python 3.12, configura las variables de entorno y ejecuta la aplicación con un usuario no privilegiado.
.dockerignore: evita incorporar archivos y directorios innecesarios al contexto de construcción.
app/main.py: contiene la lógica de la aplicación y sus endpoints.
tests/: contiene las pruebas unitarias.
scripts/: contiene los scripts utilizados para las comprobaciones operativas.
.github/workflows/docker-image.yml: automatiza las pruebas, construcción y publicación de imágenes en GHCR.
.github/workflows/: contiene los workflows de seguridad y control operativo.

La publicación utiliza GITHUB_TOKEN, evitando almacenar credenciales personales en el repositorio.

4. Pruebas unitarias y funcionales

Se ejecutaron las pruebas unitarias mediante:

powershell
python -m unittest discover -s tests -v


Resultado: 7 pruebas aprobadas, 0 errores.

También se verificaron los límites de pedidos:

Configuración	Resultado
APP_VERSION=1.0	10 pedidos
APP_VERSION=2.0	20 pedidos
APP_VERSION=2.0 y LIMITE_PEDIDOS=5	5 pedidos

Se validaron los endpoints /salud y /pedidos/limite mediante solicitudes HTTP.

5. Publicación de imágenes Docker en GHCR

Repositorio de imágenes:

text
ghcr.io/evelynneny/valencia_evelyn_tarea3

Imágenes publicadas
Versión	Etiqueta	Digest SHA-256
1.0	1.0	sha256:bce0b4aa533029bb0e7bd96a572bd6e446aa51f539007ff93913d6ba7c6e7cf9
2.0	2.0	sha256:9429ac4706323919def5fb6082fb1a30c4e25ab29dbc51f102b0b83994483d2c

Las imágenes fueron construidas, validadas y publicadas mediante GitHub Actions.

Ejecuciones de publicación:

https://github.com/evelynNeny/Valencia_Evelyn_Tarea3/actions

6. Ejecución de contenedores y recuperación de versiones

Se ejecutaron dos contenedores simultáneamente desde las imágenes publicadas en GHCR:

pedidos-dev: puerto 8081.
pedidos-test: puerto 8082.
Resultados antes y después del rollback
Escenario	Desarrollo (dev)	Pruebas (test)
Inicial	v2.0 – 5 pedidos	v2.0 – 20 pedidos
Después del rollback	v2.0 – 5 pedidos	v1.0 – 10 pedidos
Evidencias HTTP

Desarrollo:

http
GET http://localhost:8081/pedidos/limite


Resultado:

text
version: 2.0
entorno: dev
limite_pedidos: 5


Pruebas, antes de la recuperación:

http
GET http://localhost:8082/pedidos/limite


Resultado:

text
version: 2.0
entorno: test
limite_pedidos: 20


Pruebas, después de la recuperación:

http
GET http://localhost:8082/pedidos/limite


Resultado:

text
version: 1.0
entorno: test
limite_pedidos: 10

Limitación del rollback

La recuperación de una imagen restaura la versión anterior de la aplicación, pero no revierte automáticamente cambios en bases de datos, estructuras o datos persistentes. Estos cambios requieren estrategias independientes de migración y recuperación.

7. Análisis de seguridad de imágenes Docker mediante Trivy

Se realizó un análisis de vulnerabilidades mediante Trivy 0.77.0 sobre la imagen publicada en GitHub Container Registry:

text
ghcr.io/evelynneny/valencia_evelyn_tarea3:2.0

Resultados del análisis

El análisis identificó 239 hallazgos distribuidos entre los paquetes del sistema operativo Debian 13.8 y los componentes de Python.

Severidad	Debian 13.8	Python	Total
CRITICAL	0	0	0
HIGH	53	0	53
MEDIUM	83	5	88
LOW	68	1	69
UNKNOWN	29	0	29
Total	233	6	239
Interpretación

El análisis no reportó vulnerabilidades de severidad CRITICAL. Sin embargo, se identificaron 53 hallazgos HIGH, principalmente asociados a paquetes del sistema operativo.

También se encontraron seis vulnerabilidades relacionadas con componentes de Python, incluido pip.

Acción recomendada

Se recomienda:

Revisar los hallazgos HIGH e identificar cuáles cuentan con versiones corregidas.
Evaluar la actualización de los paquetes afectados de Debian.
Revisar y actualizar pip y las dependencias de Python cuando corresponda.
Reconstruir una nueva versión de la imagen Docker con las actualizaciones.
Ejecutar nuevamente Trivy para comparar los resultados.

Los hallazgos se documentan como parte del proceso de evaluación y mejora continua de la seguridad de los contenedores.

Herramienta: Trivy 0.77.0.
Imagen analizada: versión 2.0 de Comercial Andina.

8. Control operativo de la aplicación

Se implementó un control operativo automatizado mediante scripts para evaluar la disponibilidad, funcionalidad y rendimiento de la aplicación.

Se utilizaron los siguientes criterios de aceptación:

Indicador	Criterio de aceptación
Disponibilidad /salud	HTTP 200
Funcionalidad /pedidos/limite	Límite esperado de 5 pedidos
Tasa de errores	Máximo 1 %
Latencia p90	Máximo 500 ms
Solicitudes	Mínimo 20 por endpoint y escenario

Se consideran errores las respuestas HTTP diferentes de las esperadas y los resultados funcionales distintos del límite establecido.

El script registra los tiempos de respuesta de las solicitudes y calcula la latencia p90 y la tasa de errores.

Los resultados se evalúan automáticamente para determinar si se cumplen los criterios establecidos.

9. Evaluación de los tres escenarios

Para comprobar el funcionamiento del control operativo se utilizó la misma imagen Docker en los tres escenarios. Únicamente se modificó la variable de entorno LIMITE_PEDIDOS.

Resultados obtenidos
Indicador	Inicial	Problemático	Recuperado
Imagen Docker	2.0	2.0	2.0
Límite configurado	5	20	5
Resultado funcional	Correcto	Incorrecto	Correcto
Solicitudes a /salud	[Resultado real]	[Resultado real]	[Resultado real]
Solicitudes a /pedidos/limite	[Resultado real]	[Resultado real]	[Resultado real]
Tasa de errores	[Resultado real]	[Resultado real]	[Resultado real]
Latencia p90	[Resultado real]	[Resultado real]	[Resultado real]
Resultado del control	APROBADO	FALLIDO	APROBADO
Escenario inicial

Se inició la aplicación con un límite de 5 pedidos.

Se ejecutaron las comprobaciones operativas para verificar la disponibilidad del servicio y el resultado funcional esperado.

Resultado: la aplicación debe responder correctamente y cumplir los criterios de aceptación.

Escenario problemático

Se modificó la variable LIMITE_PEDIDOS a 20, manteniendo la misma imagen Docker.

El control operativo detectó que el resultado funcional no coincidía con el límite esperado de 5 pedidos.

Aunque el servicio puede continuar respondiendo HTTP 200, el resultado funcional es incorrecto.

Resultado: ejecución fallida por incumplimiento funcional.

Escenario recuperado

Se restableció la variable LIMITE_PEDIDOS a 5, sin reconstruir la imagen Docker.

Posteriormente se ejecutaron nuevamente las comprobaciones para verificar la recuperación del funcionamiento esperado.

Resultado: aplicación recuperada y control operativo aprobado.

10. Automatización mediante GitHub Actions

Se incorporó un workflow de GitHub Actions para ejecutar automáticamente las comprobaciones operativas.

El workflow permite:

Verificar la disponibilidad del servicio.
Comprobar la funcionalidad del límite de pedidos.
Medir la tasa de errores.
Calcular la latencia p90.
Detectar configuraciones incorrectas.
Generar una ejecución fallida cuando no se cumplen los criterios de aceptación.
Ejecuciones del control operativo
Escenario	Enlace a la ejecución
Inicial	[Agregar enlace de GitHub Actions]
Problemático	[Agregar enlace de ejecución fallida]
Recuperado	[Agregar enlace de GitHub Actions]

Workflow de control operativo:

https://github.com/evelynNeny/Valencia_Evelyn_Tarea4/actions

11. Conclusiones

La implementación permitió comprobar que la disponibilidad de una aplicación no garantiza por sí sola su correcto funcionamiento.

Mediante el análisis de seguridad con Trivy se identificaron componentes que requieren revisión y actualización para reducir los riesgos asociados a las imágenes Docker.

Los controles operativos permitieron evaluar la disponibilidad HTTP, el comportamiento funcional y los indicadores de rendimiento de la aplicación.

La modificación de LIMITE_PEDIDOS permitió demostrar que una aplicación puede responder correctamente a las solicitudes HTTP y, aun así, presentar una configuración funcional incorrecta.

La automatización mediante GitHub Actions permite detectar estas situaciones y generar ejecuciones fallidas cuando se incumplen los criterios de aceptación.

Finalmente, la recuperación del límite original demuestra que es posible corregir una configuración incorrecta sin reconstruir la imagen Docker.

12. Repositorio

Repositorio del proyecto:

https://github.com/evelynNeny/Valencia_Evelyn_Tarea4

Repositorio de imágenes Docker:

https://github.com/evelynNeny/Valencia_Evelyn_Tarea3

Registro de imágenes GHCR:

https://github.com/evelynNeny/Valencia_Evelyn_Tarea3/pkgs/container/valencia_evelyn_tarea3