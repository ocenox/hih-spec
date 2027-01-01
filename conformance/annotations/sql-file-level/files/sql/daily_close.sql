-- @hih intent: Each tenant’s daily close.
-- @hih adr: ADR-0011 Batch runs are idempotent

CREATE PROCEDURE daily_close() AS $$
BEGIN
  -- daily close
END;
$$ LANGUAGE plpgsql;
