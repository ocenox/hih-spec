<?php

namespace Billing;

/**
 * @hih intent: Calculates an order’s price reductions.
 * @hih domain: Sales/Discount
 */
final class DiscountService
{
    /**
     * Calculates the discount for framework agreement customers.
     *
     * @hih intent: Framework agreement customers get tiered discounts according to
     *      the contract, not according to the catalog.
     * @hih domain: Sales/FrameworkAgreement
     * @hih adr: ADR-0007 Persistence only through the repository layer
     * @hih invariant: Discount never > 30 %, even with cumulative tiers
     * @hih hih: HIH-7k3f2q
     *
     * @param Contract $contract
     */
    public function calculateDiscount(Contract $contract, Order $order): Money
    {
        return Money::zero();
    }
}
