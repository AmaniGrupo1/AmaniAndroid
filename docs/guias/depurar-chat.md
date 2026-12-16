# Depurar el chat

Qué comprobar, en orden, cuando un mensaje no se envía, no llega o aparece desordenado en el chat V2. Para el recorrido completo de un mensaje, consulta [Flujo de mensajes](../funcionalidades/chat/flujo-de-mensajes.md).

## 1. ¿Es la sala correcta?

La sala es `{menor}_{mayor}` con los `idUsuario` de los dos participantes y se calcula en `NavGraph`. Si dos usuarios no ven los mensajes del otro, comprueba que ambos usan el mismo `idUsuario` (no el `idPaciente`) y que el nodo `chats/{sala}/messages` existe en la consola de Firebase. `ChatListViewModel` debe pasar el `idUsuario` del interlocutor, no su `idPaciente`.

Si al abrir el chat la pantalla vuelve atrás sola, la ruta no pasó la validación: el usuario de la ruta debe coincidir con `session.idUsuario` y ser distinto del interlocutor.

## 2. ¿Hay sesión en Firebase?

El chat necesita un usuario autenticado en Firebase además del JWT del backend. `AuthRepository.ensureFirebaseAuthenticated()` refresca el token o pide uno nuevo (`GET /api/auth/firebase-token`) y los fallos solo se registran. Si ves `PERMISSION_DENIED`, revisa en la consola (Authentication → Usuarios) el UID de la sesión y que el backend emita el token personalizado. Los registros de `AuthRepository` salen con Timber solo en compilaciones de depuración.

## 3. ¿Qué dicen las reglas?

Las reglas **desplegadas** son `firebase-database-rules.json` y `storage.rules` (las referencia `firebase.json`) y solo exigen usuario autenticado. Las propuestas (`*.proposed*`) no están desplegadas. Compara la pestaña **Reglas** de la consola con el archivo del repositorio. Ver [Seguridad del chat](../funcionalidades/chat/seguridad.md).

## 4. ¿Cómo está el nodo del mensaje?

En la pestaña **Datos** de Realtime Database, un mensaje de texto tiene esta forma:

```text title="chats/7_12/messages/{claveFirebase}"
idSender: 7            (número)
idReceiver: 12         (número)
mensaje: "Hola"
enviadoEn: 1764000000000   (número en milisegundos)
leido: false
idMensaje: 1764000000000
```

Un mensaje **sin `idSender`** se descarta en silencio al leerlo. Si `enviadoEn` es texto (mensajes antiguos), la ordenación y la paginación se rompen: es un problema conocido ([DEC-11](../decisiones/dec-11.md)). Los adjuntos añaden `attachmentType` (`IMAGE` o `AUDIO`), `attachmentUrl` (URL de descarga completa) y `attachmentName`.

## 5. Registros de Logcat

| Etiqueta | Qué cuenta |
|---|---|
| `ChatRepositoryImpl` | «observeMessages cancelado» (con el motivo, p. ej. permisos), «listener eliminado», errores de envío, lectura y subida |
| `ChatViewModelV2` | «Error observando mensajes», «No se pudo asegurar la sesión Firebase», resultado del envío |
| `ChatListViewModel` | Errores al resolver el interlocutor |
| `AuthRepository`, `AuthInterceptor` | Estado del token de Firebase y del JWT |
| `VoiceNote` | Inicio y fin de la grabación de audio |

Un filtro útil desde la línea de comandos:

```bash
adb logcat -s ChatViewModelV2 ChatRepositoryImpl ChatListViewModel AuthRepository AuthInterceptor VoiceNote
```

En compilaciones de release, el archivo `amani_logs.txt` de la app solo recoge los registros de Timber de nivel aviso o error.

## Síntomas frecuentes

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| Spinner infinito | Listener cancelado por permisos | Revisa el motivo en `ChatRepositoryImpl` y las reglas |
| Mensaje en «Enviando…» sin conexión | Escritura en cola de la persistencia local | Es normal; pasa a enviado al reconectar |
| Mensaje en «No se ha enviado» | Error de escritura | Pulsa «Reintentar»; se reenvía con el mismo id, sin duplicar |
| No carga el historial antiguo | Mensajes con `enviadoEn` no numérico | Migrar los datos antiguos |
| Los adjuntos no se reproducen | URL no válida (el reproductor exige que empiece por `http`) o, sin verificar, un desajuste de formato: por debajo de Android 8 se graba M4A pero se sube con extensión `.ogg` | Revisa `attachmentUrl` y el tipo MIME |
| No llegan notificaciones | El token FCM no se registra en el backend | Pendiente en el [roadmap](../roadmap.md) |

## Tests

```bash
./gradlew :app:testDebugUnitTest --tests "org.ies.tierno.applicationamani.presentation.viewmodels.chat.ChatViewModelV2Test"
```

`ChatViewModelV2Test` (9 pruebas) usa un repositorio falso en memoria y no toca Firebase; `ParseTimestampTest` cubre la lectura de fechas. No hay tests del repositorio de Firebase ni de las reglas. El informe HTML queda en `app/build/reports/tests/testDebugUnitTest`.

## Siguientes pasos

- Entiende los estados y la paginación en [Estados y sincronización](../funcionalidades/chat/estados-y-sincronizacion.md).
- Planifica el endurecimiento de reglas en el [roadmap](../roadmap.md).
