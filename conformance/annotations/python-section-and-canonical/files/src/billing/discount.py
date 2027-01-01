"""Discount calculation.

HIH:
    intent: Framework agreement customers’ discount rules.
"""


def calculate_discount(contract, order):
    """Calculates the discount for framework agreement customers.

    HIH:
        intent: Framework agreement customers get tiered discounts according to
            the contract, not according to the catalog.
        adr: ADR-0007 Persistence only through the repository layer
        invariant: Discount never > 30 %

    Args:
        contract: Framework agreement.
    """
    return 0


class DiscountService:
    def calculate(self, order):
        """Discount of an order.

        @hih adr: ADR-0007
        @hih hih: HIH-7k3f2q Tiered discount
        """
        return 0
