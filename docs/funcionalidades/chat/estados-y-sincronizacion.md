# Estados y sincronización

Cómo calcula el chat V2 el estado de cada mensaje, qué evidencia hay detrás de cada uno, cómo combina las tres fuentes de la lista y cómo gestiona los listeners de Firebase.

## Estados de mensaje

El enum `MessageStatus` declara `SENDING`, `SENT`, `DELIVERED`, `READ`, `PENDING_RETRY` y `FAILED`, pero el chat V2 solo produce cuatro:

| Estado | Cuándo aparece | Evidencia |
|---|---|---|
| `SENDING` | El mensaje de texto se acaba de enviar y aún no ha vuelto del listener | Estado local del ViewModel |
| `SENT` | El nodo existe en el listener con `leido = false` | `onChildAdded` de Firebase |
| `READ` | El otro participante puso `leido = true` | `onChildChanged` de Firebase |
| `FAILED` | La escritura devolvió un error y el nodo no llegó al listener | Excepción del SDK |

```mermaid
stateDiagram-v2
    [*] --> SENDING: sendText()
    SENDING --> SENT: el listener devuelve el nodo
    SENDING --> FAILED: error de escritura
    FAILED --> SENDING: retrySend(id)
    SENT --> READ: el otro lee (leido = true)
```

!!! warning "`SENT` no garantiza que el servidor lo tenga"
    La persistencia de Realtime Database está activada, así que el listener devuelve el nodo con la misma clave **antes** de que el servidor lo confirme (incluso sin conexión). Por eso `SENT` significa «escrito y visible» y no «recibido por el servidor» ni «entregado». `DELIVERED` y `PENDING_RETRY` nunca se producen: el segundo solo lo usaba el caso de uso del chat V1, y para el primero no hay evidencia posible en Realtime Database.

El icono de la burbuja muestra una marca simple para `SENT` y doble para `READ`; las llamadas de V2 a `StatusIcon` pasan siempre `isDelivered = false`.

## Estado de la pantalla

`ChatUiStateV2` es un único objeto observable; los avisos de un solo uso (desplazar, mostrar un snackbar) viajan aparte por un `SharedFlow` sin repetición, para que no se reproduzcan tras una rotación.

| Campo | Significado |
|---|---|
| `messages` | Lista ordenada por `timestamp` y, a igualdad, por `id` |
| `isLoadingInitial`, `isLoadingMore` | Carga inicial y carga de una página antigua |
| `uploadState` | `Idle`, `Uploading`, `Failed` o `Success` de la última subida |
| `error` | Mensaje para mostrar en un snackbar y limpiar después |
| `hasMoreMessages` | `false` cuando una página antigua llega vacía |
| `canSendMessages` | Se pone a `false` si el listener falla, pero **ninguna pantalla lo consume todavía** |
| `audioUiState` | Estado del reproductor de notas de voz |

`ChatEvent` tiene dos casos: `ScrollToBottom` y `ShowSnackbar(message, actionLabel, retryMessageId)`. El progreso de subida no se actualiza (siempre `0f`), así que el texto «Subiendo…» nunca se muestra.

## Tres fuentes para una lista

`ChatViewModelV2` mantiene por separado:

- **`liveMessages`:** los últimos 20 mensajes, alimentados por el listener.
- **`olderMessages`:** las páginas antiguas cargadas bajo demanda.
- **`pendingMessages`:** los mensajes enviados que aún no han vuelto del listener.

`publishMessages()` las combina por id con prioridad **viva > pendiente > antigua**, las ordena y publica el resultado. Gracias a esto, un mensaje nuevo no hace desaparecer las páginas antiguas ya cargadas ni un mensaje fallido.

## Paginación y desplazamiento

- **Página:** `PAGE_SIZE = 20`. `loadOlderMessages()` usa como ancla el primer mensaje con `timestamp > 0` y pide `orderByChild("enviadoEn").endAt(ancla - 1).limitToLast(20)`.
- **Disparo:** con `reverseLayout` el índice 0 es el más reciente, así que la lista pide más cuando el último elemento visible está a 3 posiciones del final (`LOAD_MORE_THRESHOLD = 3`).
- **Seguir al último mensaje:** la pantalla se desplaza sola si el mensaje nuevo es propio o si el usuario está a 1 posición del final (`NEAR_BOTTOM_THRESHOLD = 1`). Si está leyendo el historial, no se le interrumpe y aparece el botón **«Mensajes nuevos»**, que desaparece al volver al final.

## Ordenación y compatibilidad de fechas

Realtime Database ordena los números y los textos por separado, así que `enviadoEn` se escribe siempre como número. Al leer, `parseTimestamp` acepta número, texto numérico y fecha ISO-8601 (con o sin desfase horario); los valores ilegibles quedan en `0` y no sirven de ancla de paginación. Los mensajes antiguos guardados como texto siguen ordenándose mal hasta que se migren ([hoja de ruta](../../roadmap.md)).

## Ciclo de vida de los listeners

```mermaid
flowchart TB
    A["ChatViewModelV2.observeMessages()"] --> B["flowCache.getOrPut(chatId#20)"]
    B --> C["callbackFlow + shareIn"]
    C --> D["ChildEventListener + keepSynced(true)"]
    D --> E["Se pierde el último suscriptor"]
    E --> F["5 s de margen (WhileSubscribed)"]
    F --> G["awaitClose: removeEventListener + keepSynced(false)"]
```

- Hay **un listener por sala y tamaño de página**, compartido con `shareIn(WhileSubscribed(5 s), replay = 1)` en un ámbito propio del repositorio (`SupervisorJob + Dispatchers.IO`), de modo que sobrevive a rotaciones y a transiciones cortas.
- La persistencia local se activa con `setPersistenceEnabled(true)`; si la base de datos ya se usó antes, Firebase ignora la llamada.
- Si el listener se cancela (por ejemplo, por permisos), el flujo se cierra con el error.

!!! question "Pendiente de verificar"
    Un error del listener podría no llegar al `catch` del ViewModel, porque `shareIn` no propaga las excepciones del flujo origen a los suscriptores y el ámbito del repositorio no tiene un `CoroutineExceptionHandler`. Es una inferencia a partir de la documentación de `kotlinx.coroutines`, aún sin reproducir. Además, las entradas de `flowCache` no se eliminan nunca del mapa.

## Siguientes pasos

- Revisa los riesgos de acceso en [Seguridad del chat](seguridad.md).
- Consulta qué cubren los tests en [Pruebas y auditoría](pruebas-y-auditoria.md).
