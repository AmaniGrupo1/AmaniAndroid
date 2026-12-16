# Contribuir a la documentación

Esta guía explica cómo ejecutar y validar localmente el sitio MkDocs definido en [`mkdocs.yml`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/mkdocs.yml) y [`requirements-docs.txt`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/requirements-docs.txt), así como su integración con Dokka ([`docs/dokka-init.gradle`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/docs/dokka-init.gradle)).

## Ejecutar y previsualizar en local

=== "Linux y macOS"

    ```bash title="terminal"
    python3 -m venv venv
    source venv/bin/activate
    python -m pip install -r requirements-docs.txt # (1)!
    ./gradlew -I docs/dokka-init.gradle :app:dokkaGeneratePublicationHtml # (2)!
    mkdir -p docs/referencia/api-kotlin
    cp -R app/build/dokka/html/. docs/referencia/api-kotlin/
    mkdocs serve # (3)!
    ```

    1. Instala `mkdocs<2`, `mkdocs-material` y los plugins listados en `requirements-docs.txt`; la guía visual del sitio está en [`DESIGN.md`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/DESIGN.md).
    2. Genera la referencia HTML de Kotlin mediante el script de inicialización de Dokka sin alterar `app/build.gradle.kts`.
    3. Inicia el servidor local con recarga en vivo en `http://127.0.0.1:8000`.

=== "Windows"

    ```powershell title="terminal"
    python -m venv venv
    .\venv\Scripts\activate
    python -m pip install -r requirements-docs.txt # (1)!
    .\gradlew.bat -I docs/dokka-init.gradle :app:dokkaGeneratePublicationHtml # (2)!
    New-Item -ItemType Directory -Force -Path docs/referencia/api-kotlin
    Copy-Item -Path app/build/dokka/html/* -Destination docs/referencia/api-kotlin/ -Recurse -Force
    mkdocs serve # (3)!
    ```

    1. Instala las dependencias de MkDocs y Material en el entorno virtual.
    2. Ejecuta Dokka para generar la referencia HTML del código Kotlin.
    3. Levanta el servidor local de previsualización.

Para comprobar que la compilación del sitio no produce advertencias ni enlaces rotos:

```bash title="terminal"
mkdocs build --strict # (1)!
```

1. Falla si existen enlaces internos rotos, anclas inexistentes, páginas fuera del `nav:` o avisos de configuración (`strict: true` en `mkdocs.yml`). En un clon superficial añade `DOCS_GIT_DATES=false` para silenciar el aviso de fechas de revisión de git.

!!! tip "Carpeta generada por Dokka"
    El directorio `docs/referencia/api-kotlin/` se genera durante la compilación y está ignorado en [`docs/.gitignore`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/docs/.gitignore) para no versionar artefactos HTML derivados.

## Cómo está organizada la documentación

El sitio sigue el modelo [Diátaxis](https://diataxis.fr/): cada página responde a una sola necesidad.

| Pestaña | Tipo | Se escribe para… |
|---|---|---|
| Empezar | Tutorial | alguien que no conoce el proyecto y quiere verlo funcionar |
| Guías | Cómo hacer… | quien ya trabaja en el código y necesita completar una tarea concreta |
| Arquitectura y Funcionalidades | Explicación | quien quiere entender por qué y cómo está hecho |
| Referencia y Diseño | Consulta | quien busca un dato exacto (endpoint, permiso, token) |
| Calidad y entrega, Proyecto | Proceso | quien prueba, publica o decide |

Antes de añadir una página, elige su tipo: si mezcla pasos y explicación, divídela en dos y enlázalas.

## Páginas generadas y fuente única

Algunas páginas **no se editan en `docs/`**: [`scripts/docs/gen_pages.py`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/scripts/docs/gen_pages.py) las genera en cada compilación a partir de ficheros de la raíz.

| Fuente en la raíz | Página publicada |
|---|---|
| `DECISIONES.md` | [Registro de decisiones](../decisiones/index.md) y una página por decisión (`dec-NN`) |
| `PLAN-MEJORA.md` | [Roadmap](../roadmap.md) |
| `CHANGELOG.md` | [Registro de cambios](../changelog.md) |
| `CONTRIBUTING.md` | [Contribuir al código](contribuir.md) |

Dentro de esos ficheros, enlaza a páginas del sitio con la ruta del repositorio (`docs/guias/publicar-release.md`) y a otros ficheros de la raíz por su nombre (`DECISIONES.md`); el script los convierte en enlaces internos.

## Abreviaturas, redirecciones y pendientes

- **Abreviaturas:** se definen una sola vez en [`docs/includes/abbreviations.md`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/docs/includes/abbreviations.md) y se aplican a todas las páginas. No añadas líneas `*[X]: …` al final de cada página.
- **Mover o renombrar una página:** usa `git mv` y añade la URL antigua a `redirect_maps` en `mkdocs.yml`; una URL publicada no debe romperse.
- **Datos pendientes de confirmar:** no uses comentarios HTML ocultos. Escribe un bloque visible `!!! question "Pendiente de confirmar"` con el dato que falta y quién puede aportarlo.

## Criterios de edición

- Contrasta siempre rutas, comandos y propiedades con el código fuente y los workflows vigentes en [`.github/workflows/`](https://github.com/AmaniGrupo1/AmaniAndroid/tree/master/.github/workflows).
- Escribe en español conservando los términos técnicos de Android en inglés (`ViewModel`, `Composable`, `StateFlow`, `Room`, `DataStore`).
- Mantén un único `# H1` por página, diagramas Mermaid de hasta 15 nodos, fragmentos reales de código de hasta 15 líneas y un máximo de dos admoniciones de contenido (`note`, `tip`, `warning`) por página, sin contar el bloque «Pendiente de confirmar» ni los desplegables de la FAQ.
- La marca del sitio está en [`DESIGN.md`](https://github.com/AmaniGrupo1/AmaniAndroid/blob/master/DESIGN.md) y `docs/stylesheets/extra.css`: acento `#635A79` / `#CDC1E5`, Inter y JetBrains Mono. No sustituyas el logo de `docs/assets/logo.png` por un gráfico inventado.
- No publiques contraseñas, tokens JWT, datos personales, configuraciones reales de Firebase ni claves de firma.
- Registra cualquier dato que requiera validación externa con un bloque visible `!!! question "Pendiente de confirmar"` (ver arriba).

## Siguientes pasos

- Consulta [Mantener la documentación](../desarrollo/mantener-documentacion.md) para ver el mapa "si cambias X, actualiza Y" y la lista de comprobación previa a cada PR.
- Revisa la [Arquitectura](../arquitectura/index.md) y [registro de decisiones](../decisiones/index.md) para mantener el contexto técnico.
