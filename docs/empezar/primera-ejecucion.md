# Primera ejecución

Tutorial para ver la app funcionando en un emulador en unos 15 minutos, partiendo de un equipo con Android Studio. Si necesitas el detalle de requisitos, consulta [Puesta en marcha](puesta-en-marcha.md).

## 1. Comprueba el entorno

- **JDK 17:** `java -version` debe mostrar la versión 17.
- **Android SDK con la API 36** y un emulador con API 25 o superior (la app admite desde Android 7.1).
- **Opcional:** la clave pública de Stripe en `local.properties` si quieres probar pagos; sin ella la app compila igual y solo falla el flujo de pago.

## 2. Clona y compila

```bash
git clone https://github.com/AmaniGrupo1/AmaniAndroid.git
cd AmaniAndroid
./gradlew assembleDebug
```

La primera compilación descarga dependencias y tarda varios minutos. El resultado es `app/build/outputs/apk/debug/app-debug.apk`. El repositorio incluye `app/google-services.json`, así que no hace falta configurar Firebase para compilar.

## 3. Instala y abre la app

Arranca un emulador desde Android Studio (*Device Manager*), selecciona la configuración `app` y pulsa **Run**. También puedes instalar el APK con `adb install -r app/build/outputs/apk/debug/app-debug.apk`.

Verás la pantalla de bienvenida (`principal`), con frases de ánimo y un menú superior para **iniciar sesión** o **registrarte** como paciente.

## 4. Inicia sesión

El cliente habla con el backend de **producción** (Cloud Run) por defecto, así que necesitas una cuenta que ese servidor reconozca.

!!! warning "Nunca uses datos reales"
    Esta app gestiona información clínica. Para pruebas usa solo cuentas y datos ficticios, y no cargues historiales de personas reales.

!!! question "Pendiente de confirmar"
    El equipo debe indicar las cuentas ficticias de prueba para cada rol (paciente, psicólogo y administración) y, si se quiere trabajar contra un backend local, el procedimiento oficial. Mientras tanto, puedes apuntar `RetrofitModule.kt` a `http://10.0.2.2:8080/` (la línea está comentada) si ejecutas el servidor en tu máquina.

## 5. Qué deberías ver según el rol

| Rol | Pantalla tras el login | Qué probar primero |
|---|---|---|
| Paciente | `pacienteHome` | Pestañas Citas, Chat, Diario y Ajustes |
| Psicólogo | `psicologoHome` | Agenda, lista de pacientes y Estadísticas |
| Administración | `pacientesSinPsicologo` | Asignar un psicólogo a un paciente |

El detalle de cada pantalla está en [Funcionalidades por rol](../funcionalidades/index.md).

## 6. Ejecuta los tests

```bash
./gradlew testDebugUnitTest
```

Ejecuta los tests unitarios de la JVM (no necesitan emulador ni red). Los de instrumentación (`connectedDebugAndroidTest`) sí necesitan un dispositivo.

## Si algo falla

| Síntoma | Qué revisar |
|---|---|
| `Unsupported class file major version` o error de JDK | Usa JDK 17 (`jvmToolchain(17)`) |
| No encuentra el SDK | Define `sdk.dir` en `local.properties` o `ANDROID_HOME` |
| Fallo con `debug.keystore.lock` en un contenedor | Exporta `ANDROID_USER_HOME` a un directorio con permisos ([DEC-10](../decisiones/dec-10.md)) |
| Las fotos de perfil no cargan | Cuatro pantallas usan una URL local fija para las imágenes; ver [limitaciones](../proyecto/limitaciones.md) |
| Más dudas | [Preguntas frecuentes](faq.md) |

## Siguientes pasos

- Recorre la [arquitectura](../arquitectura/index.md) para entender cómo se organiza el código.
- Haz tu primer cambio con [Añadir una pantalla](../guias/anadir-pantalla.md).
