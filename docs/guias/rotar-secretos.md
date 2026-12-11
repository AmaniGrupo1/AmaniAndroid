# Rotar secretos

Qué credenciales usa el proyecto, dónde se leen y cómo sustituirlas. No se muestran valores: solo nombres y ubicaciones.

## Inventario

| Credencial | Dónde vive | Dónde se lee |
|---|---|---|
| `STRIPE_PUBLISHABLE_KEY` | `local.properties` (ignorado por git); en CI de depuración, Secret Manager de Google Cloud | `app/build.gradle.kts` (`BuildConfig`) y `AmaniApplication.kt` |
| `RELEASE_KEYSTORE_FILE`, `RELEASE_KEYSTORE_PASSWORD`, `RELEASE_KEYSTORE_ALIAS` | `local.properties` o variables de entorno | `app/build.gradle.kts` (firma de release) |
| `ANDROID_KEYSTORE_BASE64`, `RELEASE_KEYSTORE_PASSWORD`, `RELEASE_KEYSTORE_ALIAS` | Secretos de GitHub Actions | Job `release` de `entrega.yml` |
| `GOOGLE_SERVICES_JSON` | Secreto de GitHub Actions | `entrega.yml` (obligatorio) y `ci.yml` (opcional) |
| `GCP_SA_KEY`, `GCP_PROJECT_ID` | Secretos de GitHub Actions | `ci.yml` (Secret Manager y Test Lab) |
| `GITHUB_TOKEN` | Automático | Publicación del *release* |
| `SONAR_HOST_URL`, `SONAR_TOKEN` | Variables de entorno | `build.gradle.kts` raíz |
| JWT del backend y token personalizado de Firebase | DataStore del dispositivo (`jwt_token`, en texto plano) | `AuthInterceptor` y `AuthRepository` |

Los secretos del propio backend (clave de firma del JWT, clave secreta de Stripe, credenciales de Firebase Admin) **no están en este repositorio**.

## Estado del repositorio

- `app/release.keystore` **ya no está versionado**, pero **sigue en el historial de git** (se añadió el 26 de mayo de 2026 en `22aa9a65f`). No se reescribió el historial: trátalo como expuesto.
- `app/google-services.json` **sí está versionado** y contiene la clave de API de cliente de Firebase, que es un identificador y no un secreto. Restríngela en Google Cloud Console por paquete y huella SHA-1. Los workflows lo sustituyen por el secreto `GOOGLE_SERVICES_JSON`; `ci.yml` usa el del repositorio si no hay secreto.
- No hay ningún otro fichero con aspecto de credencial versionado (`.env`, `.pem`, `local.properties`, `keystore.properties`).

## Rotar el keystore de release

1. Genera un keystore nuevo (o restablece la clave de subida en Play Console si la app se publica allí; este repositorio no tiene integración con Play).
2. Codifícalo en Base64 y actualiza **juntos** los tres secretos `ANDROID_KEYSTORE_BASE64`, `RELEASE_KEYSTORE_PASSWORD` y `RELEASE_KEYSTORE_ALIAS`. La contraseña de la clave es la misma que la del almacén.
3. Publica una etiqueta de prueba y comprueba que el APK sale firmado ([Publicar una release](publicar-release.md)).
4. Retira el keystore antiguo de cualquier lugar donde se guardara y anota la rotación en el [registro de cambios](../changelog.md).

## Rotar la cuenta de servicio de Google Cloud

1. Crea una clave nueva para la cuenta de servicio y sustituye `GCP_SA_KEY`; después elimina la antigua.
2. Para leer la clave de Stripe, la cuenta necesita el rol *Secret Manager Secret Accessor*; para Test Lab, los permisos descritos en [CI/CD y publicación](../calidad/ci-cd.md). Sin ellos, el paso de Stripe solo avisa y la compilación continúa con la clave vacía.

## Otras credenciales

- **Clave publicable de Stripe:** cámbiala en Secret Manager y en `local.properties`. Aparece impresa en `println` al arrancar la app (`AmaniApplication.kt`), por lo que llega al registro del dispositivo.
- **`GOOGLE_SERVICES_JSON`:** descarga un archivo nuevo desde la consola de Firebase, actualiza el secreto y **también** el archivo versionado, que es el alternativo del CI.

## Fugas en el código que conviene corregir

- `AuthRepository` registra el JWT completo en depuración y `AuthInterceptor` registra sus 20 primeros caracteres con `Log.d` en todas las compilaciones.
- El token de FCM se escribe completo en el registro.
- El JWT se guarda en DataStore sin cifrar y el cierre de sesión de la interfaz no lo borra.

## Siguientes pasos

- Consulta la postura general en [Seguridad y privacidad](../calidad/seguridad-y-privacidad.md).
- Planifica las correcciones en el [roadmap](../roadmap.md).
