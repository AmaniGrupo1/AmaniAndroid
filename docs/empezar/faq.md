# Preguntas frecuentes

Respuestas breves a las dudas que más se repiten al empezar. Cada una enlaza con la página que la desarrolla; si falta una respuesta, [abre una incidencia](https://github.com/AmaniGrupo1/AmaniAndroid/issues).

## Compilar y ejecutar

??? question "¿Puedo compilar sin la clave de Stripe?"
    Sí. Si `STRIPE_PUBLISHABLE_KEY` no está en `local.properties`, `app/build.gradle.kts` la compila como cadena vacía, así que el resto de la app funciona y solo falla el flujo de pago. Ver [Puesta en marcha](puesta-en-marcha.md).

??? question "¿Cómo apunto la app a un backend local?"
    En [`RetrofitModule.kt`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/java/org/ies/tierno/applicationamani/di/RetrofitModule.kt) hay una línea comentada con `http://10.0.2.2:8080/` (el alias del host dentro del emulador) junto a la URL de producción. Hoy se cambia editando ese módulo; no hay un mecanismo de entornos en `BuildConfig`. Además, cuatro pantallas de perfil construyen las URLs de imágenes con su propia `BASE_URL`; ver [limitaciones conocidas](../proyecto/limitaciones.md).

??? question "¿Por qué `assembleRelease` genera un APK sin firmar?"
    Porque la firma solo se configura cuando hay keystore, contraseña y alias (`local.properties` o variables de entorno `RELEASE_KEYSTORE_*`). El job `release` los aporta al publicar una etiqueta `v*`. Ver [DEC-16](../decisiones/dec-16.md) y [Publicar una release](../guias/publicar-release.md).

## Arquitectura

??? question "¿Por qué Koin y no Hilt?"
    El proyecto usa Koin 4.1.1 para la inyección de dependencias (módulos en `di/`). No hay una decisión registrada que explique la elección frente a Hilt; si el equipo la conoce, debería añadirse como ADR en `DECISIONES.md`. Ver [Inyección de dependencias](../arquitectura/inyeccion-dependencias.md).

??? question "¿Por qué casi ningún repositorio tiene interfaz?"
    Solo `ChatRepository` se declara como contrato en `domain/repository/`; el resto son clases concretas de `data/repositorio/` que los casos de uso y los ViewModels reciben directamente. Es una simplificación respecto a Clean Architecture estricta. Ver [Arquitectura](../arquitectura/index.md).

## Chat

??? question "¿Por qué el chat escribe directamente en Firebase y no pasa por el backend?"
    El chat activo (V2) usa Realtime Database para enviar y recibir. El camino por el endpoint REST `POST /api/chats/messages` pertenece al chat V1, que ya no está conectado. Al enviar un mensaje, la app no llama al backend, y el token FCM tampoco se registra allí, por lo que las notificaciones push del chat siguen pendientes. Ver [Chat](../funcionalidades/chat/index.md).

??? question "¿Por qué los mensajes nunca aparecen como «entregados»?"
    Realtime Database no informa de que un mensaje haya llegado al dispositivo destino, solo de que está escrito y de que el otro participante lo marcó como leído. Por eso los estados son `SENDING`, `SENT`, `READ` y `FAILED`. Ver [Estados y sincronización](../funcionalidades/chat/estados-y-sincronizacion.md).

??? question "¿Son seguras las conversaciones?"
    Todavía no del todo: las reglas de Firebase desplegadas solo exigen usuario autenticado, y la propuesta más estricta no está desplegada. Ver [Seguridad del chat](../funcionalidades/chat/seguridad.md).

## CI y documentación

??? question "¿Cómo firmo el APK de release?"
    Con un keystore propio: en local, deja `release.keystore` en la raíz, define `RELEASE_KEYSTORE_FILE`, `RELEASE_KEYSTORE_PASSWORD` y `RELEASE_KEYSTORE_ALIAS` y ejecuta `./gradlew assembleRelease`; en GitHub, crea los secretos y empuja una etiqueta `v*`. Pasos completos en [Publicar una release](../guias/publicar-release.md).

??? question "¿Se ejecutan los tests de instrumentación en CI?"
    No: el CI los compila (`assembleDebugAndroidTest`) pero no los lanza en un dispositivo. Ejecútalos en local con `./gradlew connectedDebugAndroidTest`. Ver [CI/CD y publicación](../calidad/ci-cd.md).

??? question "¿Dónde edito las decisiones, el changelog y el roadmap?"
    En la raíz del repositorio (`DECISIONES.md`, `CHANGELOG.md`, `PLAN-MEJORA.md`). El sitio genera sus páginas en cada compilación. Ver [Contribuir a la documentación](../proyecto/contribuir-documentacion.md).

??? question "¿Cómo veo el sitio de documentación en local?"
    `python -m pip install -r requirements-docs.txt` y `mkdocs serve`. Para una compilación estricta usa `mkdocs build --strict`.

## Siguientes pasos

- Si ya compila, sigue con la [primera ejecución](primera-ejecucion.md).
- Para ampliar la app, empieza por las [guías](../guias/index.md).
