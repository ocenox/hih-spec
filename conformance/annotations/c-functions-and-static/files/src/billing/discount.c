#include "discount.h"

/** @hih intent: A discount’s upper limit in percent. */
#define MAX_PERCENT 30

/**
 * @hih intent: Calculates the discount in cents.
 * @hih invariant: Result never negative
 */
long calculate_discount(long cents, int percent)
{
    return cents * percent / 100;
}

/// @hih intent: Rounds to whole cents.
static long round_cents(double value)
{
    return (long)(value + 0.5);
}

// @hih intent: A customer’s data for billing.
struct customer {
    long id;
};
