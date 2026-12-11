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

- `app/release.keystore` **ya no está versionado**, pero **sigue en el historial de git** (se añadió el 26 de mayo de 2026 en `22aa9a65f`) y el repositorio es público. Trátalo como expuesto hasta rotar la clave. La purga del historial y la rotación están propuestas en [DEC-17](../decisiones/dec-17.md); esta página no afirma que ya se hayan hecho.
- `app/google-services.json` **sí está versionado** y contiene la clave de API de cliente de Firebase, que es un identificador y no un secreto. Restríngela en Google Cloud Console por paquete y huella SHA-1. Los workflows lo sustituyen por el secreto `GOOGLE_SERVICES_JSON`; `ci.yml` usa el del repositorio si no hay secreto.
- No hay ningún otro fichero con aspecto de credencial versionado (`.env`, `.pem`, `local.properties`, `keystore.properties`). El job `build` de `ci.yml` falla si se versiona un `*.keystore`, `*.jks`, `*.p12` o `*.pfx`.

## Rotar el keystore de release

La clave solo firma compilaciones de pruebas (Firebase App Distribution); este repositorio no tiene integración con Play Console. Crea el almacén nuevo en tu equipo, nunca en el repositorio ni en un contenedor efímero:

```bash
keytool -genkeypair -v -storetype PKCS12 -keystore release.keystore \
  -alias NUEVO_ALIAS -keyalg RSA -keysize 4096 -validity 10000
base64 -w0 release.keystore > release.keystore.b64   # en macOS: base64 -i release.keystore
```

1. Usa un **alias distinto del anterior** y guarda el almacén y la contraseña en un gestor de contraseñas.
2. Actualiza **juntos** los secretos de Actions `ANDROID_KEYSTORE_BASE64` (contenido del `.b64`), `RELEASE_KEYSTORE_PASSWORD` y `RELEASE_KEYSTORE_ALIAS`. La contraseña de la clave es la misma que la del almacén. Actualiza también `RELEASE_KEYSTORE_PASSWORD` en Secret Manager y tu `local.properties`.
3. Obtén las huellas con `keytool -list -v -keystore release.keystore`. Regístralas en la consola de Firebase si usas servicios que las exigen (Google Sign-In, autenticación por teléfono o App Check). El `google-services.json` versionado no tiene entradas `oauth_client`, así que no hay Google Sign-In configurado.
4. Publica una etiqueta de prueba ([Publicar una release](publicar-release.md)) y comprueba la firma del APK: `apksigner verify --print-certs amani-<versión>.apk` debe mostrar la huella SHA-256 del almacén nuevo.
5. Reparte la compilación nueva por App Distribution. Android no actualiza una app firmada con otra clave: los testers deben **desinstalar e instalar** de nuevo.
6. Da la clave antigua por quemada: no firmes nada más con ella y anota la rotación en el [registro de cambios](../changelog.md).

## Purgar el keystore del historial

La purga reduce la superficie, pero **no revoca nada**: quien clonó el repositorio desde mayo conserva el archivo y GitHub mantiene los commits antiguos accesibles por SHA y por `refs/pull/*` hasta que Soporte los limpie. Por eso se hace **después** de rotar la clave, o a la vez.

El procedimiento previsto en [DEC-17](../decisiones/dec-17.md) reescribe solo los commits que descienden de `22aa9a65f`: afecta a `master`, `login`, `copilot/fix-analyze-java-kotlin`, `dependabot/gradle/org.bouncycastle-bcprov-jdk15to18-1.84` y a la rama de trabajo, y deja intactas `main`, `gh-pages` y `feature/*`. `git filter-repo` no sirve tal cual para este repositorio, porque descarta las firmas GPG de los commits creados desde la web de GitHub y eso cambia el SHA de ramas que nunca tuvieron el archivo.

1. Avisa al equipo y, si `master` tiene protección de rama, permite el *force push* solo durante la operación.
2. Parte de un clon espejo completo (`git clone --mirror`), no de un clon superficial.
3. Reescribe conservando autor, fechas y mensaje de cada commit, y comprueba que los árboles son idénticos salvo el keystore y que el recuento de commits por rama no cambia.
4. Sube cada rama con `git push --force-with-lease=<rama>:<sha-antiguo> origin <sha-nuevo>:refs/heads/<rama>`. Nunca se suben `refs/pull/*`.
5. Pide a GitHub Soporte (formulario de eliminación de datos sensibles) que ejecute la recolección de basura y borre `refs/pull/*` y las vistas en caché, indicando `22aa9a65f` y sus descendientes.
6. Cada colaborador debe volver a clonar, o ejecutar `git fetch origin && git reset --hard origin/<rama>`. No fusiones historial antiguo: el archivo reaparecería. Los PR abiertos siguen a sus ramas; para el de Dependabot usa `@dependabot recreate`.

Comprueba el resultado con un clon espejo nuevo, sobre ramas y etiquetas (no sobre `--all`, que incluye `refs/pull/*`):

```bash
git clone --mirror https://github.com/AmaniGrupo1/AmaniAndroid.git verif.git && cd verif.git
git rev-list --branches --tags --objects | grep -E 'release\.keystore|81efa392c'   # debe salir vacío
```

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
