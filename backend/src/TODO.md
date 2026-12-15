# TODO — Revisión del backend

X si falta probarla 

---

## 🔴 1. Crítico (seguridad y fallos que rompen cosas)

### Cálculo de deudas (no funciona)
pagado y nunca cuadra a 0.
- [X] Crear los `PaymentSplit` al crear un pago (ahora la tabla existe pero no se usa nunca).
- [X] En el mismo endpoint de crear un payment, devolver el valor de los payment.
- [ ] Rellenar `PaymentSplitOut` en `src/schema/payment_split_schema.py` (está vacío).
- [ ] Escribir los tests de `src/tests/test_debts.py` (está vacío).

### Fugas de permisos
- [ ] `GET /trip/{trip_id}/payment/{payment_id}`: comprobar que el pago pertenece a `trip_id` (`payment_crud.get_by_id`). Ahora un miembro de un viaje puede leer pagos de cualquier otro viaje.
- [ ] `payment_crud.check_creator`: usar el `trip_id` que recibe y comprobar que el pago es de ese viaje.
- [ ] `POST /api/trip-member`: cualquier usuario puede unirse a cualquier viaje con solo saber su id. Añadir invitación/código o que solo el creador pueda añadir miembros.

### Errores 500
- [ ] `src/routers/auth.py:81-82`: `user.username` / `user.id` → `user.user_name` / `user.user_id` (el endpoint `/api/auth/token` siempre falla).
- [ ] `login` y `user_crud.get_user`: si no llega ni `user_name` ni `email`, la variable queda sin asignar (`UnboundLocalError`). Validar en el schema `UserLogin` que venga al menos uno.
- [ ] `CreateUserRequest.password`: quitar `default=None` (hace la contraseña opcional y `get_hash_password(None)` rompe).
- [ ] Añadir `max_length=72` a las contraseñas (bcrypt 5 lanza `ValueError` con más de 72 bytes).
- [ ] `User.__repr__` (`src/entities/user.py:29`): usa `userId`/`userName` que no existen y además imprime el hash de la contraseña.
- [ ] `src/crud/user_crud.py:55`: `update.user_id` → `data.user_id`.
- [ ] `user_crud.create_user`: hacer `session.rollback()` en el `except` y relanzar si el `IntegrityError` no es de `email` ni `user_name` (ahora devuelve `None` en silencio).

---

## 🟠 2. Cambiar la implementación

### Dinero
- [ ] Corregir el comentario / la conversión de `src/services/debts.py` (dice "conversión a euros" y no convierte nada).

### Modelos SQLAlchemy
- [ ] Renombrar relaciones confusas: `Trip.trip` → `Trip.members`, `TripMember.trips` → `TripMember.trip`, `TripMember.member` → `TripMember.user`, etc.
los participantes y el pago se reparte a partes iguales.
- [ ] Valorar `date` en lugar de `datetime` para `Trip.start_date` / `end_date`.

### Autenticación / JWT
- [ ] `create_access_token`: usar `datetime.now(timezone.utc)` (con hora local el `exp` sale desplazado 1-2 h).
- [ ] Migrar de `python-jose` (sin mantenimiento) a `PyJWT`.
- [ ] Validar la configuración al arrancar (`pydantic-settings`) para que falle claro si falta `SECRET_KEY` o `ALGORITHM`.
- [ ] Al cambiar la contraseña, pedir la actual.

### Transacciones
- [ ] `trip_crud.create_trip`: un solo `commit` al final (ahora hace dos; si falla el segundo queda un viaje sin miembros).
- [ ] Crear pago + splits en la misma transacción.

### Datos del token, no del body
- [ ] Quitar `creator_id` de `TripCreate`; tomarlo del usuario autenticado.
- [ ] `PATCH` de trip: usar el `trip_id` de la URL y quitarlo de `TripUpdate`.
- [ ] Quitar `user_id` de `UserUpdate`.

### Respuestas y códigos HTTP
- [ ] Unificar la clave de error a `"detail"` en `src/routers/exceptions.py` (hay `"deatail"` y `"deatil"`).
- [ ] Usar 403 (no 401) para "no eres miembro / no eres el creador". 401 solo para "no autenticado".
- [ ] `DependencyError` → 409 en lugar de 422.
- [ ] `GET` de mis viajes: devolver `[]` con 200 en vez de lanzar `HaveNoTrips` (404). Eliminar esa excepción.
- [ ] `DELETE` → `204 No Content`.
- [ ] Rutas REST sin verbos:
  - `PATCH /api/trip/update/{id}` → `PATCH /api/trip/{id}`
  - `DELETE /api/trip/delete/{id}` → `DELETE /api/trip/{id}`
  - `GET /api/trip/me/all` → `GET /api/trip`
  - `DELETE /api/trip-member/delete/{trip_id}` → `DELETE /api/trip/{trip_id}/members/me`

### Validación
- [ ] `TripCreate.validate_dates`: lanzar `ValueError` en lugar de `TripDateCoherence` (Pydantic lo convierte en un 422 estándar).
- [ ] `trip_crud.check_date_coherence:69`: se lanza con `trip.start_date` (None) en vez de la fecha de la BD.
- [ ] `currency`: si viene `None` se guarda `NULL`, no `'EUR'`. Poner el default en el schema y validar código ISO de 3 letras.

### Duplicados y código muerto
- [ ] Unificar `get_trip_if_member` y `require_trip_member` (`src/routers/dependencies.py`) en una sola dependencia.
- [ ] Sustituir `GET /trip-member/{trip_id}/members/{user_id}` (solo te deja consultarte a ti mismo) por un listado de miembros.
- [ ] Quitar el `try/except HTTPException: raise` de `routers/user.py::create_user`.
- [ ] Quitar el `if not user` de `/token` (`get_user` ya lanza excepción).
- [ ] Erratas en `crud/exceptions.py`: `resouce` → `resource` (`EmailException`), `__int__` → `__init__` (`UserNameException`).
- [ ] `get_session`: crear la sesión fuera del `try` (si `LocalSession()` falla, `session` no existe en el `finally`).

---

## 🟡 3. Funcionalidades que faltan

- [ ] **Splits**: al crear un pago, indicar los participantes (reparto a partes iguales).
- [ ] **Saldos**: `GET /api/trip/{id}/balances`.
- [ ] **Liquidación**: `GET /api/trip/{id}/settlements` usando `services/debts.py`.
- [ ] **Invitaciones** a un viaje (código / enlace) o que el creador añada miembros.
- [ ] **Listar miembros** de un viaje: `GET /api/trip/{id}/members`.
- [ ] **Salir de un viaje**: definir regla (p. ej. no se puede salir con saldo ≠ 0) y qué pasa si sale el creador.
- [ ] **Borrar cuenta**: endpoint `DELETE /api/user/me` (`delete_user` existe en el CRUD pero no se usa).
- [ ] **Permisos del creador del viaje**: decidir si puede editar/borrar pagos de otros.
- [ ] **CORS**: añadir `CORSMiddleware` para el frontend.
- [ ] **Migraciones**: generar `alembic/versions` con `alembic revision --autogenerate` y quitar `createdb()` / `create_all` de `main.py`.
- [ ] `echo=True` del engine configurable por entorno.

---

## 🧹 4. Limpieza

- [ ] Quitar imports sin usar (`IntegrityError`, `HTTPException`, `entities.trip_member`, `TimeoutError`, `OperationalError` en `auth.py`, etc.).
- [ ] Sustituir los `from ... import *` por imports explícitos.
- [ ] Eliminar el `integrity_error_handler` comentado dentro de un string en `routers/exceptions.py`.
- [ ] `pyproject.toml`:
  - [ ] Mover `pytest` al grupo `dev`.
  - [ ] `testpaths = ["src/test"]` → `["src/tests"]`.
  - [ ] `dotenv` → `python-dotenv`.
  - [ ] Revisar `httpx2`: `TestClient` necesita `httpx`.
- [ ] Tests:
  - [ ] Crear y borrar la BD de test en cada ejecución (el `drop_all` está comentado y los tests dependen del estado anterior).
  - [ ] Sacar el nombre `morosin_test` a una variable de configuración (está repetido en `conftest.py` y `utils.py`).

---

## Orden sugerido

1. Bloque 🔴 completo (secretos → fugas de permisos → errores 500).
2. Dinero en céntimos + modelos corregidos + migración inicial de Alembic.
3. Splits → balances → settlements (núcleo de la app) con sus tests.
4. Invitaciones y listado de miembros.
5. Resto del bloque 🟠 y limpieza.
