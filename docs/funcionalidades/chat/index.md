# Chat entre paciente y psicólogo

Mensajería uno a uno entre un paciente y su psicólogo con texto, imágenes y notas de voz. Funciona sobre **Firebase Realtime Database** (mensajes) y **Firebase Storage** (adjuntos), sin pasar por el backend REST. Esta sección documenta el chat activo, llamado **V2**.

## Qué incluye

| Capacidad | Estado |
|---|---|
| Lista de conversaciones por rol (paciente ve a su psicólogo; psicólogo ve a sus pacientes) | Implementado |
| Mensajes de texto con envío optimista, reintento de los fallidos y límite de 2000 caracteres | Implementado |
| Imágenes con pie de foto y notas de voz (OGG/Opus o M4A según la versión de Android) | Implementado |
| Historial paginado de 20 en 20 y aviso de «Mensajes nuevos» | Implementado |
| Marcado de leído al tener la pantalla visible | Implementado |
| Estados `SENDING`, `SENT`, `READ` y `FAILED` | Implementado; no existe `DELIVERED` |
| Notificaciones push | **Pendiente**: el token FCM no se registra |
| Indicador «escribiendo» y presencia «en línea» | Solo en el chat V1; no existen en V2 |
| Último mensaje, no leídos y búsqueda en la lista | **Pendiente** |
| Reglas de acceso por sala en Firebase | **Propuestas, sin desplegar** |

## Componentes

```mermaid
flowchart LR
    LS["ChatListScreen"] --> LVM["ChatListViewModel"]
    LS -->|"ruta chat/..."| CS["ChatScreenV2"]
    CS --> VM["ChatViewModelV2"]
    VM --> REPO["ChatRepository"]
    REPO --> IMPL["ChatRepositoryImpl"]
    IMPL --> RTDB[("Realtime Database")]
    IMPL --> ST[("Storage")]
    VM --> AUTH["AuthRepository"]
```

| Pieza | Archivo | Responsabilidad |
|---|---|---|
| Lista | `ChatListScreen.kt`, `ChatListViewModel.kt` | Resuelve el interlocutor según el rol y navega al chat |
| Pantalla | `ChatScreenV2.kt` | `LazyColumn` con `reverseLayout`, burbujas, separadores de fecha, entrada de mensajes, grabación de audio |
| Estado | `ChatViewModelV2.kt`, `ChatUiState.kt` | Combina mensajes en vivo, antiguos y pendientes; envío, reintento, lectura y reproductor |
| Contrato | `domain/repository/ChatRepository.kt` | `observeMessages`, `loadOlderMessages`, `sendTextMessage`, `uploadMedia`, `newMessageId`, `markAsRead` |
| Datos | `data/repository/ChatRepositoryImpl.kt` | Listeners de Firebase, escritura, subida y mapeo |
| Inyección | `di/ChatModule.kt` | Repositorio `single` y `ChatViewModelV2` con parámetros de ruta |

La ruta del chat es `chat/{currentUserId}/{otherUserId}/{otherUserName}`. Antes de crear el ViewModel, `NavGraph` comprueba que `currentUserId` coincide con el usuario de la sesión y que no es igual a `otherUserId`; si no, vuelve atrás.

## La sala de chat

Los dos participantes calculan el mismo identificador: `{menor}_{mayor}` con sus `idUsuario`. Por ejemplo, los usuarios 7 y 12 comparten la sala `7_12`. Los mensajes viven en `chats/{sala}/messages/{idMensaje}`.

!!! note "Chat V1 inactivo"
    El código del chat anterior (`ChatScreen`, `ChatViewModel`, `ChatFirebaseService`, `data/repositorio/ChatRepositoryImpl`, los casos de uso de `domain/usecases/generalizado` y `ChatApi`) sigue en el repositorio pero ninguna ruta ni módulo de Koin lo usa. El documento histórico está archivado en `archive/README-CHAT-DIARIO-v1.md`. La retirada está registrada en [DEC-12](../../decisiones/dec-12.md).

## Siguientes pasos

- Sigue el recorrido completo de un mensaje en [Flujo de mensajes](flujo-de-mensajes.md).
- Entiende los estados, la paginación y los listeners en [Estados y sincronización](estados-y-sincronizacion.md).
- Revisa los riesgos en [Seguridad del chat](seguridad.md) y la cobertura en [Pruebas y auditoría](pruebas-y-auditoria.md).
