# Pruebas y auditoría del chat

Resumen de la auditoría del chat de mensajería (stack V2: `ChatListScreen` → `ChatScreenV2` → `ChatViewModelV2` → `data/repository/ChatRepositoryImpl`, sobre Firebase Realtime Database y Storage, con Koin).

## Diagnóstico inicial

- El stack V1 (`ChatScreen`, `ChatViewModel`, `data/repositorio/*`, `ChatFirebaseService`, `ChatApi`, casos de uso de `generalizado`) no está registrado en Koin ni referenciado desde `main`; solo lo ejercitan tests y `docs/README-CHAT-DIARIO.md`.
- V2 escribe directamente en RTDB (`chats/{min}_{max}/messages/{id}`) y no pasa por `POST /api/chats/messages`.
- La sala se calcula en `NavGraph` como `{min}_{max}` de los `idUsuario`.

El recorrido de un mensaje, los estados y los listeners están en [Flujo de mensajes](flujo-de-mensajes.md) y [Estados y sincronización](estados-y-sincronizacion.md).

## Tabla de auditoría

| ID | Problema | Sev. | Evidencia | Solución | Estado |
|---|---|---|---|---|---|
| A1 | Reglas desplegadas abiertas a cualquier usuario autenticado; `idSender` sin ligar a `auth.uid` | P0 | `firebase-database-rules.json`, `storage.rules`, `firestore.rules` | Propuesta `firebase-database-rules.proposed.json` y `storage.rules.proposed` | **Pendiente**: no desplegada; requiere confirmar el UID del custom token y probar en emulador |
| A2 | `currentUserId` tomado de la ruta | P0 | `NavGraph.kt` (ruta `chat`) | Se exige que coincida con `session.idUsuario` | Implementado (sin ejecutar) |
| B1 | `enviadoEn` escrito como String; tipos mixtos rompen `limitToLast`/`endAt` | P1 | `ChatRepositoryImpl` | Escritura `Long`; `parseTimestamp` tolerante (Long/String/ISO) | Implementado; datos legacy en String siguen ordenándose mal hasta migrarlos |
| B2 | Historial paginado se perdía al llegar un mensaje | P1 | `ChatViewModelV2.observeMessages` | Fuentes separadas `live`/`older`/`pendientes` | Implementado, con test |
| B3 | Mensajes FAILED desaparecían; sin reintento real | P1 | `ChatViewModelV2`, `ChatScreenV2` | `retrySend(id)` idempotente (id = clave Firebase) + botón en burbuja | Implementado, con test |
| B4 | Disparador de paginación apuntaba al extremo equivocado con `reverseLayout` | P1 | `ChatScreenV2` | Basado en último ítem visible | Implementado |
| B5 | Auto-scroll siempre, sin aviso de nuevos | P1 | `ChatViewModelV2`/`ChatScreenV2` | Scroll solo si está cerca del final o es propio; chip «Mensajes nuevos» | Implementado |
| B6 | Sin marcado de lectura, sin refresco de sesión Firebase, errores no visibles | P1 | VM/pantalla | `markAsRead` multi-ruta, `ensureAuthenticated`, snackbar de error | Implementado, con test |
| B7 | Tick «entregado» para todo mensaje enviado | P1 | `ChatScreenV2` | Solo enviado/leído | Implementado |
| B8 | Caché de flujos: `remove` incondicional, `pageSize` ignorado; spinner colgado si el listener inicial se cancela | P2 | `ChatRepositoryImpl` | Clave `chatId#pageSize`, `replayExpirationMillis=0`, cierre con error | Implementado |
| B9 | `AudioHandler` sin `release()`; audio sigue al salir; archivo vacío se enviaba | P2 | `ChatScreenV2` | `DisposableEffect`, pausa en `ON_PAUSE`, comprobación de tamaño | Implementado |
| B10 | FCM no cableado (token no registrado, sin `POST_NOTIFICATIONS` en chat) | P2 | `AmaniFirebaseMessagingService` | Requiere backend | Pendiente |
| B11 | Stack V1 muerto, dos `ChatRepository` con nombre casi igual | P3 | varios | Ver DEC-12 | Pendiente |
| B12 | El pie de foto de una imagen desaparece tras el eco del servidor: `toChatMessage` crea `MessageContent.Image(storageRef)` sin el `mensaje` | P2 | `ChatRepositoryImpl.toChatMessage` | Leer `mensaje` como pie de foto | Pendiente |
| B13 | Imágenes y audios no tienen mensaje optimista ni estado `FAILED`; el progreso de subida nunca avanza | P2 | `ChatViewModelV2.sendMedia` | Insertar el mensaje pendiente y reportar progreso real | Pendiente |
| B14 | `canSendMessages` se calcula pero ninguna pantalla lo usa para deshabilitar el campo de entrada | P3 | `ChatUiState.kt`, `ChatScreenV2.kt` | Consumirlo en `MessageInput` | Pendiente |
| B15 | Las entradas de `flowCache` no se eliminan nunca; un error del listener quizá no llega al `catch` del ViewModel (`shareIn` no propaga el fallo del origen) | P3 | `ChatRepositoryImpl.observeMessages` | Capturar antes de `shareIn` y limpiar la caché | Pendiente; el segundo punto es una inferencia sin reproducir |
| B16 | Comentarios del código desfasados: dicen que se guarda la ruta de Storage (se guarda la URL de descarga) y backoff exponencial (es lineal: 2, 4 y 6 s) | P3 | `ChatRepository.kt`, `ChatMessage.kt`, `ChatRepositoryImpl.kt` | Corregir los comentarios | Pendiente |


## Pruebas

**Qué se ejecuta en CI.** Desde el PR de refuerzo del chat, `ci.yml` ejecuta `testDebugUnitTest` y compila `assembleDebugAndroidTest` en cada pull request; esos tests pasan. Los tests de instrumentación se compilan en CI, pero ningún workflow los ejecuta en un dispositivo; lánzalos en local con `./gradlew connectedDebugAndroidTest` (emulador o móvil conectado).

| Archivo | Cubre | Pila |
|---|---|---|
| `ChatViewModelV2Test` (9 tests, repositorio falso en memoria) | Mensaje vacío o demasiado largo, envío optimista sin duplicados, `FAILED` y reintento con el mismo id, páginas antiguas que sobreviven a mensajes nuevos, fin del historial, marcado de lectura, error del listener y refresco de sesión | V2 |
| `ParseTimestampTest` (4 tests) | Lectura de `enviadoEn` (número, texto, ISO con y sin desfase, valores ilegibles) | V2 |
| `ChatListViewModelTest` (6 tests) | Interlocutor por rol, sin sesión, rol no soportado y reintento | V2 (lista) |
| `ChatViewModelTest`, `ChatRepositoryImplTest`, `MessageBubbleTest` | Código del chat anterior | V1 inactivo |
| `ChatScreenTest` (`androidTest`, 5 tests de Compose) | Estados de la pantalla `ChatScreen` anterior | V1 inactivo |

**Sin cobertura:** `ChatRepositoryImpl` de V2 (salvo `parseTimestamp`), `ChatScreenV2`, `ChatListScreen`, `AudioHandler`, la subida de adjuntos y las reglas de Firebase (no hay pruebas con el emulador).

## Migración de mensajes legacy (propuesta, no ejecutada)

Los nodos con `enviadoEn` String/ISO deben convertirse a número. Plan: script de administración con el emulador primero; copia previa de `chats/`; reversión restaurando la copia. No se ha ejecutado ninguna migración.

## Siguientes pasos

- Confirma con el backend el formato de `auth.uid` y prueba `firebase-database-rules.proposed.json` en el emulador antes de desplegarla.
- Revisa [Seguridad y privacidad](../../calidad/seguridad-y-privacidad.md) y el [roadmap](../../roadmap.md).
