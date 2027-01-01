-- @hih intent: Each tenant’s invoices.
CREATE TABLE billing.invoice (
    id bigint PRIMARY KEY
);

/* @hih intent: Open items. */
CREATE VIEW billing.open_items AS SELECT id FROM billing.invoice;

-- @hih intent: Each tenant’s daily close.
-- @hih adr: ADR-0011 Batch runs are idempotent
CREATE OR REPLACE FUNCTION billing.daily_close(d date) RETURNS void AS $$
BEGIN
    NULL;
END;
$$ LANGUAGE plpgsql;

-- @hih intent: Starts the daily close.
CREATE PROCEDURE billing.run_close() LANGUAGE sql AS $$ SELECT billing.daily_close(current_date) $$;
