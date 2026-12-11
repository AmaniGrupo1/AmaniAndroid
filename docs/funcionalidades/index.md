# Funcionalidades por rol

Qué puede hacer cada rol en la app y por qué pantallas se mueve. Las cifras y rutas salen de [`Screens.kt`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/java/org/ies/tierno/applicationamani/presentation/navigation/screen/Screens.kt), [`NavGraph.kt`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/java/org/ies/tierno/applicationamani/presentation/navigation/navGraph/NavGraph.kt) y [`AmaniBottomBar.kt`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/src/main/java/org/ies/tierno/applicationamani/presentation/ui/componente/AmaniBottomBar.kt).

## Cómo se decide qué ve cada rol

- **Pantalla inicial común:** todos los usuarios arrancan en `principal`. No hay inicio de sesión automático: una sesión guardada no salta la pantalla de bienvenida.
- **Destino tras el login:** administración va a `pacientesSinPsicologo`, psicología a `psicologoHome` y cualquier otro rol a `pacienteHome`.
- **Barra inferior:** depende de `session.rol` normalizado a minúsculas. Paciente tiene 6 pestañas, psicología 5 y administración 5 (la pestaña «Más» está desactivada).
- **Sin control de acceso por ruta:** el grafo registra las **47 rutas** para todos. El rol solo cambia el destino del login y la barra inferior; la única comprobación es la de `chat/...`, que exige que el usuario de la ruta coincida con el de la sesión. La autorización real corresponde al backend.

!!! warning "Rol «psicóloga» con tilde"
    La barra inferior reconoce `psicóloga`, pero el login solo reconoce `psicologo` y `psicologa`: con tilde, el usuario acabaría en `pacienteHome`. Las listas de normalización están duplicadas en `NavGraph.kt`, `LoginScreen.kt` y `ChatListViewModel.kt`.

## Pantallas por rol

=== "Paciente"

    Barra inferior: **Inicio · Citas · Chat · Juego · Diario · Ajustes**.

    | Pantalla (ruta) | Qué hace |
    |---|---|
    | Inicio (`pacienteHome`) | Panel con el psicólogo asignado, saludo y un asistente de IA («Copiloto», `POST api/rag/ask`) |
    | Citas (`agendaCitaScreen`) | Lista de citas: cancelar, ver terapia, contactar, videollamada Jitsi y botón para crear una |
    | Nueva cita (`citas`) | Calendario, franjas horarias, terapia, modalidad, método de pago y añadir al calendario del dispositivo |
    | Pago (`paymentScreen/...`) | Pago con tarjeta mediante Stripe PaymentSheet |
    | Chat (`chatList`, `chat/...`) | Conversación con su psicólogo. Ver [Chat](chat/index.md) |
    | Juego (`entretenimiento`, `juegoSnake`) | Menú de entretenimiento y juego Snake |
    | Diario (`diarioEmocional`) | Diario emocional con rueda de Plutchik. Ver [Diario emocional](diario-emocional.md) |
    | Ajustes (`settingsCliente`) | Idioma, tema, notificaciones, documentos legales, soporte y cierre de sesión |
    | Perfil (`perfilPaciente/...`) | Datos personales y foto (cámara o galería) |
    | Historial clínico (`historialClinico/...`) | Historial con generación y envío de PDF (iText) |

=== "Psicólogo"

    Barra inferior: **Agenda · Pacientes · Estadísticas · Chat · Ajustes**.

    | Pantalla (ruta) | Qué hace |
    |---|---|
    | Agenda (`psicologoAgenda`) | Calendario mensual: crear, editar y cancelar citas, bloquear días, disponibilidad semanal y videollamada |
    | Pacientes (`psicologoHome`) | Pacientes asignados como tarjetas desplegables y acceso a crear historial clínico |
    | Estadísticas (`estadisticasPsicologo`) | Evolución emocional por paciente y periodo con gráficas Vico (líneas o barras) |
    | Chat (`chatList`, `chat/...`) | Conversaciones con sus pacientes. Ver [Chat](chat/index.md) |
    | Ajustes (`settingPsicologo`) | Idioma, tema, horario semanal, documentos legales y reporte de problemas |
    | Alta de paciente (`registroPacienteDesdePsicologo`) | Registra un paciente nuevo |
    | Historial (`crearHistorialClinico/...`, `historialClinico/...`) | Nueva entrada y consulta del historial clínico |
    | Perfil (`perfilPsicologo/...`, `editProfilePsicologo/...`) | Perfil propio y datos profesionales |

    `settingsPsicologo` y `settingPsicologo` son dos rutas para la **misma** pantalla de ajustes (una desde la barra y otra desde el menú superior).

=== "Administración"

    Barra inferior: **Inicio · Pacientes · Psicólogos · Ajustes · Más** (la última, desactivada).

    | Pantalla (ruta) | Qué hace |
    |---|---|
    | Inicio (`home`) | Psicólogos con sus pacientes asignados y botón para asignar |
    | Pacientes sin psicólogo (`pacientesSinPsicologo`) | Pacientes pendientes de asignación; `listarPsicologo/{pacienteId}` asigna uno |
    | Psicólogos (`listarPsicologoSimple`) | Listado con acciones rápidas; `agregarPsicologo` da de alta y `listarPsicologosBaja` reactiva |
    | Ajustes (`settingsAdmin`) | Concentrador: perfil, terapias, situaciones, políticas legales y cambio de rol |
    | Terapias y situaciones (`terapias`, `crearSituaciones`) | Altas, bajas y edición |
    | Políticas (`politicaPrivacidad`) | Edición de documentos legales |
    | Cambiar rol (`cambiarRol`) | Lista y filtra usuarios y cambia su rol |
    | Altas (`agregarAdmin`, `registro`) | Registra administradores y pacientes |

    Desde el menú superior de administración también se llega a `citas` y `psicologoAgenda`, que comparte con los otros roles.

## Funcionalidades transversales

| Funcionalidad | Qué hay | Dónde |
|---|---|---|
| Pagos | Pago con tarjeta mediante Stripe; `POST /api/payments/create-intent` devuelve el `clientSecret` | `PaymentScreen.kt`, `PaymentViewModel`, `PaymentApiService` |
| Videollamada | Jitsi en citas de modalidad `LLAMADA`. La sala se llama `AmaniSession_<idCita>` y el backend entrega el JWT (`GET /api/jitsi/token/{room}`) | `AgendaCitaScreen.kt`, `CitasScreen.kt`, `PsicologoAgendaScreen.kt` |
| Recordatorios de cita | Notificación local 30 minutos antes con WorkManager | `NotificationUtils.kt`, `CitaNotificationWorker.kt` |
| Notificaciones push (FCM) | El servicio existe pero el token **no se registra** en ningún sitio | [Seguridad del chat](chat/seguridad.md) |
| Documentos legales | Lectura (`documentoLegalDetail/{tipo}`: términos o privacidad) para los tres roles y edición solo para administración | `DocumentoLegalApi`, `GestionPoliticasScreen` |
| Soporte | Dos sistemas independientes: `reportarProblema` (Firestore + extensión de correo, el activo) y tickets REST (`nuevoTicket`, `misTickets`, sin navegación de entrada) | `TicketScreen.kt`, `SoporteTicketApi` |
| Copiloto de IA | Consulta RAG del paciente; existe `uploadPdf` sin interfaz que lo llame | `CopilotoAi.kt` |
| Idiomas | Español (por defecto), inglés y catalán; faltan 3 cadenas en inglés y 8 en catalán, que caen al español | `res/values*/strings.xml` |

## Lo que no existe todavía

- **Cuestionario del paciente:** hay endpoints (`TestApi`) y una pantalla de administración para crear preguntas, pero ninguna interfaz permite responderlas; `QuestionnaireScreen` es un esqueleto con textos de ejemplo y su ruta no se alcanza desde ninguna pantalla.
- **Rutas sin navegación de entrada:** `questionnaire`, `principalCliente`, `calendario`, `test`, `editarCitaScreen/{citaId}`, `nuevoTicket` y `misTickets`. Además `ListadoPacientesScreen` navega a `editarPaciente/{id}`, una ruta que no existe y fallaría al ejecutarse.
- **Pantallas sin ruta:** 11 archivos de pantalla sin registrar en el grafo ([DEC-07](../decisiones/dec-07.md)).
- **Cierre de sesión completo:** `AuthRepository.logout()` no se llama desde ninguna pantalla; «cerrar sesión» solo navega a `login`. El token y la sesión siguen en DataStore hasta el siguiente inicio de sesión.

## Siguientes pasos

- Profundiza en el [chat](chat/index.md) y en el [diario emocional](diario-emocional.md).
- Consulta el [grafo de navegación](../arquitectura/navegacion.md) para ver todas las rutas.
- Añade una pantalla con la guía [Añadir una pantalla](../guias/anadir-pantalla.md).
