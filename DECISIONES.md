# Decisiones de diseño y arquitectura UI — Amani Android

Registro de decisiones (ADR) del proyecto: ambigüedades o restricciones en conflicto resueltas durante la refactorización a Material Design 3, el módulo de chat y el CI.

> Cada entrada empieza por `## DEC-NN · Título` y declara `**Estado:**` (Aceptada, Pendiente de confirmación, Propuesta, Sustituida) y `**Área:**`. El sitio de documentación genera una página por decisión a partir de este fichero (`scripts/docs/gen_pages.py`): edítalo aquí, no en `docs/`.

---

## DEC-01 · Color de marca y rol de `#CCC0E4` frente a `#6B4E71`

- **Estado:** Pendiente de confirmación
- **Área:** UI y diseño
- **Contexto:** `Color.kt` declara `AmaniPurple = #CCC0E4` como color de marca y lo asigna a `primary`, pero tiene un contraste de **1.68:1** sobre fondos claros. Por eso 6 pantallas definieron por su cuenta `Primary = #6B4E71` ("ciruela", 7.11:1).
- **Opciones:**
  1. Mantener `#CCC0E4` como `primary` → incumple WCAG AA en 149 usos de texto/icono/borde.
  2. Cambiar la semilla a `#6B4E71` → pierde el lila identificativo de Amani (H323 vs H300) y en esquema Fidelity genera un terciario oliva ajeno a la app.
  3. **Usar `#CCC0E4` como semilla con `SchemeContent`**: `primary = #635A79` (T40 del mismo matiz H300, 6.42:1 con blanco) y fijar `primaryContainer = #CCC0E4` con `onPrimaryContainer = #1F1732` (9.97:1).
- **Elegida:** **Opción 3** (pendiente de confirmación). Conserva el lila exacto en contenedores, chips seleccionados y cabeceras, y da un primario de acción que cumple AA holgadamente y queda a ΔE 6.9 del `#6B4E71` usado hoy.

---

## DEC-02 · Dynamic Color (Material You)

- **Estado:** Aceptada
- **Área:** UI y diseño
- **Contexto:** `ApplicationAmaniTheme` tiene `dynamicColor = true` y lo activa cuando `session?.tema == null`. Como `UserSession.tema` no es anulable, solo se activa durante los milisegundos de carga de DataStore (provocando un parpadeo de color en Android 12+) y rompe `isDarkTheme()`.
- **Opciones:**
  1. Arreglarlo y dejarlo activo por defecto en Android 12+.
  2. **Desactivarlo por defecto (`dynamicColor = false`)** para preservar la identidad de marca y la coherencia con los colores semánticos de citas.
- **Elegida:** **Opción 2**.

---

## DEC-03 · Familias tipográficas (máximo 2 vs 3 actuales)

- **Estado:** Pendiente de confirmación
- **Área:** UI y diseño
- **Contexto:** `Type.kt` define **3 familias**: `Roboto` (body/label/titleMedium-Small/headlineSmall), `Nunito` (display* y titleLarge) y `BarlowCondensed` (solo `headlineLarge` y `headlineMedium`, más 2 usos directos en `ListadoPsicologosScreen`). La Fase 3 exige **máximo 2 familias**.
- **Opciones:**
  1. **Mantener `Nunito` (display, headline, titleLarge) + `Roboto` (titleMedium/Small, body, label)** y retirar `BarlowCondensed` (que es un peso Black condensado que choca con el tono calmado de salud mental).
  2. Mantener `BarlowCondensed` + `Roboto` y retirar `Nunito`.
  3. Usar solo `Roboto` en los 15 slots.
- **Elegida:** **Opción 1** (pendiente de confirmación).

---

## DEC-04 · Nombre del punto de entrada del tema (`AppTheme` vs `ApplicationAmaniTheme`)

- **Estado:** Aceptada
- **Área:** UI y diseño
- **Contexto:** El prompt pide `AppTheme(darkTheme, content)`. El proyecto usa `ApplicationAmaniTheme` en `MainActivity` y previews.
- **Opciones:**
  1. Renombrar a `AppTheme` y dejar `@Deprecated typealias` / wrapper `ApplicationAmaniTheme` por compatibilidad.
  2. Reemplazar todas las llamadas por `AppTheme`.
- **Elegida:** **Opción 2** con wrapper temporal durante la migración y eliminación en la limpieza final.

---

## DEC-05 · Colores semánticos de estado (citas, tickets, disponibilidad)

- **Estado:** Pendiente de confirmación
- **Área:** UI y diseño
- **Contexto:** La restricción de paleta pide "como máximo 3 acentos en total", pero el dominio de citas distingue **5 estados** (libre, confirmada, pendiente, ocupada, cancelada) y soporte distingue 3 (abierto, en proceso, cerrado). Hoy se usan ~21 verdes/naranjas/rojos/azules distintos que fallan contraste.
- **Opciones:**
  1. Mapear todos los estados únicamente a `primary`, `secondary`, `tertiary`, `error` y `surfaceVariant` (cero colores extra).
  2. Añadir en `LocalAmaniExtendedColors` solo **2 familias semánticas armonizadas** con el primario (`success` `#006D43`/`#52DF9A` y `warning` `#994704`/`#FFB68C`, con sus pares `on*` y `*Container`), reservadas exclusivamente a indicadores de estado y **siempre acompañadas de icono + texto** (nunca color solo).
- **Elegida:** **Opción 2** (pendiente de confirmación; si prefieres estricto M3 sin `success`/`warning`, aplicamos Opción 1 mapeando confirmada/libre → `primary`/`secondary`, pendiente → `tertiary`, cancelada/ocupada → `error`).

---

## DEC-06 · Colores de Compose en la capa de dominio y `data` (`TicketSoporte.kt` y `SnakeView.kt`)

- **Estado:** Pendiente de confirmación
- **Área:** UI y diseño
- **Contexto:**
  - `domain/models/soporte/TicketSoporte.kt` importa `androidx.compose.ui.graphics.Color` y define 6 `Color(0xFF…)` en el enum `EstadoTicket`.
  - `data/local/juego/SnakeView.kt` es un `android.view.View` ubicado dentro del paquete `data` que usa `Color.parseColor(...)` ×5.
  - La restricción dice: *"No cambies la lógica de negocio, los repositorios, los casos de uso ni la capa de datos. Solo toca lo necesario para el estado de UI"* y el criterio de aceptación exige *"Cero colores hardcodeados fuera de ui/theme"*.
- **Opciones:**
  1. Mover el mapeo de color de `EstadoTicket` a una extensión `@Composable fun EstadoTicket.toContainerColor()` en `presentation/ui/screen/soporte/`, y hacer que `SnakeView` reciba los colores desde `SnakeScreen` (que los lee de `ui/theme`), eliminando los literales hex de ambos archivos sin alterar su lógica.
  2. No tocar `TicketSoporte.kt` ni `SnakeView.kt` y documentarlos como excepción por estar en `domain/` y `data/`.
- **Elegida:** **Opción 1** (pendiente de confirmación), porque los colores en `EstadoTicket` y `SnakeView` son puramente estado/presentación de UI mal ubicados.

---

## DEC-07 · Pantallas huérfanas / duplicadas detectadas en el inventario

- **Estado:** Aceptada
- **Área:** UI y diseño
- **Contexto:** Hay 11 archivos de pantalla que no están conectados a `NavGraph` ni son llamados desde otra pantalla activa:
  - `ChatScreen.kt` y `AudioBubble.kt` (reemplazados por `ChatScreenV2` y `AudioBubbleV2`, aunque `MessageBubbleTest` testea `MessageBubble`).
  - `SettingsClienteScreen.kt` y `SettingsPsicologoScreen.kt` (reemplazados por `SettingsOptionPaciente.kt` y `SettingsPsychologistScreen.kt`).
  - `ConsentimientoScreen.kt`, `OpcionPagoScreen.kt`, `RegistroExitosoScreen.kt`, `Cuestionario.kt`, `TestPacienteScreen.kt`, `HistorialCitasScreen.kt`, `EditarPsicologoAdminScreen.kt`, `GestionDocumentosScreen.kt`.
  - Componentes sin uso: `BarraNavegationInferiorAdmin.kt`, `MenuPrincipal.kt`, `MenuSetting.kt`, `VistaDiariaHoras.kt`, `presentation/components/BottomBar.kt`.
- **Opciones:**
  1. Refactorizar sus tokens igualmente para cumplir el criterio de `grep` = 0 en todo `src/main`, sin borrarlos.
  2. Eliminar el código muerto (salvo lo cubierto por tests).
- **Elegida:** **Opción 1** por defecto para no introducir regresiones inesperadas; los listamos como deuda técnica para borrado si lo autorizas.

---

## DEC-08 · Emojis en `strings.xml` y en logs de ViewModels/repositorios

- **Estado:** Aceptada
- **Área:** UI y diseño
- **Contexto:** Hay 282 emojis en `.kt` (de los cuales ~75 están en `Log.d` / mensajes de ViewModel y el resto en UI) y 97 cadenas con emoji en `res/values/strings.xml` (muchas son títulos de UI como `📋 Información Detallada`, `💾 GUARDAR`, `✅ Contraseña válida`, y otras son frases del diario/bienestar).
- **Decisión:**
  - En **composables y strings de controles/títulos/estados de UI**: se eliminan todos los emojis y se sustituyen por iconos `Icons.Outlined.*` / `Icons.Filled.*` semánticos.
  - En **repositorios/casos de uso**: no se tocan (restricción de no tocar capa de datos/dominio).
  - En **ViewModels**: solo se limpian los emojis que viajan al `UiState` visible por el usuario (ej. mensajes de validación/estado en `PsicologoAgendaViewModel` y `AdminUserViewModel`).

---

## DEC-09 · `WindowSizeClass` (adaptabilidad)

- **Estado:** Aceptada
- **Área:** UI y diseño
- **Contexto:** La Fase 4 indica: *"si la app se usa en tablet o plegables, usa WindowSizeClass; si no, no lo añadas"*, y añadir `material3-window-size-class` requeriría una dependencia nueva.
- **Decisión:** No añadir dependencia nueva salvo que confirmes que la app tiene soporte oficial de tablet/plegables; usamos layouts responsivos con restricciones de ancho máximo (`widthIn(max = 600.dp)`) centrados en pantallas grandes.

---

## DEC-10 · Configuración de keystore de debug en entorno containerizado (`ANDROID_USER_HOME`)

- **Estado:** Aceptada
- **Área:** Entorno de desarrollo
- **Contexto:** Al compilar la tarea `validateSigningDebug` en entornos sandbox o CLI containerizados con Snap, `/home/ivan/.android/debug.keystore.lock` arroja `AccessDeniedException` por permisos del host.
- **Decisión:** Exportar `ANDROID_USER_HOME=/home/ivan/snap/antigravity-cli/common/.android`, garantizando generación y acceso sin fallos al keystore de depuración estándar de Android.

## DEC-11 · `enviadoEn` numérico y reintento idempotente en el chat V2

- **Estado:** Aceptada
- **Área:** Chat
- **Contexto:** V2 escribía `enviadoEn` como String; RTDB ordena números y strings por separado, lo que rompía `limitToLast` y `endAt`. Los reintentos generaban claves nuevas.
- **Opciones:** (a) normalizar a `Long` en escritura y leer de forma tolerante; (b) migrar todo el histórico ya.
- **Elegida:** (a). La migración del histórico se deja como plan sin ejecutar (ver `docs/funcionalidades/chat/pruebas-y-auditoria.md`).
- **Consecuencia:** el id del mensaje es la clave definitiva de Firebase (`ChatRepository.newMessageId`).

## DEC-12 · Stack V1 del chat sin cablear

- **Estado:** Propuesta
- **Área:** Chat
- **Contexto:** `ChatScreen`, `ChatViewModel`, `data/repositorio/*`, `ChatFirebaseService` y casos de uso no se usan desde `main`.
- **Decisión pendiente:** retirarlo junto con sus tests y la documentación asociada. No se ha borrado nada.

## DEC-13 · Reglas de Firebase propuestas, no desplegadas

- **Estado:** Aceptada
- **Área:** Chat
- **Contexto:** las reglas desplegadas no comprueban pertenencia a la sala ni autoría.
- **Decisión:** se añaden `firebase-database-rules.proposed.json` y `storage.rules.proposed` sin referenciarlas en `firebase.json`. Requieren confirmar el formato del UID y pasar pruebas en emulador.

## DEC-14 · Cuatro workflows fusionados en dos (`ci.yml`, `entrega.yml`)

- **Estado:** Aceptada
- **Área:** CI/CD
- **Contexto:** `build_debug_apk.yml` fallaba en `master` en el paso `android-actions/setup-android@v3` (sin llegar a compilar), `firebase_test_lab.yml` recompilaba lo mismo y ningún workflow ejecutaba los tests unitarios.
- **Decisión:** `ci.yml` (tests unitarios + `assembleDebug`/`assembleDebugAndroidTest` + Test Lab sobre los APK ya compilados) y `entrega.yml` (docs y release firmado). Se elimina `setup-android` (el runner ya trae el SDK).
- **Consecuencia:** el CI pasa a fallar si fallan los tests unitarios existentes; cualquier fallo previo oculto aflorará.

## DEC-15 · Caché de Gradle/NDK y release sin firmar cuando falta el keystore

- **Estado:** Aceptada
- **Área:** CI/CD
- **Contexto:** CodeQL (`assemble`) caía tras ~11 min en `:app:validateSigningRelease` y el job `build` de `ci.yml` tardaba más de 10 min compilando sin caché.
- **Decisión:** `setup-gradle` + build cache, caché del NDK 26.1.10909125, una sola invocación de Gradle y firma de `release` condicionada a la existencia del keystore.
- **Consecuencia:** `assembleRelease` sin secretos produce `app-release-unsigned.apk`; el job `release` lo detecta porque busca `app-release.apk`.

## DEC-16 · Firma condicionada a credenciales, keystore fuera de git y Test Lab opcional

- **Estado:** Aceptada
- **Área:** CI/CD
- **Contexto:** CodeQL seguía fallando en `validateSigningRelease` porque `app/release.keystore` estaba versionado (`exists()` era `true`) sin contraseña ni alias; además `file("release.keystore")` se resolvía contra `app/`, no contra la raíz donde `entrega.yml` escribe el keystore del secreto. Firebase Test Lab fallaba por permisos de GCP.
- **Decisión:** crear y asignar el `signingConfig` solo con keystore + contraseña + alias (de `local.properties` o entorno); dejar de versionar el keystore (`git rm --cached`, `.gitignore`); `test-lab` condicionado a `vars.TEST_LAB_ENABLED`; actions a versiones con runtime Node 24.
- **Riesgo abierto:** `app/release.keystore` sigue en el historial de git. Si es el de producción debe considerarse expuesto y rotarse (p. ej. restablecer la clave de subida en Play Console). Este riesgo se aborda en DEC-17.

## DEC-17 · Purga del keystore del historial y rotación de la clave de firma

- **Estado:** Propuesta
- **Área:** Seguridad
- **Contexto:** `app/release.keystore` se añadió en `22aa9a65f` (26 de mayo de 2026) y se dejó de versionar en DEC-16, pero sigue en el historial de `master`, `login`, `copilot/fix-analyze-java-kotlin`, `dependabot/gradle/org.bouncycastle-bcprov-jdk15to18-1.84` y de la rama de trabajo, y el repositorio es público. Las contraseñas no están en git. La clave solo firma compilaciones de pruebas distribuidas con Firebase App Distribution.
- **Decisión:** (1) rotar la clave: un almacén nuevo con alias distinto, sustituir los tres secretos de Actions y la contraseña en Secret Manager, y repartir una compilación nueva (los testers deben reinstalar); (2) reescribir el historial solo en los commits que descienden de `22aa9a65f`, sin tocar `main`, `gh-pages` ni `feature/*`, y subirlo con `--force-with-lease`; (3) pedir a GitHub Soporte que borre `refs/pull/*` y las vistas en caché; (4) rechazar en CI cualquier `*.keystore`, `*.jks`, `*.p12` o `*.pfx` versionado.
- **Consecuencias:** purgar no revoca nada: quien clonó el repositorio desde mayo conserva el archivo, y los commits antiguos siguen accesibles por SHA hasta que Soporte los limpie. La rotación es la mitigación real. Tras la reescritura, los PR abiertos de esas ramas y todos los clones deben rehacerse sobre el historial nuevo. El estado pasará a «Aceptada» cuando se confirme que la purga y la rotación se ejecutaron.

## DEC-18 · Dos workflows mínimos: sin Test Lab ni comprobación de enlaces

- **Estado:** Aceptada
- **Área:** CI/CD
- **Contexto:** `ci.yml` (203 líneas en `master`) y `entrega.yml` (156) acumulaban pasos que no cambiaban el resultado, y la rama había añadido además `docs-links.yml` (43 líneas, comprobación de enlaces externos) sin llegar a fusionarla: el job `test-lab` estaba desactivado por `TEST_LAB_ENABLED` y fallaba por permisos de GCP (Google retira Firebase Test Lab el 30-09-2027), el CI se autenticaba en GCP solo para leer la clave de Stripe (paso que solo avisaba), y `entrega.yml` mezclaba documentación y release con condiciones cruzadas y un parámetro `tag`. Además escribía las contraseñas de firma en `local.properties` aunque `app/build.gradle.kts` ya lee variables de entorno.
- **Decisión:** dos workflows (`ci.yml` y `entrega.yml`, 206 líneas en total). Se eliminan `test-lab`, la autenticación en GCP, la lectura de Stripe, el artefacto del APK de instrumentación y los resúmenes, y se descarta `docs-links.yml`; el CI usa el `google-services.json` versionado. `release` solo se ejecuta con etiquetas `v*` (relanzar = ejecutar el workflow sobre la etiqueta), pasa las credenciales de firma como variables de entorno y verifica la firma con `apksigner` antes de publicar.
- **Consecuencias:** los tests instrumentados se compilan en CI pero no se ejecutan en ningún dispositivo (se lanzan en local con `connectedDebugAndroidTest`). Los enlaces externos de la documentación no se comprueban automáticamente. Los secretos `GCP_SA_KEY` y `GCP_PROJECT_ID` y las variables `TEST_LAB_ENABLED` y `TEST_LAB_RESULTS_BUCKET` pueden borrarse. Sustituye a DEC-14 en lo relativo a Test Lab y a DEC-16 en lo relativo a Test Lab opcional.

## DEC-19 · Numeración de versiones: la primera release es 0.1.0

- **Estado:** Aceptada
- **Área:** Entrega
- **Contexto:** `app/build.gradle.kts` declaraba `versionName = "2.4"` y `versionCode = 6`, pero el repositorio no tenía ninguna etiqueta ni release, así que ese «2.4» no correspondía a nada publicado. La primera etiqueta iba a ser `v2.5`, con lo que la historia de versiones empezaría a mitad de camino y sin explicación. La app no muestra `versionName` en pantalla.
- **Decisión:** la numeración se reinicia en SemVer de desarrollo inicial: `versionName = "0.1.0"` y primera etiqueta `v0.1.0`. En adelante, `versionName` es la etiqueta sin la `v` (`0.1.1` correcciones, `0.2.0` funcionalidades, `1.0.0` cuando la app sea estable) y `versionCode` es un entero que sube en 1 en cada release. `versionCode` se queda en 6: Android solo admite que aumente y bajarlo no aporta nada.
- **Consecuencias:** el APK publicado se llama `amani-0.1.0.apk`. Los dispositivos con una compilación anterior firmada con la clave retirada (DEC-17) tendrán que desinstalarla igualmente. Si en el futuro hace falta ver la versión en la app, bastará con leer `BuildConfig.VERSION_NAME`.
