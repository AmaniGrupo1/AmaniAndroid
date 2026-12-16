# CI/CD y publicación

Esta página documenta los flujos de trabajo de **GitHub Actions** definidos en [`.github/workflows/`](https://github.com/AmaniGrupo1/AmaniAndroid/tree/master/.github/workflows): uno de verificación (tests y compilación) y otro de entrega (documentación y APK firmado).

## Resumen de pipelines

| Workflow | Archivo | Disparadores | Jobs y resultado |
|---|---|---|---|
| **CI** | [`ci.yml`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/.github/workflows/ci.yml) | `push` y `pull_request` a `master`, `main`, `develop`; `workflow_dispatch` | **`build`**: rechaza almacenes de claves versionados (`*.keystore`, `*.jks`, `*.p12`, `*.pfx`), ejecuta `./gradlew testDebugUnitTest`, compila `assembleDebug` y `assembleDebugAndroidTest` (con el `google-services.json` versionado) y sube el APK de debug (7 días) junto con el informe de tests. |
| **Entrega** | [`entrega.yml`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/.github/workflows/entrega.yml) | `pull_request`, `push` a `master`, etiqueta `v*` y `workflow_dispatch` | **`docs`** (todo menos etiquetas): Dokka + `mkdocs build --strict`, y `mkdocs gh-deploy` en `master`. **`release`** (solo etiqueta `v*`): decodifica `ANDROID_KEYSTORE_BASE64`, compila `assembleRelease` firmado, verifica la firma con `apksigner` y publica `amani-<version>.apk` en GitHub Releases. Para relanzar una release, ejecuta el workflow a mano eligiendo la etiqueta en «Use workflow from». |

Los enlaces externos de la documentación no se comprueban automáticamente; `mkdocs build --strict` valida los internos en cada pull request ([DEC-18](../decisiones/dec-18.md)).

**Android SDK en el runner.** `ubuntu-latest` ya incluye el Android SDK. Los workflows solo aceptan las licencias con `sdkmanager --licenses`; el paso `android-actions/setup-android@v3` se retiró porque fallaba (`Failed to find package 'tools'`) antes de compilar.

## Caché y tiempos de CI

- **Gradle:** `gradle/actions/setup-gradle@v4` cachea dependencias, wrapper y build cache (`org.gradle.caching=true` en `gradle.properties`). Solo `master` escribe la caché; las demás ramas y los PR la leen.
- **NDK:** `actions/cache` conserva `ndk/26.1.10909125`, la versión fijada en `app/build.gradle.kts` que el runner no incluye.
- **Una sola invocación de Gradle** por job (`testDebugUnitTest assembleDebug assembleDebugAndroidTest`) y `paths-ignore` para no compilar en cambios solo de documentación.
- **Release sin credenciales:** `release` solo se firma si hay keystore y credenciales completas (`RELEASE_KEYSTORE_FILE/PASSWORD/ALIAS` en `local.properties` o en variables de entorno), siguiendo la guía de Android Developers [«Sign your app»](https://developer.android.com/studio/publish/app-signing). Sin ellas (PR, CodeQL, builds locales) `assemble` genera un APK sin firmar en lugar de fallar en `validateSigningRelease`. El keystore **no se versiona** (`*.keystore`, `*.jks` están en `.gitignore`); el job `release` de `entrega.yml` lo decodifica en la raíz, pasa las credenciales por variables de entorno y falla si `apksigner` no verifica el APK, de modo que nunca publica un release sin firmar.
- **Versiones de actions:** `checkout@v6`, `setup-java@v5`, `setup-gradle@v6`, `cache@v5`, y `upload-artifact@v6` (runtime Node 24; los `@v4`/`@v2` anteriores generaban avisos de Node 20 obsoleto).

## Generación del APK de release firmado

El job `release` de [`entrega.yml`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/.github/workflows/entrega.yml) reconstruye el almacén de claves en tiempo de ejecución a partir de los secretos del repositorio y pasa las credenciales a Gradle como variables de entorno, sin escribirlas en `local.properties`:

```yaml title=".github/workflows/entrega.yml (job release)"
env:
  RELEASE_KEYSTORE_FILE: release.keystore
  RELEASE_KEYSTORE_PASSWORD: ${{ secrets.RELEASE_KEYSTORE_PASSWORD }}
  RELEASE_KEYSTORE_ALIAS: ${{ secrets.RELEASE_KEYSTORE_ALIAS }}
run: |
  printf '%s' "$ANDROID_KEYSTORE_BASE64" | base64 --decode > release.keystore
  ./gradlew assembleRelease --stacktrace
```

Después, `apksigner verify --print-certs` comprueba la firma y la huella SHA-256 queda en el resumen del job. Para firmar a mano consulta [Publicar una release](../guias/publicar-release.md).

!!! note "Formato de distribución actual (APK vs AAB)"
    Los workflows generan paquetes `.apk` (`assembleDebug` y `assembleRelease`); no hay una tarea `bundleRelease` (`.aab`) ni integración con Fastlane o Google Play Console configurada en el repositorio.

!!! question "Pendiente de confirmar"
    Estos datos dependen del equipo y no se pueden verificar en el repositorio:

    - Habilitar GitHub Pages en la configuración del repositorio si aún no apunta a la rama gh-pages.
    - El procedimiento de despliegue del backend REST en su repositorio correspondiente.

## Siguientes pasos

- Consulta [Build y configuración](../referencia/configuracion.md) para ver los detalles de `signingConfigs` y `BuildConfig`.
- Revisa [Testing y calidad](testing.md) para las pruebas unitarias y de instrumentación.
