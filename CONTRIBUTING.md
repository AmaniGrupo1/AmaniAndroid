# Guía de contribución

Gracias por colaborar en el cliente Android de **Amani Psicología**. Esta guía resume cómo preparar el entorno, proponer un cambio y qué comprueba el CI antes de fusionarlo. La documentación completa está en el [sitio de documentación](https://amanigrupo1.github.io/AmaniAndroid/).

## Antes de empezar

1. Instala **JDK 17** y el **Android SDK (API 36)**; el detalle está en [Puesta en marcha](docs/empezar/puesta-en-marcha.md).
2. El repositorio incluye `app/google-services.json`; si trabajas contra otro proyecto de Firebase, sustitúyelo solo en local y no lo subas. Para probar pagos añade la clave pública de Stripe (`STRIPE_PUBLISHABLE_KEY`) a `local.properties`.
3. Compila y ejecuta los tests para comprobar que el entorno funciona:

```bash
./gradlew assembleDebug
./gradlew testDebugUnitTest
```

## Flujo de trabajo

1. Crea una rama a partir de `master` con un nombre descriptivo (por ejemplo `feat/agenda-filtros` o `fix/chat-paginacion`).
2. Haz commits pequeños. El historial usa mensajes en español con prefijo opcional de tipo (`feat:`, `fix:`, `refactor(ui):`, `docs:`, `ci:`, `test:`, `chore:`).
3. Abre un pull request hacia `master` y rellena la [plantilla](.github/pull_request_template.md).
4. Espera a que pasen los checks y atiende los comentarios de revisión.

## Comprobaciones locales

| Comando | Para qué sirve |
|---|---|
| `./gradlew assembleDebug` | Compila el APK de debug |
| `./gradlew testDebugUnitTest` | Tests unitarios de la JVM (`app/src/test`) |
| `./gradlew connectedDebugAndroidTest` | Tests de instrumentación y de UI Compose (necesita dispositivo o emulador) |
| `./gradlew detekt ktlintCheck` | Análisis estático y estilo (`./gradlew ktlintFormat` formatea) |
| `./gradlew qualityCheck` | Detekt y ktlint juntos |
| `./gradlew koverVerifyDebug` | Umbral de cobertura (mínimo 7 %) |

Detekt y ktlint están en modo permisivo (`ignoreFailures = true`); aun así, no introduzcas avisos nuevos.

## Qué comprueba el CI

- **CI** (`.github/workflows/ci.yml`): tests unitarios, `assembleDebug` y `assembleDebugAndroidTest`. Firebase Test Lab solo corre si el repositorio define `TEST_LAB_ENABLED=true`.
- **Entrega** (`.github/workflows/entrega.yml`): compila la documentación con `mkdocs build --strict` en cada pull request y publica el sitio desde `master`.
- **CodeQL** y **SonarCloud** analizan el código de cada pull request.

## Documentación

Si tu cambio afecta a arquitectura, navegación, datos, build, permisos o CI, actualiza la página correspondiente de `docs/` siguiendo el mapa de [Mantener la documentación](docs/desarrollo/mantener-documentacion.md). Las decisiones de diseño o arquitectura se registran en [`DECISIONES.md`](DECISIONES.md) y los cambios visibles para el usuario en [`CHANGELOG.md`](CHANGELOG.md). Para previsualizar el sitio en local:

```bash
python -m pip install -r requirements-docs.txt
mkdocs serve
```

## Seguridad

- No subas `local.properties`, una versión local de `app/google-services.json`, keystores (`*.keystore`, `*.jks`), tokens ni credenciales de Google Cloud.
- Las reglas de Firebase se proponen en `*.proposed*` y se despliegan solo tras probarlas con el emulador.
- Si encuentras una vulnerabilidad, no abras una incidencia pública: avisa al equipo por un canal privado.

<!-- TODO: confirmar convención oficial de ramas y de mensajes de commit, número de revisores requeridos y canal privado para avisos de seguridad -->

## Licencia

El repositorio se presenta como proyecto educativo del IES Enrique Tierno Galván y **no incluye un archivo `LICENSE`**. Consulta con el equipo los permisos antes de reutilizar o redistribuir el código.
