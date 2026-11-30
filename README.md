# SistemaRural-NuevaVida — Centro de Salud Rural «Nueva Vida»

Aplicación de escritorio **100 % offline** en Python 3, Tkinter y SQLite para la gestión clínica, citas médicas, historias clínicas, bitácora de auditoría y reportes epidemiológicos anonimizados de establecimientos de salud rurales del Perú (**Curso: Lenguajes de Programación — UPN**).

## Integrantes del equipo
- **Kevin Jahir Uribe Yovera**
- **Erick Gerardo Márquez Zurita**
- **Steven Omar Perales Curitumay**
- **Miguel Francesco Guillen Torres**

## Arquitectura y Paradigmas Aplicados
- **Arquitectura en 3 capas:** `capa_presentacion/` (Tkinter por roles), `capa_negocio/` (reglas clínicas, seguridad y reportes) y `capa_datos/` (persistencia local SQLite).
- **Programación Orientada a Objetos (POO):** Jerarquía `Persona` → `Paciente`, `PersonalSalud` con encapsulamiento y control de excepciones (`ErrorNegocio`).
- **Patrones de Diseño:** `Singleton` en `BaseDatos` (conexión única segura) y `DAO` (`PacienteDAO`, `CitaDAO`).
- **Programación Funcional:** Procesamiento estadístico inmutable con `filter`, `map` y `reduce` para reportes semanales/mensuales anonimizados (Ley N.° 29733).
- **Seguridad y Auditoría:** Contraseñas cifradas con `PBKDF2-HMAC-SHA256` + sal aleatoria y registro automático en bitácora.

## Ejecución
1. **Iniciar aplicación gráfica:**
   ```bash
   python iniciar_sistema.py
   ```
2. **Ejecutar pruebas automatizadas (`unittest`):**
   ```bash
   python -m unittest pruebas/test_sistema.py
   ```

## Credenciales de prueba precargadas

| Usuario | Contraseña | Rol | Módulos habilitados |
| :--- | :--- | :--- | :--- |
| `admision1` | `Admision2026` | Admisión | Pacientes y Citas |
| `medico1` | `Medico2026` | Personal de salud | Pacientes, Citas y Atenciones |
| `admin1` | `Admin12345` | Administración | Todos + Gestión de Usuarios y Bitácora |
| `geresa1` | `Geresa2026` | GERESA Loreto | Reportes epidemiológicos anonimizados |
