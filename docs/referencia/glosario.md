# Glosario

Términos del dominio y de la arquitectura tal como se usan en el código y en esta documentación. Las siglas (CI, DTO, UDF…) muestran su significado al pasar el ratón sobre ellas en cualquier página.

## Dominio

Paciente, psicólogo y administración
:   Los tres roles de la app. El rol llega en la sesión (`UserSession.rol`) y decide la barra de navegación y las pantallas disponibles. Ver [Funcionalidades por rol](../funcionalidades/index.md).

Sesión
:   Datos del usuario autenticado guardados en DataStore (`UserSession`): identificador, nombre, rol, correo, idioma y tema.

Cita
:   Sesión programada entre un paciente y su psicólogo, con pago por Stripe y videollamada Jitsi.

Diario emocional
:   Registro personal del paciente que funciona sin conexión con Room y se sincroniza con WorkManager. Ver [Diario emocional](../funcionalidades/diario-emocional.md).

Ticket de soporte
:   Incidencia que abre un usuario desde la app y gestiona administración.

## Chat

Sala de chat (`chatId`)
:   Identificador de la conversación entre dos usuarios con el formato `{menor}_{mayor}` de sus `idUsuario`; ambos participantes calculan la misma sala. Ver [Visión general del chat](../funcionalidades/chat/index.md).

Mensaje optimista
:   Mensaje que aparece en la lista con estado `SENDING` antes de que el servidor lo confirme. Su identificador es la clave definitiva de Firebase, de modo que reenviarlo no genera duplicados.

Estados de mensaje
:   `SENDING`, `SENT`, `READ` y `FAILED`. No existe `DELIVERED`: Realtime Database no informa de la entrega al dispositivo destino. Ver [Estados y sincronización](../funcionalidades/chat/estados-y-sincronizacion.md).

Ventana viva y páginas antiguas
:   El chat observa los últimos mensajes (ventana viva) y carga el historial por páginas bajo demanda; el ViewModel combina ambas con los mensajes pendientes.

## Arquitectura

Caso de uso (*use case*)
:   Clase de `domain/usecases/` con una operación de negocio que orquesta repositorios. Ver [Arquitectura](../arquitectura/index.md).

Repositorio
:   Clase de `data/repositorio/` que coordina Retrofit, Firebase, Room y DataStore. `ChatRepository` es el único con interfaz en `domain/repository/`.

`BaseViewModel`
:   Clase base de muchos ViewModels que reporta excepciones no controladas a `CrashReporter`.

Estado de interfaz (`UiState`)
:   Objeto inmutable que un ViewModel expone como `StateFlow` y que la pantalla Compose dibuja. Los eventos de un solo uso (snackbars, scroll) viajan aparte por un `SharedFlow`.

Koin
:   Librería de inyección de dependencias del proyecto; los módulos viven en `di/`. Ver [Inyección de dependencias](../arquitectura/inyeccion-dependencias.md).

## Calidad y entrega

Dokka
:   Genera la referencia HTML de la API Kotlin que se publica en [Referencia Kotlin](kotlin.md).

Detekt y ktlint
:   Análisis estático y estilo de código; en modo permisivo (`ignoreFailures = true`).

Kover
:   Medición de cobertura con umbral mínimo del 7 % (`koverVerifyDebug`).

Robo test
:   Prueba automática de Firebase Test Lab que explora la app sin guion; solo corre si el repositorio define `TEST_LAB_ENABLED=true`.

APK sin firmar
:   Resultado de `assembleRelease` cuando no hay keystore ni credenciales; el job `release` de `entrega.yml` firma y publica el APK solo en etiquetas `v*`.

ADR
:   Registro de una decisión de arquitectura. Se escriben en `DECISIONES.md` y se publican en el [registro de decisiones](../decisiones/index.md).

## Siguientes pasos

- Recorre la [visión general de la arquitectura](../arquitectura/index.md).
- Consulta las [preguntas frecuentes](../empezar/faq.md).
