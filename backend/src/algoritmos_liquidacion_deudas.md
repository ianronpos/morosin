# Algoritmos para la liquidación mínima de deudas en TriCount

Documento técnico. Fecha: 6 de noviembre de 2026.

---

## 1. Introducción y notación

Un viaje tiene un conjunto de n personas. Cada persona i tiene un saldo b_i, expresado en céntimos, definido como:

    b_i = (total pagado por i) − (total que le corresponde pagar a i)

Un saldo positivo indica que le deben dinero. Un saldo negativo indica que debe dinero. La suma de todos los saldos es siempre 0.

Una transferencia es una terna (deudor, acreedor, cantidad) que indica que el deudor paga a un acreedor una cantidad positiva en céntimos.

El problema consiste en encontrar un conjunto de transferencias que deje todos los saldos en 0 y que tenga el menor número posible de elementos. Las personas con saldo 0 no participan y se excluyen antes de calcular nada.

La solución se compone de tres algoritmos:

1. Algoritmo 1. Liquidación de un grupo mediante greedy con heaps. Dado un grupo de personas cuyos saldos suman 0, genera transferencias entre ellas.
2. Algoritmo 2. Cálculo del número máximo de grupos de suma 0 mediante programación dinámica sobre subconjuntos. Determina cómo partir a las personas.
3. Algoritmo 3. Reconstrucción de la partición. Obtiene los grupos a partir de la tabla del algoritmo 2 y aplica el algoritmo 1 a cada uno.

---

## 2. Fundamento: reducción a particiones

**Teorema.** Sea g el máximo número de grupos en que se pueden partir las personas de modo que cada grupo tenga suma 0. El número mínimo de transferencias necesarias para liquidar el viaje es n − g.

**Demostración (cota inferior).** Considérese el grafo cuyos nodos son las personas y cuyas aristas son las transferencias de una solución. Cada componente conexa de este grafo tiene suma 0, porque todo el dinero se mueve dentro de la componente. Una componente con k nodos necesita al menos k − 1 aristas para estar conectada. Si hay c componentes, la solución tiene al menos n − c transferencias. Como las componentes forman una partición en grupos de suma 0, se cumple c ≤ g, y por tanto al menos n − g transferencias.

**Demostración (cota superior).** Sea una partición óptima en g grupos de suma 0. Cada grupo de k personas se liquida con k − 1 transferencias mediante el algoritmo 1, como se demuestra en la sección 3.4. El total es Σ(k_j − 1) = n − g.

Por tanto, el problema se reduce a calcular g y a liquidar cada grupo. El algoritmo 2 calcula g, y los algoritmos 1 y 3 construyen la solución.

---

## 3. Algoritmo 1: liquidación de un grupo mediante greedy

### 3.1 Idea

Dado un conjunto de personas cuyos saldos suman 0, se repite el siguiente procedimiento:

1. Seleccionar el acreedor con mayor saldo positivo y el deudor con mayor deuda.
2. Transferir del deudor al acreedor el mínimo entre lo que le deben al acreedor y lo que debe el deudor.
3. Actualizar ambos saldos. Al menos uno de los dos queda en 0 y se retira del conjunto activo.
4. Repetir hasta que no queden personas activas.

Para seleccionar eficientemente el máximo en cada paso se utilizan dos heaps (estructuras de datos de la biblioteca estándar `heapq`). Como `heapq` implementa un min-heap, los acreedores se almacenan con signo negativo.

### 3.2 Implementación

```python
import heapq


def settle_group(items):
    """
    Liquida un grupo de personas cuyos saldos suman 0.

    Parámetros:
        items: lista de tuplas (persona, saldo) en céntimos.

    Devuelve:
        lista de transferencias (deudor, acreedor, cantidad).
    """
    creditors = [(-b, p) for p, b in items if b > 0]
    debtors = [(b, p) for p, b in items if b < 0]
    heapq.heapify(creditors)
    heapq.heapify(debtors)

    transfers = []
    while creditors and debtors:
        neg_c, c = heapq.heappop(creditors)
        b_d, d = heapq.heappop(debtors)

        c_amt = -neg_c
        amount = min(c_amt, -b_d)
        transfers.append((d, c, amount))

        c_amt -= amount
        b_d += amount

        if c_amt > 0:
            heapq.heappush(creditors, (-c_amt, c))
        if b_d < 0:
            heapq.heappush(debtors, (b_d, d))

    return transfers
```

### 3.3 Explicación de la implementación

- Las líneas `creditors = [...]` y `debtors = [...]` separan a las personas según el signo de su saldo. Las personas con saldo 0 no entran en ninguna lista.
- Para los acreedores se guarda `-b`. Como `heapq` extrae el menor valor, el menor de `-b` corresponde al mayor saldo positivo.
- Para los deudores se guarda `b`, que ya es negativo. El menor valor corresponde a la deuda más grande en valor absoluto.
- En cada iteración se extraen el acreedor y el deudor con mayor magnitud. La cantidad transferida es `min(c_amt, -b_d)`, de modo que ninguno de los dos queda con un saldo que supere su valor inicial.
- Después de la transferencia, el saldo restante de cada persona se reinserta en su heap solo si no es 0. Así, una persona que ya está liquidada no vuelve a intervenir.
- El bucle termina cuando uno de los dos heaps queda vacío. Como la suma de los saldos es 0, ambos se vacían a la vez.

### 3.4 Análisis

**Complejidad.** Si el grupo tiene k personas, cada iteración retira al menos una persona del conjunto activo. Hay como máximo k − 1 iteraciones y cada una realiza operaciones de heap de coste O(log k). El coste total es O(k log k) en tiempo y O(k) en memoria.

**Número de transferencias.** Cada transferencia deja al menos una persona en 0. Como la suma es 0, la última transferencia deja a dos personas en 0 a la vez. Por tanto, el número de transferencias es como máximo k − 1.

**Corrección del caso óptimo dentro de un grupo.** El greedy alcanza exactamente k − 1 transferencias cuando el grupo no contiene un subconjunto propio no vacío de suma 0. En ese caso, cada transferencia deja a una sola persona en 0 hasta la última, que deja a dos. Si existiera un subconjunto propio de suma 0, el grafo de transferencias podría tener varias componentes, y el número de transferencias sería menor que k − 1 (esta situación la evita el algoritmo 2 al construir los grupos).

### 3.5 Traza paso a paso

Ejemplo: Ana tiene +20 €, Beatriz −5 € y Carlos −15 €. La traza usa euros por claridad. El código opera en céntimos.

Estado inicial:

- Heap de acreedores: [(−20, Ana)]
- Heap de deudores: [(−15, Carlos), (−5, Beatriz)]

El primer elemento de cada heap es el que se extrae en cada iteración.

| Iteración | Acreedor extraído | Deudor extraído | Cantidad | Transferencia | Saldo restante del acreedor | Saldo restante del deudor | Heaps después de la iteración |
|---|---|---|---|---|---|---|---|
| 1 | Ana (20) | Carlos (−15) | min(20, 15) = 15 | Carlos → Ana: 15 | 20 − 15 = 5 | −15 + 15 = 0 | Acreedores: [(−5, Ana)]. Deudores: [(−5, Beatriz)] |
| 2 | Ana (5) | Beatriz (−5) | min(5, 5) = 5 | Beatriz → Ana: 5 | 5 − 5 = 0 | −5 + 5 = 0 | Ambos heaps vacíos |

Resultado: 2 transferencias, igual a k − 1 = 3 − 1.

Comprobación de saldos finales: Ana: +20 − 15 − 5 = 0. Beatriz: −5 + 5 = 0. Carlos: −15 + 15 = 0.

---

## 4. Algoritmo 2: número máximo de grupos de suma 0

### 4.1 Idea

Cualquier partición de las personas en grupos de suma 0 puede representarse como una fila. Se colocan los grupos uno a continuación de otro. Al terminar cada grupo, la suma acumulada vuelve a 0. A esos puntos de la fila se les llama cortes.

Recíprocamente, dada una fila de personas, cada prefijo cuya suma es 0 define un corte. Por tanto, maximizar el número de grupos equivale a maximizar el número de prefijos de suma 0 de una fila.

Para cada subconjunto S de personas se define:

    f(S) = máximo número de prefijos de suma 0 que puede tener una ordenación de las personas de S

El valor buscado es f(conjunto completo) = g.

### 4.2 Recurrencia

    f(∅) = 0
    f(S) = máx sobre i ∈ S de [ f(S \ {i}) + (1 si suma(S) = 0, 0 en otro caso) ]

La justificación es la siguiente. Si la persona i ocupa la última posición de una ordenación de S, los prefijos de esa ordenación son los prefijos de una ordenación de S \ {i}, más el prefijo completo S. El prefijo completo cuenta como corte si su suma es 0.

La tabla se calcula de abajo arriba. Cada subconjunto se representa con una máscara de bits, de modo que quitar una persona produce una máscara numéricamente menor. Así, cuando se calcula f(S), los valores f(S \ {i}) ya están disponibles.

### 4.3 Operaciones con bits

Sea `mask = 0b10100`, es decir, las personas 2 y 4 si se numeran desde 0.

| Expresión | Resultado | Significado |
|---|---|---|
| `mask & -mask` | `0b00100` | Bit activo más bajo (persona 2) |
| `(low).bit_length() - 1` | 2 | Índice de la persona representada por `low` |
| `mask ^ low` | `0b10000` | Subconjunto sin la persona 2 |
| `1 << i` | máscara con solo el bit i activo | Máscara de la persona i |
| `1 << n` | 2^n | Número de subconjuntos posibles |
| `(1 << n) - 1` | máscara con n bits a 1 | Conjunto completo |

### 4.4 Implementación

```python
def max_zero_groups(amounts):
    """
    Calcula el número máximo de grupos de suma 0 en que se pueden partir
    las personas, y la información necesaria para reconstruir la partición.

    Parámetros:
        amounts: lista de enteros (céntimos), distintos de 0, que suman 0.

    Devuelve:
        best:   lista donde best[mask] = f(mask).
        choice: lista donde choice[mask] = índice de la persona que se coloca
                al final en la ordenación óptima de 'mask'.
    """
    n = len(amounts)
    full = 1 << n

    total = [0] * full
    for mask in range(1, full):
        low = mask & -mask
        total[mask] = total[mask ^ low] + amounts[low.bit_length() - 1]

    best = [0] * full
    choice = [-1] * full
    for mask in range(1, full):
        extra = 1 if total[mask] == 0 else 0
        m = mask
        while m:
            low = m & -m
            value = best[mask ^ low] + extra
            if choice[mask] == -1 or value > best[mask]:
                best[mask] = value
                choice[mask] = low.bit_length() - 1
            m ^= low

    return best, choice
```

### 4.5 Explicación de la implementación

- El primer bucle calcula `total[mask]`, la suma de los saldos del subconjunto. Se usa la relación `total[mask] = total[mask ^ low] + saldo de low`, de modo que cada suma se obtiene con una sola operación.
- El segundo bucle aplica la recurrencia. La variable `extra` vale 1 si el subconjunto completo suma 0, y 0 en otro caso.
- El bucle interno recorre cada persona de `mask`, la coloca al final y evalúa `best[mask ^ low] + extra`. Se conserva el valor máximo y la persona que lo produce.
- Como `best` se inicializa a 0 y `choice` a −1, la condición `choice[mask] == -1` garantiza que la primera persona evaluada siempre se registre.
- El resultado de la DP es `best[full - 1]`. El número mínimo de transferencias se obtiene como `n − best[full - 1]`.

### 4.6 Complejidad

- Tiempo: O(2^n · n). Cada una de las 2^n máscaras recorre sus bits, con un promedio de n/2 iteraciones.
- Memoria: O(2^n) para las listas `total`, `best` y `choice`.

Para n = 15 hay del orden de 250 000 iteraciones internas. Para n = 18, del orden de 2,4 millones. Esto es adecuado para grupos de viaje de 10 a 15 personas.

### 4.7 Traza

Ejemplo: cuatro personas, con importes en euros.

| Persona | Bit | Saldo |
|---|---|---|
| Ana | 0 (valor 1) | +30 |
| Beatriz | 1 (valor 2) | −30 |
| Carlos | 2 (valor 4) | +10 |
| Diego | 3 (valor 8) | −10 |

El conjunto completo es la máscara 15 (`1111`). La tabla siguiente muestra las máscaras relevantes para la decisión final. Las máscaras con suma 0 son las que pueden formar grupos.

| Máscara | Personas | Suma | best | choice | Justificación |
|---|---|---|---|---|---|
| 1 | Ana | 30 | 0 | Ana | Un único saldo no nulo no forma grupo |
| 2 | Beatriz | −30 | 0 | Beatriz | Ídem |
| 4 | Carlos | 10 | 0 | Carlos | Ídem |
| 8 | Diego | −10 | 0 | Diego | Ídem |
| 3 | Ana, Beatriz | 0 | 1 | Ana | Suma 0. Quitar Ana: best[2] + 1 = 1. Quitar Beatriz: best[1] + 1 = 1. Empate, se conserva Ana |
| 12 | Carlos, Diego | 0 | 1 | Carlos | Suma 0. Quitar Carlos: best[8] + 1 = 1. Quitar Diego: best[4] + 1 = 1. Empate, se conserva Carlos |
| 14 | Beatriz, Carlos, Diego | −30 | 1 | Beatriz | Quitar Beatriz: best[12] + 0 = 1. Quitar Carlos: best[10] + 0 = 0. Quitar Diego: best[6] + 0 = 0 |
| 13 | Ana, Carlos, Diego | 30 | 1 | Ana | Quitar Ana: best[12] + 0 = 1 |
| 11 | Ana, Beatriz, Diego | −10 | 1 | Diego | Quitar Diego: best[3] + 0 = 1 |
| 7 | Ana, Beatriz, Carlos | 10 | 1 | Carlos | Quitar Carlos: best[3] + 0 = 1 |
| 15 | Todas | 0 | 2 | Ana | Suma 0, extra = 1. Quitar Ana: best[14] + 1 = 2. Quitar Beatriz: best[13] + 1 = 2. Quitar Carlos: best[11] + 1 = 2. Quitar Diego: best[7] + 1 = 2. Empate, se conserva Ana por ser la primera evaluada |

Resultado: best[15] = 2, luego g = 2 y el número mínimo de transferencias es 4 − 2 = 2.

---

## 5. Algoritmo 3: reconstrucción de la solución

### 5.1 Idea

La DP solo informa del número de grupos. Para obtener las transferencias concretas se recupera la fila óptima a partir de `choice`, se cortan los grupos en los prefijos de suma 0 y se aplica el algoritmo 1 a cada grupo.

El proceso consta de cuatro pasos:

- Paso A. Recuperar el orden de la fila. `choice[full]` es la última persona de la fila. Se retira y se repite con el subconjunto restante. La lista obtenida está en orden inverso, por lo que se invierte.
- Paso B. Cortar la fila cada vez que la suma acumulada vale 0.
- Paso C. Liquidar cada grupo con el algoritmo 1.
- Paso D. Concatenar las transferencias de todos los grupos.

### 5.2 Implementación

```python
def settle_debts(amounts_by_person):
    """
    Calcula el conjunto mínimo de transferencias para liquidar un viaje.

    Parámetros:
        amounts_by_person: diccionario {persona: saldo en céntimos}.

    Devuelve:
        lista de transferencias (deudor, acreedor, cantidad) en céntimos.
    """
    people = [p for p, b in amounts_by_person.items() if b != 0]
    amounts = [amounts_by_person[p] for p in people]
    n = len(people)
    if n == 0:
        return []

    best, choice = max_zero_groups(amounts)
    full = (1 << n) - 1

    # Paso A: recuperar el orden de la fila
    removed = []
    mask = full
    while mask:
        i = choice[mask]
        removed.append(i)
        mask ^= 1 << i
    order = removed[::-1]

    # Paso B: cortar en prefijos de suma 0
    groups, current, acc = [], [], 0
    for i in order:
        current.append(i)
        acc += amounts[i]
        if acc == 0:
            groups.append(current)
            current = []

    # Paso C y D: liquidar cada grupo con el algoritmo 1
    transfers = []
    for group in groups:
        transfers += settle_group([(people[i], amounts[i]) for i in group])
    return transfers
```

### 5.3 Explicación de la implementación

- La lista `people` contiene solo las personas con saldo distinto de 0. Los índices de `amounts` coinciden con los de `people`, y las máscaras se construyen sobre esos índices.
- En el paso A, `mask ^= 1 << i` retira a la persona `i` del subconjunto. Como `choice[mask]` siempre es una persona presente en `mask`, la operación XOR la elimina correctamente.
- Como la lista `removed` se construye desde el final de la fila hacia el principio, se invierte para obtener el orden real.
- En el paso B, `acc` acumula los saldos del orden. Cada vez que `acc == 0`, se cierra un grupo. Como la suma total es 0, el último grupo siempre se cierra.
- En el paso C, cada grupo se liquida de forma independiente. Las transferencias dentro de un grupo no afectan a los demás.

### 5.4 Justificación de la optimalidad

Los grupos obtenidos en la fila óptima son maximales en el siguiente sentido: ningún grupo contiene un subconjunto propio no vacío de suma 0. Si lo contuviera, la reordenación de ese grupo colocando primero el subconjunto produciría un corte adicional, lo que contradiría la optimalidad de `best`.

Por tanto, cada grupo es irreducible y el algoritmo 1 realiza exactamente k − 1 transferencias en él (véase la sección 3.4). El total es Σ(k_j − 1) = n − g, que coincide con el mínimo según el teorema de la sección 2.

### 5.5 Complejidad

- Tiempo: O(2^n · n) para la DP, más O(n) para la reconstrucción y el corte, y O(k log k) por grupo para el algoritmo 1. El término dominante es el de la DP.
- Memoria: O(2^n).

### 5.6 Traza

Se utiliza el mismo ejemplo de la sección 4.7. Tras la DP, `best[15] = 2` y `choice` vale:

| Máscara | choice | Persona extraída |
|---|---|---|
| 15 | 0 | Ana |
| 14 | 1 | Beatriz |
| 12 | 2 | Carlos |
| 8 | 3 | Diego |

Paso A. La lista de personas extraídas es [Ana, Beatriz, Carlos, Diego]. Al invertirla, el orden de la fila es [Diego, Carlos, Beatriz, Ana].

Paso B. Recorrido de la fila:

| Posición | Persona | Saldo | Acumulado | Corte |
|---|---|---|---|---|
| 1 | Diego | −10 | −10 | No |
| 2 | Carlos | +10 | 0 | Sí. Grupo 1: [Diego, Carlos] |
| 3 | Beatriz | −30 | −30 | No |
| 4 | Ana | +30 | 0 | Sí. Grupo 2: [Beatriz, Ana] |

Paso C. Liquidación de cada grupo con el algoritmo 1:

- Grupo 1: Diego (−10) paga 10 € a Carlos (+10). Una transferencia.
- Grupo 2: Beatriz (−30) paga 30 € a Ana (+30). Una transferencia.

Paso D. Resultado final: dos transferencias, lo que coincide con el valor `n − g = 4 − 2`.

Comprobación de saldos: Ana: +30 − 30 = 0. Beatriz: −30 + 30 = 0. Carlos: +10 − 10 = 0. Diego: −10 + 10 = 0.

En céntimos, las transferencias son (Diego, Carlos, 1000) y (Beatriz, Ana, 3000).

---

## 6. Ejemplo completo integrado

Las cuatro personas del ejemplo tienen los saldos siguientes: Ana +30 €, Beatriz −30 €, Carlos +10 € y Diego −10 €.

1. Se calcula g mediante el algoritmo 2. Resultado: g = 2, con `best[15] = 2`.
2. Se reconstruye la fila óptima mediante el algoritmo 3. Resultado: [Diego, Carlos, Beatriz, Ana].
3. Se cortan los grupos: [Diego, Carlos] y [Beatriz, Ana].
4. Se liquida cada grupo mediante el algoritmo 1.
5. Resultado: Diego paga 10 € a Carlos y Beatriz paga 30 € a Ana.

Nota: el algoritmo 1 aplicado a las cuatro personas a la vez también habría producido dos transferencias en este caso. El algoritmo 2 garantiza el mínimo en cualquier caso, mientras que el greedy sobre el grupo completo no lo garantiza.

---

## 7. Integración en la función principal

### 7.1 Principio de diseño

La función principal, `calcula_deudas`, es un orquestador. No contiene lógica de algoritmos ni operaciones de bits. Sus responsabilidades son:

1. Obtener los saldos desde la base de datos.
2. Filtrar las personas con saldo 0.
3. Validar que los saldos suman 0.
4. Elegir la estrategia de cálculo según el número de personas.
5. Convertir el resultado a euros para la respuesta.

### 7.2 Orden de llamadas

```
calcula_deudas(db, trip_id)
  ├─ get_balances(db, trip_id)                 capa crud; devuelve {persona: céntimos}
  ├─ filtrado de saldos iguales a 0
  ├─ validación de suma igual a 0
  ├─ si n <= MAX_EXACT_PEOPLE:
  │     settle_debts(balances)                 solución exacta
  │       ├─ max_zero_groups(amounts)          algoritmo 2
  │       ├─ reconstrucción del orden          algoritmo 3, pasos A y B
  │       └─ settle_group(grupo)               algoritmo 1, por cada grupo
  ├─ si n > MAX_EXACT_PEOPLE:
  │     settle_group(list(balances.items()))   aproximación greedy
  └─ conversión de céntimos a euros
```

La función principal solo invoca directamente `get_balances`, `settle_debts` y, en la rama de respaldo, `settle_group`. `max_zero_groups` y la reconstrucción son detalles internos de `settle_debts` y no deben llamarse desde fuera.

### 7.3 Implementación de la función principal

```python
from decimal import Decimal

from sqlalchemy.orm import Session

from app.crud.payments import get_balances
from app.services.debt_algorithms import settle_debts, settle_group
from app.exceptions import InconsistentBalancesError

MAX_EXACT_PEOPLE = 18


def calcula_deudas(db: Session, trip_id: int) -> list[dict]:
    """
    Devuelve las transferencias necesarias para liquidar el viaje.
    """
    # 1) Saldos en céntimos desde la base de datos
    balances = get_balances(db, trip_id)

    # 2) Eliminar las personas con saldo 0
    balances = {user: cents for user, cents in balances.items() if cents != 0}
    if not balances:
        return []

    # 3) Validar la invariante de conservación del dinero
    if sum(balances.values()) != 0:
        raise InconsistentBalancesError(trip_id)

    # 4) Calcular transferencias en céntimos
    if len(balances) <= MAX_EXACT_PEOPLE:
        transfers = settle_debts(balances)
    else:
        transfers = settle_group(list(balances.items()))

    # 5) Conversión a euros para la respuesta
    return [
        {
            "from_user_id": debtor,
            "to_user_id": creditor,
            "amount": (Decimal(cents) / 100).quantize(Decimal("0.01")),
        }
        for debtor, creditor, cents in transfers
    ]
```

### 7.4 Justificación de cada paso

- Paso 1. `get_balances` es la única función que accede a la base de datos. Devuelve enteros en céntimos para evitar errores de coma flotante.
- Paso 2. Las personas con saldo 0 no participan en ninguna transferencia. Eliminarlas reduce n y el coste de la DP.
- Paso 3. La suma de los saldos debe ser 0. Si no lo es, hay datos inconsistentes, y no conviene calcular una solución sobre ellos. Se recomienda una excepción de dominio en lugar de `assert`, porque los `assert` pueden desactivarse con optimizaciones de Python.
- Paso 4. Se usa la solución exacta cuando n no supera el umbral. Por encima, la rama de respaldo produce una liquidación válida, en la que todos los saldos quedan en 0, pero que puede no ser mínima.
- Paso 5. La conversión a euros se realiza solo al final, de modo que el resto del cálculo opera siempre con enteros.

### 7.5 Verificación recomendada

Se recomiendan tres tipos de prueba:

1. Pruebas unitarias sobre `settle_debts` con casos conocidos, como los de este documento.
2. Propiedad invariante. Aplicar las transferencias al diccionario de saldos debe dejar todos los valores en 0.
3. Comparación frente a fuerza bruta para n pequeño. Para n ≤ 6, el número de transferencias de `settle_debts` debe coincidir con el mínimo obtenido por búsqueda exhaustiva, y `settle_group` debe producir un número mayor o igual en todos los casos.

---

## 8. Ejecución del servidor y consulta de documentación

### 8.1 Arranque del servidor

Desde la raíz del proyecto, y con las dependencias gestionadas por uv, el servidor se arranca con:

```bash
uv run uvicorn app.main:app --reload
```

Significado de cada elemento:

- `uv run` ejecuta el comando dentro del entorno virtual del proyecto, sin necesidad de activarlo manualmente.
- `uvicorn` es el servidor ASGI que ejecuta la aplicación FastAPI.
- `app.main:app` indica el módulo `app/main.py` y el objeto `app`, que es la instancia `FastAPI()`. Si el módulo tiene otro nombre en el proyecto, debe ajustarse esta referencia.
- `--reload` reinicia el servidor cuando detecta cambios en el código. Es útil durante el desarrollo, pero no debe usarse en producción.

Para que el servidor sea accesible desde otros dispositivos de la red, por ejemplo desde el portátil conectado a la Raspberry Pi mediante Tailscale, se añaden las opciones de host y puerto:

```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- `--host 0.0.0.0` hace que el servidor acepte conexiones externas. Por defecto uvicorn escucha solo en `127.0.0.1`, es decir, únicamente en la propia máquina.
- `--port 8000` es el puerto por defecto. Se indica de forma explícita para mayor claridad.

En la Raspberry Pi, sin recarga automática, el comando sería:

```bash
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Para comprobar que el servidor funciona, puede abrirse en el navegador la documentación interactiva generada por FastAPI en la dirección http://localhost:8000/docs. El endpoint de liquidación de deudas, definido en la sección 7, aparece en esa interfaz como `GET /trips/{trip_id}/settlements`.

### 8.2 Consulta de ayuda de las librerías instaladas

Los siguientes comandos funcionan sin conexión a internet, porque usan la información que ya está instalada en el entorno del proyecto.

Listar los paquetes instalados en el entorno:

```bash
uv pip list
```

Mostrar la versión y los metadatos de un paquete concreto:

```bash
uv pip show fastapi
```

Mostrar el árbol de dependencias del proyecto, según `pyproject.toml` y `uv.lock`:

```bash
uv tree
```

Consultar la documentación de un módulo, clase o función directamente desde la terminal. Los docstrings se incluyen con el paquete instalado:

```bash
uv run python -m pydoc sqlalchemy.orm.Session
uv run python -m pydoc heapq
```

Abrir un servidor local de documentación en el navegador, que incluye todos los módulos instalados:

```bash
uv run python -m pydoc -b
```

Consultar la ayuda desde el intérprete de Python. Se abre una sesión con `uv run python` y se ejecuta:

```python
import heapq
help(heapq.heapify)   # documentación de una función
dir(heapq)            # nombres disponibles en el módulo
```

Consultar las opciones de línea de comandos de una herramienta:

```bash
uv run uvicorn --help
uv run pytest --help
```

## 9. Referencias

- Documentación de heapq: https://docs.python.org/3/library/heapq.html
- Operadores bit a bit de Python: https://docs.python.org/3/reference/expressions.html#binary-bitwise-operations
- Documentación de decimal: https://docs.python.org/3/library/decimal.html
- Programación dinámica: https://en.wikipedia.org/wiki/Dynamic_programming
- Algoritmo greedy: https://en.wikipedia.org/wiki/Greedy_algorithm
- Problema de la partición: https://en.wikipedia.org/wiki/Partition_problem
- Heap: https://en.wikipedia.org/wiki/Heap_(data_structure)
- Documentación de FastAPI: https://fastapi.tiangolo.com
- Documentación de Uvicorn: https://www.uvicorn.org
- Documentación de uv: https://docs.astral.sh/uv/
- Documentación de SQLAlchemy 2.0: https://docs.sqlalchemy.org/en/20/
