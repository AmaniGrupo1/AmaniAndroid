# Añadir un endpoint

Cómo consumir un endpoint nuevo del backend REST: interfaz Retrofit, DTO, repositorio, caso de uso y ViewModel. El ejemplo de referencia es el pago (`PaymentApiService` → `PaymentRepository` → `CreatePaymentIntentUseCase` → `PaymentViewModel`).

## 1. Declara la interfaz Retrofit

Las interfaces viven en `data/remoto/` y se nombran `XxxApi` (hay excepciones como `PaymentApiService`):

```kotlin title="PaymentApiService.kt"
interface PaymentApiService {
    @POST("/api/payments/create-intent")
    suspend fun createPaymentIntent(
        @Body request: CreatePaymentIntentRequestDTO,
    ): PaymentIntentResponseDTO
}
```

Dos estilos de retorno conviven: el DTO directo (lanza excepción ante un error HTTP) y `Response<T>` (hay que comprobar `isSuccessful`). Elige uno por interfaz y, para uno nuevo, prefiere el DTO directo envuelto en `runCatching` en el repositorio.

## 2. Crea los DTO

Los DTO van en `dto/<funcionalidad>/` (un paquete de la raíz, no de `data/`) como `data class` para Gson. Si el nombre JSON difiere del de Kotlin, usa `@SerializedName` como en `dto/payment/PaymentDtos.kt`.

## 3. Registra la interfaz en Koin

En `di/RetrofitModule.kt`, bloque `// APIs`, añade una línea por interfaz (e importa la clase):

```kotlin title="RetrofitModule.kt"
single<PaymentApiService> { get<Retrofit>().create(PaymentApiService::class.java) }
```

No hace falta configurar la autenticación: `AuthInterceptor` añade `Authorization: Bearer <token>` a todas las peticiones. La URL base está fijada en este módulo (hay una línea comentada para el emulador, `http://10.0.2.2:8080/`).

## 4. Repositorio

En `data/repositorio/` (carpeta en español). Devuelve `Result` para que las capas superiores gestionen el fallo:

```kotlin title="PaymentRepository.kt"
class PaymentRepository(private val paymentApiService: PaymentApiService) {
    suspend fun createPaymentIntent(citaId: Long): Result<PaymentIntentResponseDTO> =
        runCatching { paymentApiService.createPaymentIntent(CreatePaymentIntentRequestDTO(citaId)) }
}
```

Regístralo con `single { PaymentRepository(get()) }` en `di/AppModule.kt`.

## 5. Caso de uso

En `domain/usecases/<funcionalidad>/`, con `operator fun invoke`. Regístralo como `factory`:

```kotlin title="CreatePaymentIntentUseCase.kt"
class CreatePaymentIntentUseCase(private val repository: PaymentRepository) {
    suspend operator fun invoke(citaId: Long) = repository.createPaymentIntent(citaId)
}
```

No todos los ViewModels pasan por un caso de uso (`CitasViewModel` usa `CitasRepository` directamente); mantén el caso de uso si hay lógica de negocio que reutilizar.

## 6. ViewModel

Lanza la llamada en `viewModelScope` y trata siempre el fallo con `onFailure`. Los ViewModels que extienden `BaseViewModel` (`LoginViewModel`, `CitasViewModel`) disponen de `safeLaunch`, que solo atrapa excepciones **no controladas**; un `Result.failure` hay que gestionarlo igualmente.

## Trampas conocidas

- **Los 401 no cierran la sesión:** `TokenRefreshInterceptor` emite `AuthEvent.Unauthorized`, pero ningún código lo recoge y no hay renovación del token.
- **Rutas con y sin `/` inicial** conviven en las interfaces; funciona porque Retrofit las resuelve contra la URL base, pero mantén el estilo del archivo.
- **No registres datos sensibles** en logs ni en el reportero de fallos (`CrashReporter`).

## Comprueba y documenta

1. Test del repositorio con `mockk()` de la interfaz y `coEvery`, siguiendo `AjustesRepositoryTest`.
2. Añade el endpoint a [API y endpoints](../referencia/api-endpoints.md).
3. Si cambia la superficie de red o los permisos, revisa [Seguridad y privacidad](../calidad/seguridad-y-privacidad.md).

## Siguientes pasos

- Muestra los datos en una pantalla con [Añadir una pantalla](anadir-pantalla.md).
- Revisa la [capa de datos](../arquitectura/datos-y-persistencia.md) y la [inyección de dependencias](../arquitectura/inyeccion-dependencias.md).
