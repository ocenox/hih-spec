import { InventoryApi } from './inventory-api';

/**
 * @hih intent: Checks an order’s availability before it is accepted.
 * @hih boundary: No direct access to the warehouse schema, only through InventoryApi.
 */
export function checkAvailability(order: Order): Availability {
  return InventoryApi.check(order);
}

export class StockService {
  /** @hih invariant: Stock never becomes negative */
  reserve(sku: string, qty: number): void {}
}
