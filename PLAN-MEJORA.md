# Roadmap y plan de mejora

Backlog vivo del proyecto. Se divide en las prioridades inmediatas, que tienen dueño y criterio de aceptación claros, y un plan general por fases. Las decisiones que condicionan el plan están en [DECISIONES.md](DECISIONES.md) y las limitaciones actuales en [docs/proyecto/limitaciones.md](docs/proyecto/limitaciones.md).

## Prioridades inmediatas

### Seguridad (P0)

1. **Rotar el keystore de release** que estuvo versionado en `app/release.keystore`. Sigue en el historial de git: si es el de producción, considéralo expuesto (por ejemplo, restablece la clave de subida en Play Console).
2. Confirmar con el backend el formato de `auth.uid` y desplegar las reglas de Firebase endurecidas tras probarlas con el emulador ([DEC-13](DECISIONES.md)).

### Chat (P1–P3)

3. Migrar `enviadoEn` legacy (texto o fecha ISO) a número, con copia previa y plan de reversión (P1).
4. Registrar el token FCM en el backend, pedir `POST_NOTIFICATIONS` y enlazar la notificación con la sala (P2).
5. Lista de conversaciones: último mensaje, hora, no leídos y búsqueda; requiere un nodo de resumen (P2).
6. Subida de imágenes: compresión, progreso real y `contentType` explícito (P2).
7. Retirar el stack V1 del chat y sus tests ([DEC-12](DECISIONES.md)) (P3).
8. Tests de interfaz del chat V2 y tests de reglas con el emulador de Firebase.

### CI y entrega

9. Conceder en Google Cloud los permisos de Test Lab y de Secret Manager a la cuenta de servicio del CI y activar `TEST_LAB_ENABLED` ([DEC-16](DECISIONES.md)).
10. Migrar de Firebase Test Lab (se retira el 30-09-2027) a Gradle Managed Devices o a la Developer Device Platform.

## Plan general por fases

1. **Fase 1 — Seguridad y configuración:** unificar `BASE_URL` en `BuildConfig` (hoy hay cuatro copias en pantallas), restringir `usesCleartextTraffic` con `network_security_config`, excluir DataStore y Room de las copias de seguridad, activar R8 en `release` y limpiar `app/google-services.json` y `app/release.keystore` del historial de git.
2. **Fase 2 — Calidad y deuda técnica:** unificar `data/repositorio` y `data/repository` retirando el chat V1, dividir pantallas de más de 20 KB en composables modulares y pasar `ignoreFailures` a `false` en Detekt y ktlint.
3. **Fase 3 — Testing:** elevar el umbral de Kover del 7 % al 30 % y después al 50 %, con tests de `MockWebServer` para interceptores y tests de `SyncDiarioWorker`.
4. **Fase 4 — Arquitectura y rendimiento:** dividir `AppModule.kt` por funcionalidad, migrar a rutas tipadas con `@Serializable` en Navigation Compose y añadir una prueba de verificación del grafo de Koin.
5. **Fases 5 y 6 — Accesibilidad, i18n y DevOps:** completar la revisión con TalkBack, la internacionalización completa y la ejecución de `qualityCheck` en cada pull request.

## Estado y pendientes de confirmar

El historial de commits y las incidencias son la referencia para saber si una fase está cerrada; este documento no registra fechas ni responsables.

Datos que debe confirmar el equipo:

- Qué puntos del plan se asignan a la siguiente iteración.
- La licencia aplicable antes de distribuir el proyecto públicamente.
