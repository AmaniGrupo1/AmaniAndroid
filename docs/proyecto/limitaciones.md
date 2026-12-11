# Limitaciones conocidas

Deuda técnica y límites actuales del cliente Android, comprobados contra el código. Cada fila indica dónde está el problema y dónde se hace seguimiento: las decisiones ya tomadas están en el [registro de decisiones](../decisiones/index.md) y el trabajo planificado en el [roadmap](../roadmap.md).

## Configuración y seguridad

| Limitación | Dónde | Detalle |
|---|---|---|
| URL base fijada en cuatro pantallas | `AdminProfileScreen.kt:97`, `PsicologoProfileScreen.kt:97`, `PacienteProfileScreen.kt:118`, `ViewPacientePrincipalScreen.kt:949` | Cada una declara `BASE_URL = "http://192.168.1.175:8080"` (IP de red local) para componer URLs de imágenes, mientras [`RetrofitModule.kt`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/java/org/ies/tierno/applicationamani/di/RetrofitModule.kt) usa la URL de producción. Las fotos de perfil no cargarán fuera de esa red. |
| Tráfico en claro y copias de seguridad permitidos | [`AndroidManifest.xml`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/AndroidManifest.xml) líneas 41 y 49 | `android:allowBackup="true"` y `android:usesCleartextTraffic="true"`. Ver [Manifest y permisos](../referencia/manifest-y-permisos.md). |
| Reglas de Firebase abiertas | `firebase-database-rules.json`, `storage.rules`, `firestore.rules` | Solo exigen usuario autenticado. Hay una propuesta más estricta sin desplegar. Ver [Seguridad del chat](../funcionalidades/chat/seguridad.md). |
| Notificaciones push del chat sin cablear | `AmaniFirebaseMessagingService.kt` | El token FCM no se envía al backend. |
| Sesión y token | `AuthRepository.kt`, `TokenRefreshInterceptor.kt` | El JWT se guarda sin cifrar, un 401 no cierra la sesión y `logout()` no se llama desde ninguna pantalla. Ver [Seguridad y privacidad](../calidad/seguridad-y-privacidad.md). |
| Pagos vacíos en el APK de release | `entrega.yml` | El job de release no aporta `STRIPE_PUBLISHABLE_KEY`, así que el APK publicado compila con la clave vacía. Ver [Publicar una release](../guias/publicar-release.md). |

## Build y calidad

| Limitación | Dónde | Detalle |
|---|---|---|
| Dependencia duplicada de Jitsi Meet | [`app/build.gradle.kts`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/build.gradle.kts) líneas 134 y 172 | Declara `jitsi-meet-sdk:8.2.2` y `jitsi-meet-sdk:8.6.0`. |
| Linters en modo permisivo | `app/build.gradle.kts` líneas 266 y 307 | Detekt y ktlint tienen `ignoreFailures = true` y el CI no ejecuta `./gradlew qualityCheck`. |
| Umbral de cobertura bajo | Kover | El mínimo es del 7 %. |

## Navegación y funcionalidad

- **Sin control de acceso por ruta:** el grafo registra las 47 rutas para todos los roles ([Funcionalidades por rol](../funcionalidades/index.md)).
- **Rol «psicóloga» con tilde:** el login lo envía a la pantalla de paciente aunque la barra inferior lo reconozca.
- **Ruta inexistente:** `ListadoPacientesScreen.kt` navega a `editarPaciente/{id}`, que no está en `Screens.kt`.
- **Rutas sin navegación de entrada:** `questionnaire`, `principalCliente`, `calendario`, `test`, `editarCitaScreen/{citaId}`, `nuevoTicket` y `misTickets`.
- **Cuestionario del paciente sin interfaz operativa:** existen los endpoints, pero ninguna pantalla permite responder.
- **Diario emocional:** sin sincronización periódica programada, sin vaciar Room al cerrar sesión y sin columna de usuario ([detalle](../funcionalidades/diario-emocional.md)).
- **Pestaña «Más» de administración:** desactivada (ruta `null`).

## Código duplicado

- **Dos paquetes de repositorios:** `data/repositorio` (casi todos los repositorios) y `data/repository` (solo el `ChatRepositoryImpl` activo del chat V2). El `ChatRepositoryImpl` de `data/repositorio` pertenece al chat V1, que ya no está conectado.
- **Dos paquetes de componentes de interfaz:** `presentation/ui/componente` y `presentation/ui/components`.
- **Chat V1 inactivo:** `ChatScreen`, `ChatViewModel`, `ChatFirebaseService` y sus casos de uso siguen en el repositorio y en sus tests, pero ninguna ruta los usa ([DEC-12](../decisiones/dec-12.md)).

!!! question "Pendiente de confirmar"
    Estos datos dependen del equipo y no se pueden verificar en el repositorio:

    - Qué puntos de PLAN-MEJORA.md están asignados para la siguiente iteración del equipo.
    - La licencia aplicable al proyecto antes de su distribución pública.

## Siguientes pasos

- Consulta [Seguridad y privacidad](../calidad/seguridad-y-privacidad.md) para el detalle de la postura de seguridad.
- Revisa el [roadmap](../roadmap.md) para ver cuándo se abordará cada limitación.
- Revisa [Mantener la documentación](../desarrollo/mantener-documentacion.md) para mantener este sitio sincronizado con cada cambio de código.
