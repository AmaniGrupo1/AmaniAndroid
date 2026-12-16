# Registro de cambios

Todos los cambios relevantes del cliente Android de Amani. El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/).

> **Alcance de este registro.** La versión de la app en `app/build.gradle.kts` es **0.1.0** (`versionCode = 6`) y el repositorio **no tiene etiquetas git de versión** todavía (la primera será `v0.1.0`), así que las entradas se agrupan por mes. Se han reconstruido a partir del historial de git disponible, que empieza el 8 de mayo de 2026. Al publicar una release con una etiqueta `v*` (ver [Publicar una release](docs/guias/publicar-release.md)), mueve la sección «Sin publicar» a una versión con su fecha.

## [Sin publicar]

### Añadido

- Documentación reestructurada como sitio de proyecto: portada por audiencias, guías prácticas, sección propia del chat y del diario emocional, sistema de diseño publicado, FAQ y glosario.
- Registro de decisiones (ADR) y este registro de cambios generados desde `DECISIONES.md` y `CHANGELOG.md`.
- `CONTRIBUTING.md` con la guía de contribución.
- El CI rechaza almacenes de claves versionados (`*.keystore`, `*.jks`, `*.p12`, `*.pfx`) y `.gitignore` cubre también `*.p12`, `*.pfx`, `*.pem` y `*.keystore.b64`.
- DEC-17 (propuesta): rotación de la clave de firma y purga de `app/release.keystore` del historial.

### Cambiado

- La numeración de versiones se reinicia en `0.1.0` (`versionName`; antes `2.4`, que nunca se publicó con etiqueta). `versionCode` se queda en 6 porque Android solo admite que suba (DEC-19).
- Workflows simplificados (DEC-18): `ci.yml` pasa de 210 a 85 líneas y `entrega.yml` de 156 a 121. El release se lanza solo con etiquetas `v*` (para relanzarlo se ejecuta el workflow sobre la etiqueta), pasa las credenciales de firma por variables de entorno y verifica la firma con `apksigner`.
- El CI usa siempre el `google-services.json` versionado y ya no lee la clave de Stripe de Secret Manager.
- El sitio de documentación redirige las URLs antiguas a su nueva ubicación y falla la compilación ante enlaces rotos (`mkdocs build --strict`).

### Eliminado

- El job de Firebase Test Lab, la autenticación en Google Cloud del CI y el workflow `docs-links.yml` (DEC-18). Los secretos `GCP_SA_KEY` y `GCP_PROJECT_ID` y las variables `TEST_LAB_*` dejan de usarse.
- La carpeta `site/` (salida de MkDocs) deja de estar versionada.

## 2026-11

### Añadido

- Chat V2: reintento idempotente de mensajes fallidos, marcado de lectura con la pantalla visible, aviso de «Mensajes nuevos» y control de longitud máxima (2000 caracteres).
- Reglas de Firebase **propuestas**, no desplegadas: `firebase-database-rules.proposed.json` y `storage.rules.proposed` (DEC-13).
- Workflows `ci.yml` (tests unitarios, APK de debug y de instrumentación, Firebase Test Lab opcional) y `entrega.yml` (documentación y release firmado) (DEC-14).
- Caché de Gradle y del NDK en CI (DEC-15).

### Cambiado

- `enviadoEn` se escribe como número y se lee de forma tolerante (número, texto o fecha ISO) para que `limitToLast` y la paginación funcionen (DEC-11).
- La paginación del chat conserva las páginas antiguas al llegar mensajes nuevos y se dispara al acercarse a los mensajes más antiguos.
- La navegación al chat exige que el usuario de la ruta coincida con el de la sesión.
- La firma de `release` solo se configura con keystore, contraseña y alias (DEC-16); las actions pasan a versiones con runtime Node 24.
- Unificación de las pantallas activas con Material 3 y alineación del sitio MkDocs con la identidad de Amani (17 nov).

### Corregido

- CodeQL (`java-kotlin`) y el workflow de instrumentación fallaban en `master`: firma de release sin credenciales y `ChatScreenTest` desactualizado.
- El tick de «entregado» ya no se muestra sin evidencia: solo existen los estados enviado y leído.
- `AudioHandler` se libera al salir de la pantalla del chat.

### Seguridad

- `app/release.keystore` deja de versionarse (sigue en el historial de git: considera rotar la clave).

### Documentación

- Publicado el sitio MkDocs Material en GitHub Pages (11 nov).

## 2026-10

### Cambiado

- Refactorización de la interfaz a Material Design 3: tokens de tema, tipografía, formas, componentes base, barras de navegación y todas las pantallas por rol, chat y soporte (24–25 oct; DEC-01 a DEC-09).
- Actualización de Gradle, AGP, Kotlin y KSP (26 oct).

### Añadido

- Workflow para generar el APK de release firmado (29 oct).
- Auditoría de paleta y registro de decisiones de interfaz (24 oct).

## 2026-06

### Añadido

- Reproducción de audio, pies de foto en imágenes y videollamadas Jitsi con autenticación por token (4 jun).
- `AmaniFirebaseMessagingService` para notificaciones de chat y observación de mensajes con `SharedFlow` y caché en el repositorio (4 jun).
- Grabación de audio y hora de los mensajes en el chat (3 jun); idioma catalán y mejor sincronización del diario (1 jun).
- Firebase Crashlytics inyectado en los ViewModels (1 jun).

### Cambiado

- Refactor del módulo de chat (Chat V2) y cambio de idioma global con `AppCompatDelegate` (1–3 jun).
- Zona de juego, validaciones de citas y flujo de login actualizados (8–10 jun).

### Corregido

- Errores críticos del chat con Firebase y Koin, y reglas de Storage para los adjuntos de Chat V2 (4 jun).

## 2026-05

### Añadido

- Gestión de documentos legales y términos y condiciones para paciente y psicólogo (8–13 may).
- Alta y baja de psicólogos, listado de psicólogos y confirmación al cambiar roles (9–18 may).
- Pagos con Stripe y recursos de localización (28 may).
- Adjuntos del chat estilo mensajería (vista previa, pies de foto, abrir archivos) y agrupación de mensajes por fecha (25–26 may).
- Configuración de firma de producción y URL base de Retrofit apuntando a producción (26 may).

### Corregido

- Navegación ante errores 403 y 500 silenciosos en `AgendaViewModel`, y validaciones de correo y contraseña (14 may).

## Siguientes pasos

- Consulta el [roadmap](PLAN-MEJORA.md) para ver lo que viene.
- Las decisiones detrás de cada cambio están en el [registro de decisiones](DECISIONES.md).
