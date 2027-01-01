#include <string>

namespace billing {

/// @hih intent: Calculates discounts.
class DiscountService {
public:
    /// @hih intent: An order’s discount.
    long calculate(long cents) const;

private:
    /// @hih invariant: 0 ≤ rate ≤ 30
    int rate_ = 0;
};

/**
 * @hih invariant: Result never negative
 */
long DiscountService::calculate(long cents) const
{
    return cents * rate_ / 100;
}

}  // namespace billing
