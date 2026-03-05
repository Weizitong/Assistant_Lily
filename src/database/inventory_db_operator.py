from database.inventory import InventoryModel
from database.common.sql_client import sql_executor

# ============ CRUD Operations ============

# Add an item into the inventory database:
# If this item already exists, then the quantity will be cumulative added.
def add_inventory_item(inventory_item: InventoryModel):
    """INSERT: Add a new item to inventory."""
    sql = """
        INSERT INTO inventory (item_name, category, quantity, unit, min_threshold, expiry_date, storage_location)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING id;
    """

    current_item = get_inventory_items_by_name(inventory_item.item_name)
    if current_item:
        return False
    else:
        sql_executor(sql, inventory_item.to_tuple())

def get_inventory_items_by_name(item_name):
    """READ: Retrieve inventory items. If item_name is provided, get specific item; otherwise get all."""
    if not item_name:
        raise ValueError("The item_name cannot be None or empty.")
    
    sql = "SELECT item_name, category, quantity, unit, min_threshold, expiry_date, storage_location FROM inventory WHERE item_name = %s;"
    params = (item_name,)

    result = sql_executor(sql, params)
    if result:
        assert len(result) == 1, f"Expected exactly one item for name '{item_name}', but got {len(result)}"
        return InventoryModel(*result[0])
    else:
        print(f"⚠️ No item found with name '{item_name}'")
        return None

def update_inventory_item(item_name, **kwargs):
    """
    UPDATE: Update inventory item fields.
    Allowed fields to update: category, quantity, unit, min_threshold, expiry_date, storage_location
    If item_name needs to be updated, please delete it and re-add it as a new item
    """
    allowed_fields = {'category', 'quantity', 'unit', 'min_threshold', 'expiry_date', 'storage_location'}
    update_fields = {k: v for k, v in kwargs.items() if k in allowed_fields}
    
    if not update_fields:
        print("❌ No valid fields to update")
        return False
    
    set_clause = ", ".join([f"{field} = %s" for field in update_fields.keys()])
    sql = f"UPDATE inventory SET {set_clause}, updated_at = CURRENT_TIMESTAMP WHERE item_name = %s;"
    params = list(update_fields.values()) + [item_name]
    affected_count = sql_executor(sql, params)
    return affected_count > 0

def delete_inventory_item(item_name):
    """DELETE: Remove an item from inventory by its name."""
    if not item_name:
        print("❌ item_name is required for deletion")
        return False

    sql = "DELETE FROM inventory WHERE item_name = %s;"
    params = (item_name,)

    affected_count = sql_executor(sql, params)
    if affected_count > 0:
        print(f"✅ Item '{item_name}' deleted successfully.")
        return True
    else:
        print(f"⚠️ No item found with name '{item_name}', nothing deleted.")
        return False
