---
title: Inicio
hide:
  - navigation
  - toc
---

<div class="hero" markdown>

<img class="hero-logo" src="assets/logo.png" alt="Amani Psicología" width="320" height="120">

# Documentación del cliente Android

Cliente Android nativo (`v0.1.0`) para consultas psicológicas, agenda, diario emocional y chat entre pacientes, psicólogos y administración.

[Empezar :material-arrow-right:](empezar/puesta-en-marcha.md){ .md-button .md-button--primary }
[Ver en GitHub :fontawesome-brands-github:](https://github.com/AmaniGrupo1/AmaniAndroid){ .md-button }

</div>

<div class="stack" markdown>
<span>minSdk 25</span>
<span>targetSdk 36</span>
<span>Kotlin 2.2.10</span>
<span>Compose BOM 2026.04.01</span>
<span>Koin 4.1.1</span>
<span>47 rutas</span>
</div>

Documentación del módulo `:app` (`org.ies.tierno.applicationamani`). Las versiones salen de [`gradle/libs.versions.toml`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/gradle/libs.versions.toml) y [`app/build.gradle.kts`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/app/build.gradle.kts).

## ¿Qué quieres hacer?

<div class="grid cards" markdown>

-   :material-rocket-launch:{ .lg .middle } **Ejecutar la app**

    ---

    Instala JDK 17 y el SDK, compila y abre la app en un emulador.

    [:octicons-arrow-right-24: Puesta en marcha](empezar/puesta-en-marcha.md) · [Primera ejecución](empezar/primera-ejecucion.md)

-   :material-source-pull:{ .lg .middle } **Contribuir al código**

    ---

    Añade pantallas, endpoints o tablas siguiendo las convenciones reales del proyecto.

    [:octicons-arrow-right-24: Guías prácticas](guias/index.md) · [Cómo contribuir](proyecto/contribuir.md)

-   :material-sitemap:{ .lg .middle } **Entender la arquitectura**

    ---

    Clean + MVVM, flujo unidireccional, capas, navegación y datos.

    [:octicons-arrow-right-24: Arquitectura](arquitectura/index.md) · [Capa de datos](arquitectura/datos-y-persistencia.md)

-   :material-account-group-outline:{ .lg .middle } **Ver qué hace cada rol**

    ---

    Pantallas de paciente, psicólogo y administración, y los módulos de chat y diario.

    [:octicons-arrow-right-24: Por rol](funcionalidades/index.md) · [Chat](funcionalidades/chat/index.md)

-   :material-ship-wheel:{ .lg .middle } **Publicar y operar**

    ---

    CI/CD, release firmado, secretos y seguridad.

    [:octicons-arrow-right-24: CI/CD](calidad/ci-cd.md) · [Publicar una release](guias/publicar-release.md)

-   :material-compass-outline:{ .lg .middle } **Seguir las decisiones**

    ---

    Registro de decisiones (ADR), roadmap y registro de cambios.

    [:octicons-arrow-right-24: Decisiones](decisiones/index.md) · [Roadmap](roadmap.md) · [Cambios](changelog.md)

</div>

## El proyecto en cifras

| Dato | Valor | Dónde se verifica |
|---|---|---|
| Versión de la app | `0.1.0` (`versionCode 6`) | `app/build.gradle.kts` |
| Rutas de navegación | 47 | `Screens.kt` y `NavGraph.kt` |
| Casos de uso | 37 | `domain/usecases/` |
| ViewModels | 38 (incluye `BaseViewModel`) | `presentation/viewmodels/` y `core/viewmodel/` |
| Interfaces Retrofit | 16 | `data/remoto/` |
| Archivos de tests unitarios | 86 (415 pruebas) | `app/src/test/` |
| Idiomas | Español, inglés y catalán | `res/values*/strings.xml` |

## Qué cubre cada rol

<div class="grid cards" markdown>

-   :material-account-heart:{ .lg .middle } **Paciente**

    ---

    Citas con pago Stripe y videollamada Jitsi, chat con adjuntos, diario emocional sin conexión, historial clínico en PDF y soporte.

-   :material-account-tie:{ .lg .middle } **Psicólogo**

    ---

    Agenda y disponibilidad, pacientes e historial clínico, chat, estadísticas Vico y perfil profesional.

-   :material-shield-account:{ .lg .middle } **Administración**

    ---

    Altas y bajas, asignación de psicólogo, cambio de rol, terapias, situaciones y documentos legales.

</div>

## Flujo de la arquitectura

```mermaid
flowchart LR
    UI["Pantallas Compose"] --> VM["ViewModels (StateFlow)"]
    VM --> UC["UseCases (Domain)"]
    UC --> Repo["Repositories (Data)"]
    Repo --> API["Retrofit 3.0.0 + OkHttp"]
    Repo --> FB["Firebase RTDB / Firestore / Storage"]
    Repo --> Local["Room 2.8.4 + DataStore 1.2.1"]
```

!!! note "Alcance del repositorio"
    Este repositorio es el cliente Android (`:app`). El servidor REST en Cloud Run vive aparte. Tabla de versiones: [Build y configuración](referencia/configuracion.md). Capturas: [Demo y capturas](empezar/demo-y-capturas.md).

## Cómo se organiza esta documentación

| Sección | Para qué sirve |
|---|---|
| **Empezar** | Tutorial: ver la app funcionando y resolver las dudas más frecuentes |
| **Guías** | Recetas para completar una tarea concreta |
| **Arquitectura** y **Funcionalidades** | Explicación de cómo y por qué está hecho |
| **Referencia** y **Diseño** | Datos exactos: endpoints, permisos, versiones, tokens de diseño |
| **Calidad y entrega** | Tests, CI/CD y seguridad |
| **Proyecto** | Decisiones, roadmap, cambios, limitaciones y cómo contribuir |

## Siguientes pasos

- Compila en local con [Puesta en marcha](empezar/puesta-en-marcha.md).
- Recorre los paquetes en [Arquitectura](arquitectura/index.md) y [Estructura del proyecto](arquitectura/estructura-proyecto.md).
