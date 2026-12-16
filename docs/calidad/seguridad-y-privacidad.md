# Seguridad y privacidad

Esta página documenta la gestión de autenticación, tráfico de red, almacenamiento local, reglas de respaldo y hallazgos de seguridad verificados en [`.gitignore`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/.gitignore), [`AndroidManifest.xml`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/AndroidManifest.xml) y las reglas de Firebase en la raíz del repositorio.

## Autenticación, tokens y almacenamiento local

- **Persistencia del JWT:** [`TokenDataStore`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/java/org/ies/tierno/applicationamani/data/local/TokenDataStore.kt) guarda el token en DataStore Preferences (`auth_prefs`), mientras que [`TokenHolder`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/java/org/ies/tierno/applicationamani/data/local/TokenHolder.kt) mantiene la copia en memoria consumida por [`AuthInterceptor`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/java/org/ies/tierno/applicationamani/data/remoto/AuthInterceptor.kt).
- **Expiración de sesión (HTTP 401):** [`TokenRefreshInterceptor`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/java/org/ies/tierno/applicationamani/data/remoto/TokenRefreshInterceptor.kt) intercepta códigos `401` y publica `AuthEvent.Unauthorized` en [`AuthEventChannel`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/java/org/ies/tierno/applicationamani/data/local/AuthEventChannel.kt). **Ningún código recoge ese evento**: un 401 no cierra la sesión ni renueva el token.
- **Enmascaramiento en trazas de navegación:** [`NavGraph.kt`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/java/org/ies/tierno/applicationamani/presentation/navigation/navGraph/NavGraph.kt) sustituye por `"***"` cualquier argumento de ruta cuyo nombre contenga `password` o `token` antes de registrarlo en `CrashReporter`.
- **Token sin cifrar y cierre de sesión incompleto:** el JWT se guarda en DataStore en texto plano. `AuthRepository.logout()` (cierra Firebase, borra el token y la sesión) no se llama desde ninguna pantalla: «cerrar sesión» solo navega a `login`, así que el token y la sesión permanecen hasta el siguiente inicio de sesión. Tampoco se vacía la base Room del diario.
- **No hay inicio de sesión automático:** abrir la app con una sesión guardada no salta la pantalla de bienvenida.

## Tráfico de red, copias de seguridad y reglas Firebase

1. **Tráfico en texto claro (`usesCleartextTraffic="true"`):** [`AndroidManifest.xml`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/AndroidManifest.xml) permite tráfico HTTP en claro de forma global y no define aún un archivo `network_security_config.xml`. Aunque la URL activa en [`RetrofitModule.kt`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/java/org/ies/tierno/applicationamani/di/RetrofitModule.kt) usa HTTPS (`https://amani-api-560473593904.europe-west1.run.app/`), existen referencias HTTP locales en pantallas de perfil señaladas en [`PLAN-MEJORA.md`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/PLAN-MEJORA.md).
2. **Copias de seguridad (`allowBackup="true"`):** los archivos [`res/xml/backup_rules.xml`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/res/xml/backup_rules.xml) y [`res/xml/data_extraction_rules.xml`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/res/xml/data_extraction_rules.xml) mantienen su plantilla por defecto con las reglas `<include>`/`<exclude>` comentadas, por lo que no excluyen explícitamente `datastore/` ni `amani_local.db`.
3. **Reglas de Firebase versionadas:** el repositorio incluye [`firestore.rules`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/firestore.rules), [`storage.rules`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/storage.rules), [`database/rules.json`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/database/rules.json) y [`firebase-database-rules.json`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/firebase-database-rules.json).

## Gestión de secretos y estado de `.gitignore`

[`.gitignore`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/.gitignore) excluye `local.properties`, `/secrets.properties`, `*.keystore`, `*.jks`, `*.p12`, `*.pfx`, `*.pem`, `*.keystore.b64` y `keystore.properties`:

```gitignore title=".gitignore"
local.properties
/secrets.properties
*.keystore
*.jks
*.p12
*.pfx
*.pem
*.keystore.b64
keystore.properties
```

- **`app/google-services.json` sí está versionado** (su exclusión aparece comentada). Contiene la clave de API de cliente de Firebase, que es un identificador y no un secreto; restríngela en Google Cloud Console por paquete y huella SHA-1. Los workflows lo sustituyen por el secreto `GOOGLE_SERVICES_JSON`.
- **`app/release.keystore` ya no está versionado**, pero sigue en el historial de git (se añadió en el commit `22aa9a65f`). El repositorio es público: trátalo como expuesto hasta rotar la clave. La purga del historial y la rotación están propuestas en [DEC-17](../decisiones/dec-17.md) y descritas en [Rotar secretos](../guias/rotar-secretos.md); aún no se han ejecutado. El CI rechaza cualquier `*.keystore`, `*.jks`, `*.p12` o `*.pfx` versionado.
- No hay ningún otro archivo con aspecto de credencial versionado.

## Reglas de Firebase del chat

Las reglas desplegadas (`firebase-database-rules.json`, `storage.rules`, `firestore.rules`) solo exigen `auth != null`: cualquier usuario autenticado podría leer o escribir en cualquier sala. Existe una propuesta (`firebase-database-rules.proposed.json`, `storage.rules.proposed`) que limita cada sala a sus dos participantes y liga `idSender` a `auth.uid`. **No está desplegada** y asume que el UID del custom token es el `idUsuario` numérico, algo aún sin confirmar. Detalle en [Auditoría del chat](../funcionalidades/chat/pruebas-y-auditoria.md). Esto no constituye una auditoría de cumplimiento del RGPD.

## Hallazgos de código

| Hallazgo | Dónde | Detalle |
|---|---|---|
| JWT completo en el registro | `AuthRepository.kt` (línea 76) | `Timber.d("Saved token: …")`; solo se imprime en compilaciones de depuración |
| Prefijo del JWT en el registro | `AuthInterceptor.kt` (línea 27) | Registra 20 caracteres con `Log.d`, sin condicionarlo a depuración: llega a release |
| Token de FCM en el registro | `AmaniFirebaseMessagingService.kt` (línea 23) | Se escribe completo |
| Clave publicable de Stripe en stdout | `AmaniApplication.kt` (línea 69) | Es una clave pública, pero aparece en Logcat de cualquier compilación |
| Diario compartido entre usuarios | `EntradaDiarioEntity`, `AuthRepository.logout()` | La tabla no tiene columna de usuario y el cierre de sesión no la vacía |
| Rol «psicóloga» inconsistente | `LoginScreen.kt`, `NavGraph.kt` | El login lo envía a la pantalla de paciente; la barra inferior sí lo reconoce |
| Sin control de acceso por ruta | `NavGraph.kt` | Las 47 rutas se registran para todos los roles; solo se valida `chat/...` |

Las correcciones están priorizadas en el [roadmap](../roadmap.md).

!!! question "Pendiente de confirmar"
    Estos datos dependen del equipo y no se pueden verificar en el repositorio:

    - La revisión de reglas de seguridad de Firebase y permisos por rol antes de operar con datos reales.
    - La política de privacidad, retención y cifrado local aplicable al despliegue en producción.

## Siguientes pasos

- Revisa los permisos declarados en [Manifest y permisos](../referencia/manifest-y-permisos.md).
- Consulta las acciones correctivas priorizadas en el [roadmap](../roadmap.md) y las [limitaciones conocidas](../proyecto/limitaciones.md).
- Rota credenciales con la guía [Rotar secretos](../guias/rotar-secretos.md).
