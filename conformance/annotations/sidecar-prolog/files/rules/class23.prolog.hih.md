# class23.prolog

Free text is allowed and is not evaluated.

@hih intent: The tariff classification’s rule set.
@hih adr: ADR-0012 Declarative tariff rules

## Background

More free text.

```text
@hih intent: not a value, code block
```

## function: discount/3

@hih intent: Discount per customer group,
  tiered by revenue.
@hih invariant: Discount never > 30 %
