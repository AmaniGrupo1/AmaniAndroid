# Publicar una release

Cómo firmar y publicar el APK. El flujo lo ejecuta el job `release` de [`entrega.yml`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/.github/workflows/entrega.yml) al empujar una etiqueta `v*`. La distribución es solo por APK en GitHub Releases: no hay `.aab`, ni Play Console, ni Fastlane.

## Antes de etiquetar

1. **Fija la versión** a mano en `app/build.gradle.kts` (`defaultConfig`). Hoy es `versionName = "0.1.0"` y `versionCode = 6`: la primera release (`v0.1.0`) no necesita cambiarlos. En las siguientes, sube `versionCode` en 1 y pon en `versionName` la etiqueta sin la `v` (`0.1.1` para correcciones, `0.2.0` para funcionalidades, `1.0.0` cuando la app sea estable, según [SemVer](https://semver.org/lang/es/)). Nada vincula la etiqueta de git con estos valores, así que mantenlos coherentes con ella ([DEC-19](../decisiones/dec-19.md)).
2. **Actualiza el [registro de cambios](../changelog.md):** mueve «Sin publicar» a una sección con la versión y la fecha.
3. **Comprueba el CI** de `master`: tests unitarios, `assembleDebug` y documentación en verde.
4. **Confirma los secretos del repositorio** (solo nombres): `GOOGLE_SERVICES_JSON`, `ANDROID_KEYSTORE_BASE64`, `RELEASE_KEYSTORE_PASSWORD` y `RELEASE_KEYSTORE_ALIAS`. Si falta alguno, el job falla con un mensaje explícito.

## Publicar

```bash
git tag v0.1.0
git push origin v0.1.0
```

Para relanzar una release que ya existe, abre *Actions → Entrega → Run workflow* y elige la **etiqueta** en «Use workflow from»: el APK se sustituye en el release.

El job:

1. Hace *checkout* de la etiqueta y prepara JDK 17 y la caché de Gradle.
2. Escribe `app/google-services.json` desde el secreto, sustituyendo el del repositorio.
3. Decodifica `ANDROID_KEYSTORE_BASE64` en `release.keystore` (en la raíz) y ejecuta `./gradlew assembleRelease` con `RELEASE_KEYSTORE_FILE`, `RELEASE_KEYSTORE_PASSWORD` y `RELEASE_KEYSTORE_ALIAS` como variables de entorno.
4. Verifica la firma con `apksigner verify --print-certs` y deja la huella SHA-256 en el resumen del job.
5. Renombra el APK a `amani-<versión>.apk` (la etiqueta `v0.1.0` produce `amani-0.1.0.apk`) y lo sube al *release*, creándolo con notas automáticas o reemplazando el archivo si ya existía.

## Cómo firmar el APK

`app/build.gradle.kts` crea el `signingConfig` de release **solo** si encuentra el keystore **y** la contraseña **y** el alias, en `local.properties` o en variables de entorno del mismo nombre. La contraseña de la clave es la misma que la del almacén (con PKCS12 no pueden diferir). Sin credenciales, `assembleRelease` produce `app-release-unsigned.apk`, y el flujo no lo publica ([DEC-16](../decisiones/dec-16.md)).

**1. Crea un keystore nuevo** en tu equipo, nunca en el repositorio, y guárdalo con su contraseña en un gestor de contraseñas. No reutilices el que estuvo versionado: ver [Rotar secretos](rotar-secretos.md).

```bash
keytool -genkeypair -v -storetype PKCS12 -keystore release.keystore \
  -alias NUEVO_ALIAS -keyalg RSA -keysize 4096 -validity 10000
```

**2. Firma en local.** Deja `release.keystore` en la raíz del proyecto, añade a `local.properties` (ignorado por git) las tres líneas siguientes o expórtalas como variables de entorno, y compila:

```properties
RELEASE_KEYSTORE_FILE=release.keystore
RELEASE_KEYSTORE_PASSWORD=la-contraseña
RELEASE_KEYSTORE_ALIAS=NUEVO_ALIAS
```

```bash
./gradlew assembleRelease
apksigner verify --print-certs app/build/outputs/apk/release/app-release.apk
```

`apksigner` está en `build-tools/<versión>/` del Android SDK. La huella SHA-256 que muestra debe coincidir con la de `keytool -list -v -keystore release.keystore`.

**3. Firma en GitHub.** Crea los secretos del repositorio (Ajustes → Secrets and variables → Actions):

| Secreto | Contenido |
|---|---|
| `ANDROID_KEYSTORE_BASE64` | `base64 -w0 release.keystore` (en macOS: `base64 -i release.keystore`) |
| `RELEASE_KEYSTORE_PASSWORD` | Contraseña del almacén |
| `RELEASE_KEYSTORE_ALIAS` | `NUEVO_ALIAS` |
| `GOOGLE_SERVICES_JSON` | Contenido de `google-services.json` |

Después empuja la etiqueta como se describe en [Publicar](#publicar).

Android no actualiza una app instalada con otra clave de firma: quien tenga una versión firmada con el keystore anterior debe desinstalarla antes de instalar la nueva.

## Problemas conocidos

- **Los pagos no se inicializan en el APK publicado.** Ningún paso del job `release` define `STRIPE_PUBLISHABLE_KEY`, de modo que `BuildConfig.STRIPE_PUBLISHABLE_KEY` queda vacío y la aplicación omite `PaymentConfiguration.init`. Antes de una release con pagos, verifica este punto; está recogido en el [roadmap](../roadmap.md).
- **Sin ofuscación:** `isMinifyEnabled = false` en release.
- **Keystore histórico expuesto:** si firmas con la clave que estuvo versionada, rótala antes de publicar. Ver [Rotar secretos](rotar-secretos.md).

!!! tip "Distribución interna"
    El `justfile` incluye `just distribute-release`, que compila `assembleRelease` y sube el APK a Firebase App Distribution. Necesita `firebase login` en tu máquina y las credenciales de firma.

## Siguientes pasos

- Revisa el [CI/CD y publicación](../calidad/ci-cd.md) para el resto de workflows.
- Si cambias claves, sigue [Rotar secretos](rotar-secretos.md).
