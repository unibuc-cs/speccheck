# Requirements analysis: order

5 requirements analysed: 2 conflict(s) (1 doubtful), 1 gap(s), 0 ambiguity(ies), 1 scenario(s) to confirm.

## 1. Conflict: Backorder Conflict

Requirement R2 states that when an order is submitted and inventory is unavailable, the system must place the order on backorder. However, Requirement R3 explicitly forbids the system from placing any order on backorder. In the situation where an order is submitted without available inventory, these two requirements directly contradict each other, making it impossible to satisfy both simultaneously.

- **A) Keep as-is:** Keeping the requirements as written means the system will face a logical error whenever an order is placed without stock, as it is forced to both create and prohibit a backorder.
- **B) Change:** Remove Requirement R3 to allow the system to place orders on backorder when inventory is unavailable, or modify Requirement R2 to specify a different action such as rejecting the order.

*Proven:* Requirements R2, R3 cannot all be obeyed in this situation:
- FALSE: inventory_available (The inventory for the submitted order is available.)
- TRUE: order_submitted (An order has been submitted by a customer.)

## 2. Conflict (doubtful: the assumed facts say this situation cannot happen): Conflict between fulfillment and refund rules

The requirements state that the system must fulfill an order when it is submitted and inventory is available (R1), but it must not fulfill an order that is canceled and refunded (R5). This creates a contradiction if an order is both submitted with available inventory and simultaneously in a canceled-and-refunded state. However, this finding may be a false alarm because it is assumed that an order cannot be both available for fulfillment and canceled/refunded at the same time.

- **A) Keep as-is:** Keep the requirements as written, relying on the system to ensure that an order is never in a state where it is both submitted with available inventory and canceled/refunded.
- **B) Change:** Modify R1 to explicitly exclude orders that are in a canceled-and-refunded state, such as: "WHEN an order is submitted AND inventory is available AND the order is not canceled and refunded, THE Order System SHALL fulfill the order."

*Proven:* Requirements R1, R5 cannot all be obeyed in this situation:
- TRUE: inventory_available (The inventory for the submitted order is available.)
- TRUE: order_canceled_and_refunded (The order is in a state where it has been canceled and refunded.)
- TRUE: order_submitted (An order has been submitted by a customer.)
But these assumed facts say that this situation cannot happen, so the conflict may be a false alarm:
- F4: The conditions of R1 and R5 cannot both hold: An order cannot be both available for fulfillment and canceled/refunded at the same time.

## 3. Gap (no event happens): Undefined System Behavior

The requirements do not specify what the Order System must do when no order has been submitted, canceled, or refunded. This finding indicates a gap in the specification for the initial or idle state of the system. It may be a false alarm if the system is simply expected to wait for an event, as no action is triggered in this situation.

- **A) Keep as-is:** Keep the requirements as written, implying that the system performs no specific actions when no orders are submitted, canceled, or refunded.
- **B) Change:** Add a requirement stating that the Order System SHALL remain in an idle state and wait for an order submission or cancellation event when no orders are currently being processed.

*Proven:* No requirement says what the system must do in this situation:
- FALSE: order_canceled (An order has been canceled.)
- FALSE: order_canceled_and_refunded (The order is in a state where it has been canceled and refunded.)
- FALSE: order_submitted (An order has been submitted by a customer.)
No event happens in this situation, so this may only mean that the system waits.

## 4. Scenario, allowed: Fulfillment without submission

The requirements allow the system to fulfill an order even when no order has been submitted and inventory is unavailable. This defeats the purpose of R1, which ties fulfillment to a submitted order with available inventory, and creates a logical inconsistency where a non-existent order is processed.

- **A) Keep as-is:** Keep the requirements, allowing the system to fulfill orders without a submission event.
- **B) Change:** Add a requirement stating that the Order System SHALL NOT fulfill any order unless an order has been submitted.

*Proven:* The requirements allow this behaviour:
- FALSE: inventory_available (The inventory for the submitted order is available.)
- TRUE: order_fulfilled (The order system has fulfilled the order.)
- FALSE: order_submitted (An order has been submitted by a customer.)
Requirement R1 does not apply in it, and yet what R1 demands is the case.
