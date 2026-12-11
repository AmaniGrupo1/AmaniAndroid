# Limitaciones conocidas

Deuda técnica y límites actuales del cliente Android, comprobados contra el código. Cada fila indica dónde está el problema y dónde se hace seguimiento: las decisiones ya tomadas están en el [registro de decisiones](../decisiones/index.md) y el trabajo planificado en el [roadmap](../roadmap.md).

## Configuración y seguridad

| Limitación | Dónde | Detalle |
|---|---|---|
| URL base fijada en cuatro pantallas | `AdminProfileScreen.kt:97`, `PsicologoProfileScreen.kt:97`, `PacienteProfileScreen.kt:118`, `ViewPacientePrincipalScreen.kt:949` | Cada una declara `BASE_URL = "http://192.168.1.175:8080"` (IP de red local) para componer URLs de imágenes, mientras [`RetrofitModule.kt`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/java/org/ies/tierno/applicationamani/di/RetrofitModule.kt) usa la URL de producción. Las fotos de perfil no cargarán fuera de esa red. |
| Tráfico en claro y copias de seguridad permitidos | [`AndroidManifest.xml`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/AndroidManifest.xml) líneas 41 y 49 | `android:allowBackup="true"` y `android:usesCleartextTraffic="true"`. Ver [Manifest y permisos](../referencia/manifest-y-permisos.md). |
| Reglas de Firebase abiertas | `firebase-database-rules.json`, `storage.rules`, `firestore.rules` | Solo exigen usuario autenticado. Hay una propuesta más estricta sin desplegar. Ver [Seguridad del chat](../funcionalidades/chat/seguridad.md). |
| Notificaciones push del chat sin cablear | `AmaniFirebaseMessagingService.kt` | El token FCM no se envía al backend. |

## Build y calidad

| Limitación | Dónde | Detalle |
|---|---|---|
| Dependencia duplicada de Jitsi Meet | [`app/build.gradle.kts`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/build.gradle.kts) líneas 134 y 172 | Declara `jitsi-meet-sdk:8.2.2` y `jitsi-meet-sdk:8.6.0`. |
| Linters en modo permisivo | `app/build.gradle.kts` líneas 266 y 307 | Detekt y ktlint tienen `ignoreFailures = true` y el CI no ejecuta `./gradlew qualityCheck`. |
| Umbral de cobertura bajo | Kover | El mínimo es del 7 %. |

## Código duplicado

- **Dos paquetes de repositorios:** `data/repositorio` (casi todos los repositorios) y `data/repository` (solo el `ChatRepositoryImpl` activo del chat V2). El `ChatRepositoryImpl` de `data/repositorio` pertenece al chat V1, que ya no está conectado.
- **Dos paquetes de componentes de interfaz:** `presentation/ui/componente` y `presentation/ui/components`.
- **Chat V1 inactivo:** `ChatScreen`, `ChatViewModel`, `ChatFirebaseService` y sus casos de uso siguen en el repositorio y en sus tests, pero ninguna ruta los usa ([DEC-12](../decisiones/dec-12.md)).

## Documentación

- El [`Readme.md`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/Readme.md) de la raíz conserva cifras antiguas (`minSdk 24`, `AGP 9.0.1`, `16 rutas`) superadas por la configuración real; la fuente de verdad son [Build y configuración](../referencia/configuracion.md) y [Navegación](../arquitectura/navegacion.md).

!!! question "Pendiente de confirmar"
    Estos datos dependen del equipo y no se pueden verificar en el repositorio:

    - Qué puntos de PLAN-MEJORA.md están asignados para la siguiente iteración del equipo.
    - La licencia aplicable al proyecto antes de su distribución pública.

## Siguientes pasos

- Consulta [Seguridad y privacidad](../calidad/seguridad-y-privacidad.md) para el detalle de la postura de seguridad.
- Revisa el [roadmap](../roadmap.md) para ver cuándo se abordará cada limitación.
- Revisa [Mantener la documentación](../desarrollo/mantener-documentacion.md) para mantener este sitio sincronizado con cada cambio de código.
