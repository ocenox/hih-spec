<?php

namespace Billing;

final class DiscountService
{
    /**
     * @hih intent: Framework agreement customers get tiered discounts according to the contract.
     * @hih hih: HIH-7k3f2q
     */
    public function calculateDiscount(Contract $contract, Order $order): Money
    {
        return Money::zero();
    }
}
