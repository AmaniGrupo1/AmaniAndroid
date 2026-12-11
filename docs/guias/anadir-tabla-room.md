# Añadir una tabla Room

Cómo añadir una tabla a la base local. Hoy existe **una sola base** (`AmaniDatabase`, versión 2), **una entidad** (`EntradaDiarioEntity`) y **una migración** (`MIGRATION_1_2`); esta guía extiende ese patrón.

!!! warning "Antes de tocar el esquema"
    La base no exporta esquemas (`exportSchema = false`, sin `room.schemaLocation`) y no hay tests de migración. Un error en la migración rompe la base de los usuarios actuales al actualizar la app, y no existe `fallbackToDestructiveMigration`: Room lanzaría una excepción al abrir la base.

## Pasos

1. **Entidad y DAO** en `data/local/<funcionalidad>/`. Sigue `EntradaDiarioEntity` y `DiarioEmocionalDao` (consultas reactivas con `Flow` y operaciones `suspend`).
2. **Registra la entidad** en `AmaniDatabase.kt`, sube la versión y añade el DAO:

    ```kotlin title="AmaniDatabase.kt"
    @Database(entities = [EntradaDiarioEntity::class, NuevaEntity::class], version = 3, exportSchema = false)
    abstract class AmaniDatabase : RoomDatabase() {
        abstract fun diarioEmocionalDao(): DiarioEmocionalDao
        abstract fun nuevaDao(): NuevaDao
    }
    ```

3. **Escribe la migración** en el `companion object`, con un `CREATE TABLE` que coincida **exactamente** con la entidad (nombres, tipos y nulabilidad):

    ```kotlin title="AmaniDatabase.kt"
    val MIGRATION_2_3 = object : Migration(2, 3) {
        override fun migrate(db: SupportSQLiteDatabase) {
            db.execSQL("CREATE TABLE IF NOT EXISTS nueva (id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL, nombre TEXT NOT NULL)")
        }
    }
    ```

4. **Regístrala** en `di/AppModule.kt` y provee el DAO:

    ```kotlin title="AppModule.kt"
    .addMigrations(AmaniDatabase.MIGRATION_1_2, AmaniDatabase.MIGRATION_2_3)
    single { get<AmaniDatabase>().nuevaDao() }
    ```

5. **Repositorio** que use el DAO y se registre como `single`, y un test con el DAO simulado.

## Convenciones del proyecto

- Los enumerados se guardan por nombre como `TEXT`, sin `@TypeConverter` (por eso `syncStatus` es `TEXT NOT NULL DEFAULT 'SYNCED'`).
- El borrado es lógico cuando hay sincronización con el servidor (`PENDING_DELETE`).
- La base se llama `amani_local.db` y se crea con `Room.databaseBuilder` en `AppModule`.

## Riesgos conocidos

- **Privacidad:** no hay columna de usuario y el cierre de sesión no vacía la base. Si la tabla nueva guarda datos personales, añade el identificador del usuario y limpia la tabla al salir.
- **Copias de seguridad:** `allowBackup="true"` y las reglas de copia no excluyen la base. Ver [Manifest y permisos](../referencia/manifest-y-permisos.md).

## Probar migraciones

Hoy no es posible sin cambios previos: habría que activar `exportSchema = true`, definir `room.schemaLocation` con KSP, añadir la dependencia `room-testing` y exponer los esquemas como `assets` de `androidTest`. Es una mejora pendiente del [roadmap](../roadmap.md).

## Siguientes pasos

- Estudia un caso real en [Diario emocional](../funcionalidades/diario-emocional.md).
- Sincroniza la tabla con el servidor siguiendo [Añadir un endpoint](anadir-endpoint.md).
