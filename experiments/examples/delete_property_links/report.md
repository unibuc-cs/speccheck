# Requirements analysis: delete_property_links

5 requirements analysed: 1 conflict(s), 2 gap(s), 1 ambiguity(ies).

## 1. Ambiguity

*Proven:* Requirement D4 has no single clear meaning (independent translations split 5/3).
Reading 1: The platform must implement soft deletion by ensuring that when a property deletion is completed, the property record remains present in the database and is not visible in the user interface. [in logic: property_deleted => (and property_record_retained_in_db property_hidden_from_ui)]
Reading 2: The system must retain property records in the database and hide them from the user interface to implement soft deletion for audit purposes. [in logic: true => (and property_record_retained_in_db property_hidden_from_ui)]
The readings differ in this situation:
- FALSE: property_deleted (The deletion process for the Property has been completed)
- FALSE: property_hidden_from_ui (The Property is not visible in the user interface)
- FALSE: property_record_retained_in_db (The Property record remains present in the database)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 2. Conflict (if the assumed facts hold)

*Proven:* Requirements D2, D4 cannot all be obeyed in this situation:
- TRUE: deletion_confirmed (A Property Owner has confirmed the deletion)
- TRUE: property_deleted (The deletion process for the Property has been completed)
This depends on assumptions that are not stated in the requirements:
- F1: What D2 demands, in the terms of the other requirements: When a property owner confirms the deletion of a property, the platform must remove the property record from the database.

## 3. Gap

*Proven:* No requirement says what the system must do in this situation:
- FALSE: deletion_attempted (A Property Owner has attempted to delete a Property)
- FALSE: deletion_confirmed (A Property Owner has confirmed the deletion)
- FALSE: deletion_initiated (A Property Owner has initiated the property deletion process)
- FALSE: property_deleted (The deletion process for the Property has been completed)

## 4. Gap

*Proven:* No requirement says what the system must do in this situation:
- FALSE: deletion_confirmed (A Property Owner has confirmed the deletion)
- FALSE: deletion_initiated (A Property Owner has initiated the property deletion process)
- TRUE: property_belongs_to_user (The Property being deleted belongs to the User Account of the Property Owner)
- FALSE: property_deleted (The deletion process for the Property has been completed)
