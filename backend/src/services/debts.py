from sqlalchemy.orm import Session
from crud.payment_crud import get_balances
from services.debt_algorithms import settle_debts, settle_group
from crud.exceptions import InconsistenceBalanceError

MAX_EXACT_PEOPLE = 18

def calcula_deudas(session: Session, trip_id: int) -> list[dict]:
    """
    Devuelve las transferencias necesarias para liquidar el viaje.
    """
    # 1) Saldos en céntimos desde la base de datos
    balances = get_balances(session, trip_id)

    # 2) Eliminar las personas con saldo 0
    balances = {user: cents for user, cents in balances.items() if cents != 0}
    if not balances:
        return []

    # 3) Validar la invariante de conservación del dinero
    if sum(balances.values()) != 0:
        raise InconsistenceBalanceError(trip_id)

    # 4) Calcular transferencias en céntimos
    if len(balances) <= MAX_EXACT_PEOPLE:
        transfers = settle_debts(balances)
    else:
        transfers = settle_group(list(balances.items()))

    # 5) Se devuelve en céntimos (entero), igual que se guardan y se reciben los pagos.
    #    El cliente lo formatea según la moneda del viaje.
    return [
        {
            "from_user_id": debtor,
            "to_user_id": creditor,
            "amount": cents,
        }
        for debtor, creditor, cents in transfers
    ]
