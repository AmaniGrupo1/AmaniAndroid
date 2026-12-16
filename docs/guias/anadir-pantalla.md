# Añadir una pantalla

Cómo crear una pantalla Compose nueva con su ruta, su ViewModel y, si procede, una pestaña en la barra inferior. Los ejemplos son los del código actual.

!!! info "Rutas de archivo"
    `presentation/...` y `di/...` cuelgan de `app/src/main/java/org/ies/tierno/applicationamani/`. Las declaraciones `package` de muchos archivos no coinciden con su carpeta, así que copia los `import` de `NavGraph.kt` o `AppModule.kt` en lugar de deducirlos.

## 1. Declara la ruta

En `presentation/navigation/screen/Screens.kt` cada ruta es un objeto de la clase sellada `Screens`:

```kotlin title="Screens.kt"
object citas : Screens("citas")
object chat : Screens("chat/{currentUserId}/{otherUserId}/{otherUserName}") {
    fun createRoute(currentUserId: Long, otherUserId: Long, otherUserName: String): String =
        "chat/$currentUserId/$otherUserId/${Uri.encode(otherUserName)}"
}
```

Si la ruta lleva argumentos, crea una función `createRoute(...)` que los codifique con `Uri.encode`. No navegues nunca con cadenas a mano: `ListadoPacientesScreen` llama a `navigate("editarPaciente/$id")` y esa ruta no existe, así que fallaría al ejecutarse.

## 2. Regístrala en el grafo

En `presentation/navigation/navGraph/NavGraph.kt` añade un `composable(...)` dentro del `NavHost`. Cada ruta de `Screens` debe tener el suyo:

```kotlin title="NavGraph.kt"
composable(Screens.chatList.route) {
    val viewModel: ChatListViewModel = koinViewModel()
    ChatListScreen(navController = navController, viewModel = viewModel)
}
```

Con argumentos, declara `navArgument(...)` con su `NavType` y léelos de `backStackEntry.arguments`. Para navegar usa `navController.navigate(Screens.x.route)` o `Screens.x.createRoute(...)`.

## 3. Crea el ViewModel y regístralo en Koin

El ViewModel va en `presentation/viewmodels/<funcionalidad>/`. Expón el estado como `StateFlow` inmutable y los eventos de un solo uso como `SharedFlow`:

```kotlin title="PaymentViewModel.kt"
private val _uiState = MutableStateFlow<PaymentUiState>(PaymentUiState.Idle)
val uiState: StateFlow<PaymentUiState> = _uiState.asStateFlow()
```

Regístralo en `di/AppModule.kt` con constructor posicional (en el proyecto no se usa `viewModelOf`):

```kotlin title="AppModule.kt"
viewModel { PaymentViewModel(get(), get()) }
```

Hay tres formas de obtenerlo en la pantalla: compartido en `NavGraph` y pasado hacia abajo, por destino con `koinViewModel()` dentro del `composable` o como parámetro por defecto de la pantalla. Un ViewModel con parámetros de ruta (como el del chat) se declara con `viewModel { params -> ... }` y se crea con `koinViewModel(parameters = { parametersOf(...) })`.

## 4. Escribe la pantalla

Separa la pantalla con estado de su contenido sin estado, para poder previsualizarla. El patrón de `MisTicketsScreen.kt`:

```kotlin title="MisTicketsScreen.kt"
@Composable
fun MisTicketsScreen(navController: NavController, viewModel: SoporteTicketViewModel = koinViewModel()) {
    val state by viewModel.uiState.collectAsStateWithLifecycle()
    MisTicketsContent(state = state /* ... */)
}
```

- Envuelve las previsualizaciones en `AppTheme` y añade tres variantes: claro, oscuro y `fontScale = 1.5f`.
- Usa solo los tokens de `ui/theme` (`MaterialTheme`, `Spacing`, `Dimensions`); consulta el [Sistema de diseño](../design/design-system.md).
- Las cadenas van en `res/values/strings.xml` **y** en `values-en` y `values-ca`. Si falta una traducción, la app muestra el texto en español.

## 5. Pestaña de la barra inferior (opcional)

Si la pantalla es una pestaña, añade un `AmaniBottomBarItem` a la lista de su rol en `presentation/ui/componente/AmaniBottomBar.kt` (`pacienteItems()`, `adminItems()` o `psicologoItems()`). Una ruta `null` se dibuja como pestaña desactivada.

## Trampas conocidas

- **La barra se oculta en rutas que empiezan por `chat`:** `NavGraph` usa `startsWith("chat")`, así que una ruta nueva con ese prefijo, o la propia `chatList`, no mostrará la barra.
- **Las rutas con argumentos no resaltan la pestaña:** la selección compara la ruta exacta (`currentRoute == item.route`).
- **No hay control de acceso por rol:** el grafo registra todas las rutas para todos. Si la pantalla es sensible, valida en el ViewModel y en el backend.
- **Rutas y nombres que no coinciden:** `adminHome` es la cadena `"home"` y `documentoLegalDetail` es `"documento_legal_detail/{tipo}"`; busca por la cadena, no por el nombre del objeto.

## Comprueba y documenta

1. `./gradlew assembleDebug testDebugUnitTest`.
2. Añade un test del ViewModel en `app/src/test/.../presentation/viewmodels/`.
3. Actualiza [Navegación](../arquitectura/navegacion.md) y, si cambia lo que ve un rol, [Funcionalidades por rol](../funcionalidades/index.md).

## Siguientes pasos

- Conecta la pantalla con datos remotos en [Añadir un endpoint](anadir-endpoint.md).
- Persiste datos locales con [Añadir una tabla Room](anadir-tabla-room.md).
