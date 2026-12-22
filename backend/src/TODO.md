# TODO — Revisión del backend
X si falta probarla 

## 🔴 1. Crítico (seguridad y fallos que rompen cosas)

### Cálculo de deudas
- [x] Escribir los tests de `src/tests/test_debts.py`. Pasan todos: los saldos suman 0 y la liquidación es mínima. `calcula_deudas` devuelve céntimos.
---

## 🟠 2. Cambiar la implementación

### Respuestas y códigos HTTP
- [ ] Usar 403 (no 401) para "no eres miembro / no eres el creador". 401 solo para "no autenticado". Quedan: `routers/dependencies.py:36` (`get_trip_if_member`) y `routers/user.py:33` (`read_user`).
- [ ] Rutas REST sin verbos:
  - `PATCH /api/trip/update/{id}` → `PATCH /api/trip/{id}`
  - `DELETE /api/trip/delete/{id}` → `DELETE /api/trip/{id}`
  - `GET /api/trip/me/all` → `GET /api/trip`
  - `DELETE /api/trip-member/delete/{trip_id}` → `DELETE /api/trip/{trip_id}/members/me`

### Validación
- [ ] `TripCreate.validate_dates`: lanzar `ValueError` en lugar de `TripDateCoherence` (Pydantic lo convierte en un 422 estándar).
- [ ] `currency`: si viene `None` se guarda `NULL`, no `'EUR'`. Poner el default en el schema y validar código ISO de 3 letras.

### Duplicados y código muerto
- [ ] Unificar `get_trip_if_member` y `require_trip_member` (`src/routers/dependencies.py`) en una sola dependencia.
- [ ] Quitar `GET /trip-member/{trip_id}/members/{user_id}` (solo te deja consultarte a ti mismo). El listado ya existe en `GET /trip-member/{trip_id}/members`.
- [ ] Quitar el `try/except HTTPException: raise` de `routers/user.py::create_user`.
- [ ] Quitar el `if not user` de `/token` (`get_user` ya lanza excepción).
- [ ] Erratas en `crud/exceptions.py`: `resouce` → `resource` (`EmailException`), `__int__` → `__init__` (`UserNameException`).
- [ ] `get_session`: crear la sesión fuera del `try` (si `LocalSession()` falla, `session` no existe en el `finally`).

### Errores ocultos
- [ ] `value_error_handler` convierte cualquier `ValueError` en 422, también los fallos internos. Ejemplo real: `check_password` con los argumentos al revés lanzaba `ValueError: Invalid salt` y salía como 422 en vez de 500. Limitarlo a errores de validación.
- [ ] `user_crud.update_user`: si el `IntegrityError` no es de `email` ni de `user_name`, hace rollback y devuelve el usuario como si se hubiera guardado. Relanzar la excepción en ese caso.

---

## 🟡 3. Funcionalidades que faltan

- [ ] **Saldos**: `GET /api/trip/{id}/balances`.
- [ ] **Liquidación**: `GET /api/trip/{id}/settlements` usando `services/debts.py`.
- [ ] **Invitaciones** a un viaje (código / enlace) o que el creador añada miembros.
- [ ] **Listar miembros** de un viaje: ya existe como `GET /api/trip-member/{trip_id}/members`; falta moverlo a `GET /api/trip/{id}/members` (ver rutas REST).
- [ ] **Salir de un viaje**: definir regla (p. ej. no se puede salir con saldo ≠ 0) y qué pasa si sale el creador.
- [ ] **Borrar cuenta**: endpoint `DELETE /api/user/me` (`delete_user` existe en el CRUD pero no se usa).
- [ ] **Permisos del creador del viaje**: decidir si puede editar/borrar pagos de otros.
- [ ] **CORS**: añadir `CORSMiddleware` para el frontend.
- [x] **Migraciones**: generar `alembic/versions` con `alembic revision --autogenerate` y quitar `createdb()` / `create_all` de `main.py`. 
- [X] Entender que se ha hecho con las migraciones 
- [ ] `echo=True` del engine configurable por entorno.
---

## Orden sugerido

1. ~~Bloque 🔴 completo~~ (hecho).
2. ~~Dinero en céntimos + modelos corregidos + migración inicial de Alembic~~ (hecho).
3. Splits → balances → settlements (núcleo de la app) con sus tests.
4. Invitaciones y listado de miembros.
5. Resto del bloque 🟠 y limpieza.
