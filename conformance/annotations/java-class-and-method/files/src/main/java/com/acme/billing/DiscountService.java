package com.acme.billing;

import java.math.BigDecimal;

/**
 * Calculates price reductions.
 *
 * @hih intent: Calculates an order’s price reductions.
 * @hih domain: Sales/Discount
 */
public final class DiscountService {

    /** @hih invariant: Maximum discount in percent, always ≤ 30 */
    public static final int MAX_PERCENT = 30;

    /** @hih intent: Current tier rate. */
    private BigDecimal rate;

    /**
     * @hih intent: Framework agreement customers get tiered discounts according to
     *      the contract, not according to the catalog.
     * @hih adr: ADR-0007 Persistence only through the repository layer
     *
     * @param contract Contract
     */
    @Override
    @Transactional(readOnly = true)
    public Money calculateDiscount(Contract contract, Order order) {
        String s = "/** @hih intent: not a comment */";
        return Money.zero();
    }

    /** @hih intent: Result of a discount calculation. */
    public record Result(Money amount) {}
}
