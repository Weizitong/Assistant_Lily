import logging
from database.inventory import InventoryModel
from database.common.sql_client import sql_executor
from semantics.semantics_search import STRONG_RELATIONSHIP_THRESHOLD, WEAK_RELATIONSHIP_THRESHOLD, semantics_search

# Configure logging
logger = logging.getLogger(__name__)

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
    """READ: 根据语义搜索获取库存物品。返回 (List[InventoryModel], is_strong_relationship)"""
    if not item_name:
        raise ValueError("The item_name cannot be None or empty.")
    
    similar_items = semantics_search(item_name)
    if not similar_items:
        logger.warning(f"No similar items found for '{item_name}'")
        return ([], False)

    top_score = similar_items[0][1]
    is_strong_relationship = top_score > STRONG_RELATIONSHIP_THRESHOLD
    
    matched_names = [item[0] for item in similar_items]
    
    if is_strong_relationship:
        logger.info(f"Found {len(matched_names)} item(s) with strong match (Score: {top_score:.4f})")
    else:
        logger.warning(f"Found {len(matched_names)} item(s) with weak match (Score: {top_score:.4f})")

    sql = """
        SELECT item_name, category, quantity, unit, min_threshold, expiry_date, storage_location 
        FROM inventory 
        WHERE item_name = ANY(%s);
    """
    
    result = sql_executor(sql, (matched_names,))

    if result:
        inventory_list = [InventoryModel(*row) for row in result]
        name_to_rank = {name: i for i, name in enumerate(matched_names)}
        inventory_list.sort(key=lambda x: name_to_rank.get(x.item_name, 999))
        
        return (inventory_list, is_strong_relationship)
    
    logger.warning(f"Matched names {matched_names} exist in vector search but details not found in DB.")
    return ([], False)

def update_inventory_item(item_name, **kwargs):
    """
    UPDATE: Update inventory item fields.
    Allowed fields to update: category, quantity, unit, min_threshold, expiry_date, storage_location
    If item_name needs to be updated, please delete it and re-add it as a new item
    """
    allowed_fields = {'category', 'quantity', 'unit', 'min_threshold', 'expiry_date', 'storage_location'}
    update_fields = {k: v for k, v in kwargs.items() if k in allowed_fields}
    
    if not update_fields:
        logger.error("No valid fields to update")
        return False
    
    set_clause = ", ".join([f"{field} = %s" for field in update_fields.keys()])
    sql = f"UPDATE inventory SET {set_clause}, updated_at = CURRENT_TIMESTAMP WHERE item_name = %s;"
    params = list(update_fields.values()) + [item_name]
    affected_count = sql_executor(sql, params)
    return affected_count > 0

def delete_inventory_item(item_name):
    """DELETE: Remove an item from inventory by its name."""
    if not item_name:
        logger.error("item_name is required for deletion")
        return False

    sql = "DELETE FROM inventory WHERE item_name = %s;"
    params = (item_name,)

    affected_count = sql_executor(sql, params)
    if affected_count > 0:
        logger.info(f"Item '{item_name}' deleted successfully.")
        return True
    else:
        logger.warning(f"No item found with name '{item_name}', nothing deleted.")
        return False
