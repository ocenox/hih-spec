//! Discount calculation.
//!
//! @hih intent: Discounts according to the framework agreement.

/// @hih intent: Upper limit in percent.
pub const MAX_PERCENT: u32 = 30;

/// @hih intent: Calculates discounts.
pub struct DiscountService {
    /// @hih invariant: 0 ≤ rate ≤ 30
    rate: u32,
}

impl DiscountService {
    /// @hih intent: Discount in cents.
    pub fn calculate(&self, cents: u64) -> u64 {
        cents * self.rate as u64 / 100
    }
}

/// @hih intent: Checks a rate.
pub(crate) fn valid_rate(rate: u32) -> bool {
    rate <= MAX_PERCENT
}
