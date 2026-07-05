import pytest
from app.schemas.entities import RecordPurchaseEntities, CompleteSaleEntities
from app.validators.schema_validator import SchemaValidator


class TestSchemaValidator:
    """Tests for schema validation"""
    
    def test_validate_record_purchase_valid(self):
        """Test validation of valid record_purchase entities"""
        entities = {
            "product_name": "Maggi",
            "quantity": 20,
            "unit_price": 12.0,
            "supplier": "ABC Traders"
        }
        is_valid, errors = SchemaValidator.validate("record_purchase", entities)
        assert is_valid is True
        assert errors is None
    
    def test_validate_record_purchase_missing_required(self):
        """Test validation fails when required field is missing"""
        entities = {
            "product_name": "Maggi",
            "quantity": 20
            # missing unit_price
        }
        is_valid, errors = SchemaValidator.validate("record_purchase", entities)
        assert is_valid is False
        assert errors is not None
        assert "unit_price" in str(errors)
    
    def test_validate_record_purchase_invalid_quantity(self):
        """Test validation fails with invalid quantity"""
        entities = {
            "product_name": "Maggi",
            "quantity": -5,  # Negative quantity
            "unit_price": 12.0
        }
        is_valid, errors = SchemaValidator.validate("record_purchase", entities)
        assert is_valid is False
        assert errors is not None
    
    def test_validate_complete_sale_valid(self):
        """Test validation of valid complete_sale entities"""
        entities = {
            "product_name": "Maggi",
            "quantity": 5,
            "unit_price": 15.0,
            "customer": "John Retail"
        }
        is_valid, errors = SchemaValidator.validate("complete_sale", entities)
        assert is_valid is True
        assert errors is None
    
    def test_validate_complete_sale_missing_required(self):
        """Test validation fails when required field is missing"""
        entities = {
            "product_name": "Maggi"
            # missing quantity
        }
        is_valid, errors = SchemaValidator.validate("complete_sale", entities)
        assert is_valid is False
        assert errors is not None
    
    def test_get_required_fields_record_purchase(self):
        """Test getting required fields for record_purchase"""
        required, optional = SchemaValidator.get_required_fields("record_purchase")
        assert "product_name" in required
        assert "quantity" in required
        assert "unit_price" in required
        assert "supplier" in optional
        assert "expiry_date" in optional
    
    def test_validate_confidence_valid(self):
        """Test confidence validation with valid values"""
        is_valid, error = SchemaValidator.validate_confidence(0.85)
        assert is_valid is True
        assert error is None
    
    def test_validate_confidence_below_range(self):
        """Test confidence validation with value below range"""
        is_valid, error = SchemaValidator.validate_confidence(-0.1)
        assert is_valid is False
        assert error is not None
    
    def test_validate_confidence_below_threshold(self):
        """Test confidence validation below threshold"""
        is_valid, error = SchemaValidator.validate_confidence(0.5, threshold=0.6)
        assert is_valid is False
        assert "threshold" in error.lower()


class TestEntitySchemas:
    """Tests for entity schema definitions"""
    
    def test_record_purchase_entities_creation(self):
        """Test creating RecordPurchaseEntities"""
        entities = RecordPurchaseEntities(
            product_name="Maggi",
            quantity=20,
            unit_price=12.0,
            supplier="ABC Traders"
        )
        assert entities.product_name == "Maggi"
        assert entities.quantity == 20
        assert entities.unit_price == 12.0
    
    def test_complete_sale_entities_creation(self):
        """Test creating CompleteSaleEntities"""
        entities = CompleteSaleEntities(
            product_name="Maggi",
            quantity=5,
            customer="John"
        )
        assert entities.product_name == "Maggi"
        assert entities.quantity == 5
        assert entities.customer == "John"
        assert entities.unit_price is None
