# Publicar una release

Cómo generar y publicar el APK firmado. El flujo lo ejecuta el job `release` de [`entrega.yml`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/.github/workflows/entrega.yml) al empujar una etiqueta `v*`. La distribución es solo por APK en GitHub Releases: no hay `.aab`, ni Play Console, ni Fastlane.

## Antes de etiquetar

1. **Sube la versión** a mano en `app/build.gradle.kts` (`defaultConfig`): `versionCode` (hoy `6`) y `versionName` (hoy `"2.4"`). Nada vincula la etiqueta de git con estos valores, así que mantenlos coherentes con ella.
2. **Actualiza el [registro de cambios](../changelog.md):** mueve «Sin publicar» a una sección con la versión y la fecha.
3. **Comprueba el CI** de `master`: tests unitarios, `assembleDebug` y documentación en verde.
4. **Confirma los secretos del repositorio** (solo nombres): `GOOGLE_SERVICES_JSON`, `ANDROID_KEYSTORE_BASE64`, `RELEASE_KEYSTORE_PASSWORD` y `RELEASE_KEYSTORE_ALIAS`. Si falta alguno, el job falla con un mensaje explícito.

## Publicar

```bash
git tag v2.5
git push origin v2.5
```

También se puede lanzar el flujo manualmente desde la pestaña *Actions* con el parámetro `tag`, que debe ser una etiqueta ya existente.

El job:

1. Hace *checkout* de la etiqueta y prepara JDK 17 y la caché de Gradle.
2. Escribe `app/google-services.json` desde el secreto, sustituyendo el del repositorio.
3. Decodifica `ANDROID_KEYSTORE_BASE64` en `release.keystore` (en la raíz) y crea `local.properties` con `RELEASE_KEYSTORE_FILE`, `RELEASE_KEYSTORE_PASSWORD` y `RELEASE_KEYSTORE_ALIAS`.
4. Ejecuta `./gradlew assembleRelease`.
5. Renombra el APK a `amani-<versión>.apk` (la etiqueta `v2.5` produce `amani-2.5.apk`) y lo sube al *release*, creándolo con notas automáticas o reemplazando el archivo si ya existía.

## Cómo se firma

`app/build.gradle.kts` solo crea el `signingConfig` de release si encuentra el keystore **y** la contraseña **y** el alias (en `local.properties` o en variables de entorno del mismo nombre). La contraseña de la clave es la misma que la del almacén. Sin credenciales, `assembleRelease` produce `app-release-unsigned.apk`; en el flujo, el paso de copiado falla, de modo que **nunca se publica un APK sin firmar** ([DEC-16](../decisiones/dec-16.md)).

Para firmar en local, exporta las tres variables `RELEASE_KEYSTORE_*` o escríbelas en `local.properties`, deja el keystore en la raíz del proyecto y ejecuta `./gradlew assembleRelease`. Nunca subas el keystore: `*.keystore` y `*.jks` están en `.gitignore`.

## Problemas conocidos

- **Los pagos no se inicializan en el APK publicado.** El job reescribe `local.properties` solo con las credenciales de firma y no lee `STRIPE_PUBLISHABLE_KEY` (el flujo de CI de depuración sí la obtiene de Secret Manager), de modo que `BuildConfig.STRIPE_PUBLISHABLE_KEY` queda vacío y la aplicación omite `PaymentConfiguration.init`. Antes de una release con pagos, verifica este punto; está recogido en el [roadmap](../roadmap.md).
- **Sin ofuscación:** `isMinifyEnabled = false` en release.
- **Keystore histórico expuesto:** si firmas con la clave que estuvo versionada, rótala antes de publicar. Ver [Rotar secretos](rotar-secretos.md).

!!! tip "Distribución interna"
    El `justfile` incluye `just distribute-release`, que compila `assembleRelease` y sube el APK a Firebase App Distribution. Necesita `firebase login` en tu máquina y las credenciales de firma.

## Siguientes pasos

- Revisa el [CI/CD y publicación](../calidad/ci-cd.md) para el resto de workflows.
- Si cambias claves, sigue [Rotar secretos](rotar-secretos.md).
