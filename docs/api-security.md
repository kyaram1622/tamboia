# Seguridad de cuentas de la API

Las cuentas de la API son independientes de la autenticación de demostración de Streamlit.

## Crear la cuenta administradora inicial

Configura `API_ADMIN_USERNAME` y `API_ADMIN_PASSWORD` antes del primer arranque. La contraseña inicial debe tener al menos 12 caracteres. El proceso de inicio crea el administrador únicamente si el nombre de usuario todavía no existe.

Cambiar esas variables después de crear la cuenta no modifica la contraseña almacenada. Esta decisión evita que un cambio accidental de configuración reemplace credenciales sin una acción autenticada.

## Cambiar una contraseña

1. Inicia sesión en `POST /api/v1/auth/login`.
2. Envía el JWT como `Authorization: Bearer <token>`.
3. Llama a `POST /api/v1/auth/change-password` con el siguiente cuerpo:

```json
{
  "current_password": "contraseña_actual",
  "new_password": "nueva_contraseña_de_12_caracteres"
}
```

La API verifica la contraseña actual, almacena un hash Argon2 y aumenta la versión de credenciales del usuario. Los JWT emitidos antes del cambio dejan de ser válidos y es necesario iniciar sesión otra vez.

La nueva contraseña debe tener entre 12 y 128 caracteres. No se permite reutilizar exactamente la contraseña actual.

## Recuperación administrativa

Este flujo permite cambiar la contraseña cuando el usuario todavía puede autenticarse. No implementa recuperación por correo ni un mecanismo de restablecimiento sin contraseña actual. Si se pierde el acceso a la cuenta administradora, debe realizarse un procedimiento de recuperación controlado directamente sobre la base de datos, con acceso autorizado y respaldo previo; no se debe exponer una ruta pública que permita cambiar contraseñas sin autenticación.
