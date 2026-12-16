# Flujo de mensajes

Recorrido de un mensaje desde que el usuario abre la lista de conversaciones hasta que el otro participante lo lee, con los nombres reales de clases y métodos del chat V2.

```mermaid
sequenceDiagram
    participant U as Usuario
    participant S as ChatScreenV2
    participant V as ChatViewModelV2
    participant R as ChatRepositoryImpl
    participant D as Realtime Database
    U->>S: abre el chat
    S->>V: init: observeMessages()
    V->>R: observeMessages(chatId, 20)
    R->>D: ChildEventListener (últimos 20)
    D-->>R: onChildAdded / Changed
    R-->>V: lista viva
    U->>S: escribe y envía
    S->>V: sendText(texto)
    V->>V: mensaje SENDING (id definitivo)
    V->>R: sendTextMessage
    R->>D: setValue(payload)
    D-->>R: eco del nodo
    R-->>V: el mensaje pasa a SENT
    V->>R: markAsRead (del otro lado)
```

## 1. Lista de conversaciones

`ChatListViewModel` lee la sesión y resuelve el interlocutor según el rol: un paciente obtiene su psicólogo asignado y un psicólogo obtiene su lista de pacientes. El identificador que se usa para el chat es siempre el `idUsuario` del interlocutor, no el `idPaciente`. Los errores posibles son «No hay sesión activa», «Rol de usuario no soportado para chat» y «No tienes pacientes asignados aún». Al pulsar una conversación se navega con `Screens.chat.createRoute(...)`.

## 2. Apertura y validación

En `NavGraph`, la ruta `chat` espera a que la sesión esté cargada, valida los identificadores, calcula `chatId = "${min}_${max}"` y crea `ChatViewModelV2` con Koin pasando `chatId`, `currentUserId` y `otherUserId`.

## 3. Observación

`ChatViewModelV2` arranca `observeMessages()` en `init`: marca `isLoadingInitial`, refresca la sesión de Firebase con `AuthRepository.ensureFirebaseAuthenticated()` y recoge el flujo de `ChatRepository.observeMessages(chatId, 20)`. En cada emisión correcta guarda la ventana viva, recompone la lista visible, apaga la carga y marca como leídos los mensajes pendientes del otro participante.

## 4. Envío optimista

`sendText` recorta el texto, ignora los vacíos y rechaza más de 2000 caracteres con un error. Después crea un `ChatMessage` con `id = repo.newMessageId(chatId)` (la clave definitiva de Firebase), `timestamp` actual y estado `SENDING`, lo guarda en los pendientes y lo muestra con la etiqueta «Enviando…». A continuación emite `ChatEvent.ScrollToBottom`, refresca la sesión y llama a `sendTextMessage`, que escribe en `chats/{sala}/messages/{id}`:

```kotlin title="Campos que escribe ChatRepositoryImpl.sendTextMessage"
idSender      // Long
idReceiver    // Long
mensaje       // texto o pie de foto
enviadoEn     // Long (ms), siempre numérico
leido         // false al crear
idMensaje     // marca de tiempo
```

## 5. Eco y confirmación

Con la persistencia de Firebase activada, el listener devuelve el nodo con la **misma clave** casi de inmediato, incluso sin conexión. `publishMessages()` retira el pendiente cuando su id aparece en la ventana viva y prevalece la versión del servidor, con estado `SENT`. Como reutiliza la clave, no se duplica.

## 6. Error y reintento

Si la escritura falla y el id sigue pendiente, el mensaje pasa a `FAILED`, se emite un snackbar «Error al enviar. Toca para reintentar.» y la burbuja muestra «No se ha enviado · Reintentar». `retrySend(id)` solo acepta mensajes pendientes en `FAILED` y los reenvía con el **mismo id**, de modo que un reintento tras una escritura que sí llegó no crea un duplicado. Si el listener ya devolvió el nodo (escritura local), el mensaje no se degrada a `FAILED`.

## 7. Lectura

`ChatScreenV2` avisa al ViewModel con `onScreenResumed()` y `onScreenPaused()` según el ciclo de vida. Con la pantalla visible, `markIncomingAsRead()` recoge los mensajes de la ventana viva cuyo `senderId` es el del interlocutor y que aún no están leídos, y llama a `markAsRead`, que escribe `leido = true` en una única operación multirruta. El emisor lo ve por `onChildChanged` y su mensaje pasa a `READ`. Los mensajes de páginas antiguas no se marcan.

## 8. Adjuntos

Las imágenes y las notas de voz suben primero a Storage (`chats/{sala}/{marca}.jpg|ogg`) y después se escribe el mensaje con `attachmentType`, `attachmentUrl` y `attachmentName`. A diferencia del texto, **no hay mensaje optimista** ni estado `FAILED` para adjuntos: se muestra una barra de subida indeterminada y, si falla, un snackbar. La subida reintenta hasta 3 veces con esperas de 2, 4 y 6 segundos.

## 9. Salir de la pantalla

Al limpiarse el ViewModel se cancela el progreso del audio y se libera ExoPlayer. Pasados 5 segundos sin suscriptores, el repositorio retira el listener y desactiva `keepSynced`.

## Siguientes pasos

- Detalle de estados, paginación y listeners en [Estados y sincronización](estados-y-sincronizacion.md).
- Si algo no llega, sigue la guía [Depurar el chat](../../guias/depurar-chat.md).
