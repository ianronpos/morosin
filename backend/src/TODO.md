# TODO — Revisión del backend

X si falta probarla 

---

## 🔴 1. Crítico (seguridad y fallos que rompen cosas)

### Cálculo de deudas (no funciona)
pagado y nunca cuadra a 0.
- [x] Escribir los tests de `src/tests/test_debts.py`. Pasan todos: los saldos suman 0 y la liquidación es mínima. `calcula_deudas` devuelve céntimos.


---

## 🟠 2. Cambiar la implementación

### Modelos SQLAlchemy
- [ ] Renombrar relaciones confusas: `Trip.trip` → `Trip.members`, `TripMember.trips` → `TripMember.trip`, `TripMember.member` → `TripMember.user`, etc.
los participantes y el pago se reparte a partes iguales.
- [ ] Valorar `date` en lugar de `datetime` para `Trip.start_date` / `end_date`.

### Autenticación / JWT
- [ ] `create_access_token`: usar `datetime.now(timezone.utc)` (con hora local el `exp` sale desplazado: en CET el token dura 90 min en vez de 30, y al oeste de UTC caduca al instante).
- [ ] Migrar de `python-jose` (sin mantenimiento) a `PyJWT`.
- [ ] Validar la configuración al arrancar (`pydantic-settings`) para que falle claro si falta `SECRET_KEY` o `ALGORITHM`.
- [ ] Al cambiar la contraseña, pedir la actual.

### Transacciones
- [ ] `trip_crud.create_trip`: un solo `commit` al final (ahora hace dos; si falla el segundo queda un viaje sin miembros).

### Datos del token, no del body
- [ ] Quitar `creator_id` de `TripCreate`; tomarlo del usuario autenticado.
- [ ] `PATCH` de trip: usar el `trip_id` de la URL y quitarlo de `TripUpdate`.
- [ ] Quitar `user_id` de `UserUpdate`.

### Respuestas y códigos HTTP
- [ ] Usar 403 (no 401) para "no eres miembro / no eres el creador". 401 solo para "no autenticado".
- [ ] `DependencyError` → 409 en lugar de 422.
- [ ] `GET` de mis viajes: devolver `[]` con 200 en vez de lanzar `HaveNoTrips` (404). Eliminar esa excepción.
- [ ] `DELETE` → `204 No Content` (ya lo hace el de participantes de un pago; faltan el resto).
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

## Orden sugerido

1. Bloque 🔴 completo (secretos → fugas de permisos → errores 500).
2. Dinero en céntimos + modelos corregidos + migración inicial de Alembic.
3. Splits → balances → settlements (núcleo de la app) con sus tests.
4. Invitaciones y listado de miembros.
5. Resto del bloque 🟠 y limpieza.
