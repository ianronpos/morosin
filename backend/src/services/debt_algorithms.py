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

