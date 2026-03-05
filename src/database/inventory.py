class InventoryModel:
    """
    Inventory item model representing household items in the inventory system.
    
    Attributes:
        item_name: Name of the item (e.g., 'tangelo', 'green pepper')
        category: Category of item - vegetables, fruits, meat/eggs/dairy, seasonings
        quantity: Current quantity stored (using Decimal to handle fractional units like 0.5 bottles of soy sauce)
        unit: Unit of measurement (pieces, bottles, kg, packages)
        min_threshold: Minimum inventory alert threshold (when quantity falls below this, Gemini recommends purchasing)
        expiry_date: Expiry date or best before date
        storage_location: Storage location (refrigerator, freezer, storage cabinet)
    """
    def __init__(self, item_name, category, quantity, unit, min_threshold=1, expiry_date=None, storage_location=None):
        self.item_name = item_name
        self.category = category
        self.quantity = quantity
        self.unit = unit
        self.min_threshold = min_threshold
        self.expiry_date = expiry_date
        self.storage_location = storage_location

    def to_tuple(self):
        """Convert the inventory item to a tuple for database insertion."""
        return (self.item_name, self.category, self.quantity, self.unit, self.min_threshold, self.expiry_date, self.storage_location)

