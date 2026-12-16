# Roadmap y plan de mejora

Backlog vivo del proyecto. Se divide en las prioridades inmediatas y un plan general por fases. Las decisiones que condicionan el plan están en [DECISIONES.md](DECISIONES.md) y las limitaciones actuales en [docs/proyecto/limitaciones.md](docs/proyecto/limitaciones.md).

## Prioridades inmediatas

### Seguridad (P0)

1. **Rotar el keystore de release y purgarlo del historial** ([DEC-17](DECISIONES.md)). `app/release.keystore` sigue en el historial de git de un repositorio público: considéralo expuesto. Pasos: clave nueva con alias distinto, secretos de Actions y Secret Manager, nueva compilación en App Distribution (los testers reinstalan), reescritura de las 5 ramas afectadas con `--force-with-lease` y petición a GitHub Soporte para limpiar `refs/pull/*`.
2. Confirmar con el backend el formato de `auth.uid` y desplegar las reglas de Firebase endurecidas tras probarlas con el emulador ([DEC-13](DECISIONES.md)).

### Sesión, pagos y datos (P1)

3. **El APK de release no recibe `STRIPE_PUBLISHABLE_KEY`:** el job `release` reescribe `local.properties` sin ella y los pagos quedan sin inicializar. Obtener la clave desde Secret Manager (o un secreto) antes de `assembleRelease`.
4. **Sesión y token:** llamar a `AuthRepository.logout()` desde «cerrar sesión», recoger `AuthEvent.Unauthorized` para cerrar sesión ante un 401, cifrar el JWT y quitar los registros del JWT y del token FCM.
5. **Diario emocional entre usuarios:** vaciar la tabla al cerrar sesión o añadir una columna de usuario, y excluir `amani_local.db` de las copias de seguridad.
6. Migrar `enviadoEn` legacy (texto o fecha ISO) a número, con copia previa y plan de reversión.

### Chat (P2–P3)

7. Registrar el token FCM en el backend, pedir `POST_NOTIFICATIONS` y enlazar la notificación con la sala (P2).
8. Lista de conversaciones: último mensaje, hora, no leídos y búsqueda; requiere un nodo de resumen (P2).
9. Subida de adjuntos: compresión, progreso real, `contentType` explícito, mensaje optimista y estado `FAILED` (P2).
10. Conservar el pie de foto de las imágenes tras el eco del servidor (P2).
11. Retirar el stack V1 del chat y sus tests ([DEC-12](DECISIONES.md)) (P3).
12. Tests de interfaz del chat V2 y tests de reglas con el emulador de Firebase.

### Navegación y funcionalidad (P2–P3)

13. Unificar la normalización de roles (incluida «psicóloga») y añadir comprobaciones de acceso por rol en el grafo.
14. Corregir la navegación a `editarPaciente`, conectar o retirar las rutas sin navegación de entrada y completar el cuestionario del paciente.
15. Programar `enqueuePeriodicSync()` o sincronizar al abrir el diario.

### CI y entrega

16. Inyectar `STRIPE_PUBLISHABLE_KEY` en el job `release` (por ejemplo, desde un secreto del repositorio): hoy el APK publicado sale sin ella.
17. Opcional: ejecutar los tests instrumentados en CI con Gradle Managed Devices; Firebase Test Lab se retiró del repositorio ([DEC-18](DECISIONES.md)) y Google lo retira el 30-09-2027.

## Plan general por fases

- **Fase 1 — Seguridad y configuración:** unificar `BASE_URL` en `BuildConfig` (hoy hay cuatro copias en pantallas), restringir `usesCleartextTraffic` con `network_security_config`, excluir DataStore y Room de las copias de seguridad, activar R8 en `release` y limpiar `app/google-services.json` del historial de git (el keystore se trata en la prioridad P0 y en DEC-17).
- **Fase 2 — Calidad y deuda técnica:** unificar `data/repositorio` y `data/repository` retirando el chat V1, dividir pantallas de más de 20 KB en composables modulares y pasar `ignoreFailures` a `false` en Detekt y ktlint.
- **Fase 3 — Testing:** elevar el umbral de Kover del 7 % al 30 % y después al 50 %, con tests de `MockWebServer` para interceptores y tests de `SyncDiarioWorker`.
- **Fase 4 — Arquitectura y rendimiento:** dividir `AppModule.kt` por funcionalidad, migrar a rutas tipadas con `@Serializable` en Navigation Compose y añadir una prueba de verificación del grafo de Koin.
- **Fases 5 y 6 — Accesibilidad, i18n y DevOps:** completar la revisión con TalkBack, la internacionalización completa y la ejecución de `qualityCheck` en cada pull request.

## Estado y pendientes de confirmar

El historial de commits y las incidencias son la referencia para saber si una fase está cerrada; este documento no registra fechas ni responsables.

Datos que debe confirmar el equipo:

- Qué puntos del plan se asignan a la siguiente iteración.
- La licencia aplicable antes de distribuir el proyecto públicamente.
