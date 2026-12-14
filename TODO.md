# TODO — Amani Android

Pendientes detectados en la revisión del 14-12-2026. Estado de partida: compila y pasan los 415 tests unitarios (`testDebugUnitTest`).

El backlog del chat sigue en `PLAN-MEJORA.md` y las decisiones abiertas en `DECISIONES.md`; aquí solo se enlazan.

## P0 · Sesión y seguridad

- [ ] **Cerrar sesión de verdad.** `AuthRepository.logout()` (`data/repositorio/AuthRepository.kt:513`) no se llama desde ningún sitio; los botones solo navegan al login y dejan token, sesión de DataStore, Firebase Auth y usuario de Crashlytics. Llamarlo desde:
  - `presentation/ui/screen/pacienteView/SettingsOptionPaciente.kt:592` (`"cerrar_sesion"`)
  - `presentation/ui/screen/pacienteView/ViewPacientePrincipalScreen.kt:190` (diálogo de logout)
  - `presentation/ui/componente/admin/MenuAdministrador.kt:174` y `:469`
  - `presentation/ui/componente/MenuPrincipal.kt:98` y `presentation/ui/componente/psicologo/MenuSetting.kt:111` (si siguen en uso)
  - `presentation/ui/screen/pacienteView/PacienteProfileScreen.kt:219` (tras cambiar el email solo limpia la sesión, no el token)
- [ ] **Volver al login tras un 401.** `TokenRefreshInterceptor` emite `AuthEvent.Unauthorized` en `AuthEventChannel`, pero nadie lo recoge. Recolectarlo en `NavGraph` (o en un ViewModel raíz), llamar a `logout()` y navegar a `Screens.login` con `popUpTo(0)`.
- [ ] **Rotar el keystore de release** que estuvo versionado en `app/release.keystore` (DEC-16, `PLAN-MEJORA.md` #8).
- [ ] **Desplegar las reglas endurecidas** de RTDB y Storage tras probarlas en el emulador (DEC-13, `PLAN-MEJORA.md` #1).

## P1 · Errores menores

- [ ] Quitar los `\$` mal escapados, que escriben el nombre de la variable en lugar del valor:
  - `presentation/navigation/navGraph/NavGraph.kt:136` (breadcrumb de Crashlytics)
  - `di/RetrofitModule.kt:135` y `:143`
  - `data/remoto/ChatFirebaseService.kt:239`
- [ ] No registrar el token: `data/remoto/AuthInterceptor.kt` hace `Log.d` con sus 20 primeros caracteres también en release. Pasarlo a Timber sin el token.
- [ ] Eliminar el `println` de la clave de Stripe en `AmaniApplication.onCreate`.
- [ ] Dejar una sola versión de Jitsi en `app/build.gradle.kts` (hoy están 8.2.2 y 8.6.0).
- [ ] Sustituir `Bundle.get(String)` obsoleto en `NavGraph.kt:133`.

## P2 · Funcionalidad pendiente

- [ ] Enviar el token de FCM al backend en `AmaniFirebaseMessagingService.onNewToken` y pedir `POST_NOTIFICATIONS` (`PLAN-MEJORA.md` #3).
- [ ] Migrar `enviadoEn` legacy a número (`PLAN-MEJORA.md` #2).
- [ ] Lista de conversaciones con último mensaje y no leídos (`PLAN-MEJORA.md` #4).
- [ ] Subida de imágenes con compresión y progreso (`PLAN-MEJORA.md` #5).

## P3 · Calidad y build

- [ ] Activar `isMinifyEnabled = true` en release y completar `proguard-rules.pro` (Retrofit/Gson, Room, Stripe, Jitsi).
- [ ] Hacer que Detekt y ktlint fallen el build (`ignoreFailures = false`) una vez limpiados los avisos actuales.
- [ ] Subir el umbral de Kover (hoy `minBound(7)`).
- [ ] Tests de UI (`androidTest`) y de reglas con el emulador de Firebase (`PLAN-MEJORA.md` #7).
- [ ] Migrar Firebase Test Lab a Gradle Managed Devices antes del 30-09-2027 (`PLAN-MEJORA.md` #9).
- [ ] Dar permisos de Test Lab y Secret Manager a la cuenta de servicio del CI y activar `TEST_LAB_ENABLED` (`PLAN-MEJORA.md` #10).

## P3 · Limpieza

- [ ] Retirar el stack V1 del chat y sus tests (DEC-12, `PLAN-MEJORA.md` #6).
- [ ] Borrar las pantallas y componentes huérfanos listados en DEC-07.
- [x] Sacar `site/` (salida generada de MkDocs) de git y añadirlo a `.gitignore`; el CI ya publica con `mkdocs gh-deploy`.
- [ ] Decidir si se commitea `org.gradle.tooling.parallel=true` en `gradle.properties`.
