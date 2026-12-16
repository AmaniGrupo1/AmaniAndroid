# Diario emocional

Registro personal del paciente que funciona **sin conexión**: Room es la fuente de verdad y un trabajo de WorkManager sincroniza con el backend cuando hay red. Esta página describe el diseño real del código y sus límites actuales.

## Cómo funciona

```mermaid
flowchart LR
    UI["DiarioEmocionalScreen"] --> VM["DiarioEmocionalViewModel"]
    VM --> REPO["DiarioEmocionalRepository"]
    REPO --> DAO[("Room: entradas_diario_emocional")]
    REPO -->|"enqueueImmediateSync()"| MGR["DiarioSyncManager"]
    MGR --> WK["SyncDiarioWorker"]
    WK -->|"push y pull"| API["DiarioApi (REST)"]
    WK --> DAO
```

1. El paciente rellena un asistente de tres pasos (emoción, intensidad, contexto) y la entrada se guarda en Room con un estado de sincronización.
2. El repositorio encola una sincronización inmediata que exige red.
3. `SyncDiarioWorker` envía primero los cambios locales (*push*) y luego descarga las entradas del servidor (*pull*).

## Datos locales

La base `amani_local.db` (clase `AmaniDatabase`, versión 2) contiene una única tabla, `entradas_diario_emocional`:

| Columna | Tipo | Notas |
|---|---|---|
| `id` | `Long` autogenerado | Clave local |
| `titulo`, `contenido`, `emocion` | texto | La emoción se guarda como etiqueta o subemoción (por ejemplo «Éxtasis») |
| `intensidad` | `Int` | El repositorio la acota a 1–10 |
| `createdAt`, `updatedAt` | `Long` | Milisegundos |
| `remoteId` | `Long?` | Identificador en el backend, vacío hasta la primera sincronización |
| `syncStatus` | texto | `SYNCED`, `PENDING_CREATE`, `PENDING_UPDATE` o `PENDING_DELETE` |
| `lastSyncAttempt` | `Long?` | Solo se escribe; ningún código lo lee todavía |

La migración `MIGRATION_1_2` añadió `remoteId`, `syncStatus` (por defecto `SYNCED`) y `lastSyncAttempt`. La base **no exporta esquemas** (`exportSchema = false`) y no hay tests de migración.

## Estados de sincronización

| Acción del usuario | Estado resultante |
|---|---|
| Crear una entrada | `PENDING_CREATE` |
| Editar una entrada ya sincronizada (tiene `remoteId`) | `PENDING_UPDATE` |
| Editar una entrada que nunca llegó al servidor | `PENDING_CREATE` |
| Eliminar | `PENDING_DELETE` (borrado lógico: la lista oculta estas entradas) |
| Sincronización correcta | `SYNCED` |

## Reglas de sincronización

**Envío (*push*).** Se procesan por este orden: altas, ediciones, bajas. Una baja sin `remoteId` se elimina directamente. **Ante el primer error se detiene todo el envío** y el trabajo devuelve `Result.retry()`: no distingue errores permanentes de transitorios, no configura un backoff propio ni limita los reintentos, y el trabajo no es único, así que varias pulsaciones generan varios.

**Descarga (*pull*).** Pide `GET /api/diario-emocion/paciente/{idPaciente}` con el `idPaciente` de la sesión; sin sesión falla. Para cada entrada remota:

- Si no existe en local (por `remoteId`), se inserta como `SYNCED`.
- Si existe y está `SYNCED`, gana el servidor cuando su fecha es posterior a `updatedAt` local.
- Si existe y tiene cambios pendientes, **gana lo local**.

**Cuándo se sincroniza.** Se encola tras guardar, tras eliminar y al pulsar el botón de sincronizar de la barra superior. La función `enqueuePeriodicSync()` (cada 15 minutos) está escrita, pero **ningún código la invoca**, de modo que hoy no hay sincronización periódica ni al abrir la pantalla ni al iniciar sesión.

## Endpoints

Base `/api/diario-emocion` (interfaz `DiarioApi`):

| Método | Ruta | Uso |
|---|---|---|
| `GET` | `/paciente/{idPaciente}` | Descarga (*pull*) |
| `POST` | `/` | Alta (*push*) |
| `PUT` | `/{id}` | Edición (*push*) |
| `DELETE` | `/{id}` | Baja (*push*) |
| `GET` | `/` y `/{id}` | Declarados, sin ningún llamador |

## Pantalla

`DiarioEmocionalScreen` usa un `HorizontalPager` de tres pasos: **emoción** (rueda de Plutchik con 8 emociones y subemociones), **intensidad** (control de 1 a 10 con etiquetas Leve, Moderado y Extremo) y **contexto** (texto de hasta 500 caracteres con contador). Debajo se lista el historial con editar y eliminar. El título y el contenido son obligatorios.

## Limitaciones conocidas

- La interfaz **no muestra el estado de sincronización** de cada entrada ni pide confirmación al eliminar.
- **Privacidad en dispositivos compartidos:** la tabla no tiene columna de usuario y el cierre de sesión no vacía Room (ni siquiera se llama a `logout()` desde la interfaz). Quien inicie sesión después en el mismo dispositivo podría ver las entradas anteriores. Además, `allowBackup` está activo y las reglas de copia no excluyen `amani_local.db`.
- **Conflictos poco precisos:** el envío usa la fecha de creación como `fecha` y el servidor no devuelve `updatedAt`, así que una edición hecha desde otro dispositivo difícilmente prevalecerá sobre la local.
- **Borrados remotos:** el *pull* solo recorre las entradas del servidor; una entrada ya sincronizada que se borra allí permanece en local.
- **Posibles duplicados:** si el servidor recibe un alta pero la respuesta se pierde, el reintento la vuelve a crear (no hay clave de idempotencia). Es una inferencia del código, no un caso reproducido.
- **Cobertura:** hay tests del repositorio y del ViewModel, pero ninguno del gestor de sincronización, del trabajador, del DAO, de la migración ni de la pantalla.

## Siguientes pasos

- Añade una tabla siguiendo [Añadir una tabla Room](../guias/anadir-tabla-room.md).
- Consulta las prioridades de mejora en el [roadmap](../roadmap.md).
- Revisa la [capa de datos](../arquitectura/datos-y-persistencia.md).
