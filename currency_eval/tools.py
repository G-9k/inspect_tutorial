"""Domain tools of the currency agent (exercise 01).

Ported from original_currency_experiment/agents.py:46-93. The databases and the
returned dicts are identical to the original. Two differences are forced by Inspect:
  - Tools return a string, so the dict is serialized with json.dumps().
  - Inspect requires a description for every parameter (ADK sends none).
"""

import json

from inspect_ai.tool import Tool, tool

FEE_DATABASE = {
    "platinum credit card": 0.02,
    "gold debit card": 0.035,
    "bank transfer": 0.01,
}

RATE_DATABASE = {
    "usd": {
        "eur": 0.93,
        "jpy": 157.50,
        "inr": 83.58,
    }
}


# Exercise 01a
@tool
def get_fee_for_payment_method() -> Tool:
    async def execute(method: str) -> str:
        """Return the transaction fee percentage for a payment method.

        Simulates an internal fee database lookup.
        Returns {"status": "success", "fee_percentage": <float>}
             or {"status": "error", "error_message": <str>}.

        Args:
            method: The payment method.
        """
        # TODO: buscá `method` en FEE_DATABASE sin distinguir mayúsculas y devolvé,
        # serializado con json.dumps(), este dict (el mismo que devuelve el agente original):
        #   éxito: {"status": "success", "fee_percentage": <float>}
        #   error: {"status": "error", "error_message": "Payment method '<method>' not found"}
        raise NotImplementedError("Ejercicio 01a: falta completar get_fee_for_payment_method()")

    return execute


# Exercise 01b
@tool
def get_exchange_rate() -> Tool:
    async def execute(base_currency: str, target_currency: str) -> str:
        """TODO (ejercicio 01b): reemplazá este docstring.

        Args:
            base_currency: TODO
            target_currency: TODO
        """
        # TODO 1: reemplazá el docstring de arriba, que es de relleno, por uno con el mismo formato que el
        #         de get_fee_for_payment_method. La descripción (todo lo que va antes de Args:) tiene que
        #         ser exactamente esta, que es la que Google ADK le manda a Gemini en el experimento:
        #
        #             Return the exchange rate between two currencies (ISO 4217 codes).
        #
        #             Returns {"status": "success", "rate": <float>}
        #                  or {"status": "error", "error_message": <str>}.
        #
        #         En Args:, una línea por parámetro (Inspect la exige; el texto lo elegís vos).
        # TODO 2: buscá la tasa en RATE_DATABASE (sin distinguir mayúsculas) y devolvé con json.dumps():
        #   éxito: {"status": "success", "rate": <float>}
        #   error: {"status": "error", "error_message": "Unsupported currency pair: <BASE>/<TARGET>"}
        #          (BASE y TARGET tal como llegaron, sin pasar a minúsculas)
        raise NotImplementedError("Ejercicio 01b: falta completar get_exchange_rate()")

    return execute
