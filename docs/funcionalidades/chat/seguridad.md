# Seguridad del chat

Qué protege hoy el chat, qué no, y cómo endurecerlo. Los mensajes de una app de consultas psicológicas son información potencialmente sensible: esta página describe controles técnicos y **no** declara cumplimiento del RGPD, que requiere una auditoría jurídica y organizativa.

## Resumen

| Control | Estado |
|---|---|
| Usuario autenticado en Firebase para leer o escribir | Activo (`auth != null`) |
| Pertenencia a la sala en las reglas de Realtime Database | **No desplegado**: hay una propuesta |
| El remitente del mensaje coincide con la sesión | **No desplegado**: solo se valida el formato del mensaje |
| Acceso a adjuntos solo para los dos participantes | **No desplegado**: cualquier usuario autenticado puede leer y escribir en `chats/**` de Storage |
| La app rechaza abrir una sala con un usuario distinto al de la sesión | Activo, **solo en el cliente** |

## Capas de protección

### En la app

Antes de crear el ViewModel, `NavGraph` comprueba que `currentUserId` de la ruta coincide con `session.idUsuario` y que el interlocutor es otra persona; si no, vuelve atrás. Antes de observar, enviar o subir adjuntos, el ViewModel llama a `AuthRepository.ensureFirebaseAuthenticated()`, que refresca el token de Firebase o pide uno nuevo al backend (`GET /api/auth/firebase-token`) y hace `signInWithCustomToken`. Si falla, solo se registra: «las reglas dirán la última palabra».

!!! warning "El cliente no es una barrera"
    Cualquier comprobación de la app puede saltarse con un cliente modificado. La protección real tiene que estar en las reglas de Firebase y en el backend.

### En Firebase

`firebase.json` despliega `firebase-database-rules.json` y `storage.rules`. Su contenido relevante para el chat:

| Recurso | Regla desplegada | Consecuencia |
|---|---|---|
| `chats/$roomId` (lectura y escritura) | `auth != null` | Cualquier usuario autenticado puede leer o escribir cualquier sala si conoce su identificador, que es predecible (`{menor}_{mayor}`) |
| `chats/$roomId/messages/$id` (validación) | Exige `idMensaje`, `idSender`, `idReceiver` y un `mensaje` de 1 a 2000 caracteres o un `attachmentUrl` | No exige que `idSender` sea quien escribe |
| `typing/` y `users/` | `auth != null` | Sin control por propietario |
| Storage `chats/{chatId}/**` | Lectura y escritura con `auth != null`; escritura de menos de 20 MB | Sin comprobar tipo de contenido ni pertenencia a la sala |
| Índices | Ninguno declarado | `orderByChild("enviadoEn")` se ordena en el cliente |

## Reglas propuestas (no desplegadas)

`firebase-database-rules.proposed.json` y `storage.rules.proposed` están en la raíz del repositorio y no los referencia `firebase.json` ([DEC-13](../../decisiones/dec-13.md)).

- **Lectura** de `chats/$roomId` solo si el identificador tiene la forma `número_número` y empieza o termina por `auth.uid`.
- **Escritura** de un mensaje solo si el remitente coincide con `auth.uid`; el receptor únicamente puede cambiar `leido` a `true` sin tocar el resto.
- **Validación:** `enviadoEn` numérico, remitente distinto del receptor y `$roomId` igual a `remitente_receptor` en cualquiera de los dos órdenes.
- **Índices** `enviadoEn` y `leido` en `messages`.
- **Storage:** solo los participantes, imágenes o audio y menos de 10 MB.

!!! question "Pendiente de confirmar"
    Las reglas propuestas asumen que `auth.uid` es el `idUsuario` numérico. El UID lo decide el backend al emitir el token personalizado y no se puede comprobar desde este repositorio; si no fuera el identificador numérico, las reglas denegarían todo el tráfico. Además, existe un tercer archivo, `database/rules.json`, que tampoco se despliega y declara `.indexOn` en un nivel donde no tiene efecto.

### Cómo desplegarlas con seguridad

1. Confirmar con el backend el formato de `auth.uid`.
2. Probarlas con el emulador de Firebase (hoy no hay tests de reglas): un usuario no participante no debe leer ni escribir, y un participante no debe poder suplantar al otro.
3. Desplegarlas primero en un proyecto de pruebas y después en producción.
4. Migrar los mensajes antiguos con `enviadoEn` no numérico antes de depender de los índices (ver [roadmap](../../roadmap.md)).

## Datos sensibles en registros y notificaciones

- **Notificaciones push:** `AmaniFirebaseMessagingService` muestra notificaciones en el canal `canal_chat`, pero `onNewToken` solo registra el token en el log: no se envía al backend, así que no hay pushes dirigidos. Antes de activarlas, decide qué texto aparece en la pantalla bloqueada para no exponer contenido clínico.
- **Registros:** en compilaciones de depuración `AuthRepository` registra el JWT completo y el token FCM se escribe en el log; `AuthInterceptor` registra los 20 primeros caracteres del JWT con `Log.d` sin condicionarlo a depuración, de modo que también llega a las compilaciones de release. Ver [Seguridad y privacidad](../../calidad/seguridad-y-privacidad.md).
- **Adjuntos:** se guarda la **URL de descarga** completa en el mensaje, no la ruta de Storage, y las reglas desplegadas no limitan quién puede pedirla.
- **Retención:** no existe política de borrado o caducidad de mensajes ni de adjuntos.

## Siguientes pasos

- Planifica el endurecimiento en el [roadmap](../../roadmap.md).
- Depura accesos denegados con la guía [Depurar el chat](../../guias/depurar-chat.md).
- Revisa la postura general en [Seguridad y privacidad](../../calidad/seguridad-y-privacidad.md).
