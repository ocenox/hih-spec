package billing

import "errors"

// MaxPercent is the upper limit.
//
// @hih intent: A discount’s upper limit in percent.
const MaxPercent = 30

// Service calculates discounts.
//
// @hih intent: Calculates the orders’ discounts.
type Service struct {
	rate int
}

// @hih intent: An order’s discount in cents.
// @hih invariant: Result never negative
func (s *Service) Calculate(cents int64) (int64, error) {
	if cents < 0 {
		return 0, errors.New("negative")
	}
	return cents * int64(s.rate) / 100, nil
}

// @hih intent: Checks the rate.
func validRate(r int) bool { return r >= 0 && r <= MaxPercent }
