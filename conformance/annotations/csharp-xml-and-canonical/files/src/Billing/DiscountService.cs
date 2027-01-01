using System;

namespace Billing;

/// <summary>Calculates price reductions.</summary>
/// <hih key="intent">Calculates an order’s price reductions.</hih>
/// @hih domain: Sales/Discount
public sealed class DiscountService
{
    /// <hih key="intent">Current tier rate.</hih>
    public decimal Rate { get; private set; }

    /// <summary>Calculates the discount.</summary>
    /// <hih key="intent">Framework agreement customers get tiered discounts
    /// according to the contract, not according to the catalog.</hih>
    /// <hih key="adr">ADR-0007 Persistence only through the repository layer</hih>
    /// <param name="contract">Contract</param>
    [Obsolete("Only for old contracts")]
    public Money CalculateDiscount(Contract contract, Order order)
    {
        var s = @"/* @hih intent: not a comment */";
        return Money.Zero;
    }
}
