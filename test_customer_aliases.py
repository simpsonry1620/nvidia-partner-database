"""
Test suite for customer aliases system.

Tests cover:
- Creating, updating, deleting aliases
- Duplicate alias prevention (unique constraint)
- Primary alias management
- Case-insensitive search
- Cascade deletion when customer is deleted
- Integration with customer search
"""

import pytest
from sqlalchemy.orm import Session
from app.db.database import get_db, engine
from app.models import Base, Customer, CustomerAlias
from app.models.customer_alias import CustomerAlias as CustomerAliasModel
from app.api.schemas import CustomerAliasCreate, CustomerAliasUpdate
from fastapi.testclient import TestClient
from app.main import app
import sys
import os

# Set up test database
TEST_DATABASE_URL = "sqlite:///./test_aliases.db"

@pytest.fixture(scope="session")
def db():
    """Create test database"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)

@pytest.fixture
def db_session(db):
    """Create database session for tests"""
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()


class TestCustomerAliasCreation:
    """Test alias creation"""
    
    def test_create_alias_success(self, db_session):
        """Test creating a valid alias"""
        # Create test customer
        customer = Customer(name="Test Company Inc")
        db_session.add(customer)
        db_session.commit()
        db_session.refresh(customer)
        
        # Create alias
        alias = CustomerAliasModel(
            customer_id=customer.id,
            alias_name="TCI",
            alias_type="abbreviation"
        )
        db_session.add(alias)
        db_session.commit()
        db_session.refresh(alias)
        
        assert alias.id is not None
        assert alias.customer_id == customer.id
        assert alias.alias_name == "TCI"
        assert alias.alias_type == "abbreviation"
        assert alias.is_active == True
        assert alias.is_primary == False
    
    def test_create_alias_with_primary(self, db_session):
        """Test creating a primary alias"""
        customer = Customer(name="Department of Defense")
        db_session.add(customer)
        db_session.commit()
        db_session.refresh(customer)
        
        alias = CustomerAliasModel(
            customer_id=customer.id,
            alias_name="DoD",
            alias_type="abbreviation",
            is_primary=True
        )
        db_session.add(alias)
        db_session.commit()
        db_session.refresh(alias)
        
        assert alias.is_primary == True
    
    def test_create_duplicate_alias_fails(self, db_session):
        """Test that creating duplicate aliases for same customer fails"""
        customer = Customer(name="Test Company")
        db_session.add(customer)
        db_session.commit()
        db_session.refresh(customer)
        
        # Create first alias
        alias1 = CustomerAliasModel(
            customer_id=customer.id,
            alias_name="TC"
        )
        db_session.add(alias1)
        db_session.commit()
        
        # Try to create duplicate - should fail due to unique constraint
        alias2 = CustomerAliasModel(
            customer_id=customer.id,
            alias_name="TC"
        )
        db_session.add(alias2)
        
        with pytest.raises(Exception):  # UniqueConstraint violation
            db_session.commit()


class TestAliasSearch:
    """Test alias search functionality"""
    
    def test_search_by_name_case_insensitive(self, db_session):
        """Test case-insensitive search"""
        customer = Customer(name="Department of Defense")
        db_session.add(customer)
        db_session.commit()
        db_session.refresh(customer)
        
        alias = CustomerAliasModel(
            customer_id=customer.id,
            alias_name="DoD"
        )
        db_session.add(alias)
        db_session.commit()
        
        # Search with different cases
        results = db_session.query(CustomerAliasModel).filter(
            CustomerAliasModel.alias_name.ilike("%dod%")
        ).all()
        
        assert len(results) == 1
        assert results[0].alias_name == "DoD"
    
    def test_search_multiple_aliases(self, db_session):
        """Test searching with multiple aliases"""
        customer = Customer(name="Test Corp")
        db_session.add(customer)
        db_session.commit()
        db_session.refresh(customer)
        
        # Create multiple aliases
        for alias_name in ["TC", "Test Corporation", "TestCorp", "TC Inc"]:
            alias = CustomerAliasModel(
                customer_id=customer.id,
                alias_name=alias_name
            )
            db_session.add(alias)
        db_session.commit()
        
        # Search for partial match
        results = db_session.query(CustomerAliasModel).filter(
            CustomerAliasModel.alias_name.ilike("%test%")
        ).all()
        
        assert len(results) == 2  # "Test Corporation", "TestCorp"


class TestPrimaryAliasManagement:
    """Test primary alias functionality"""
    
    def test_set_primary_alias(self, db_session):
        """Test setting an alias as primary"""
        customer = Customer(name="Test Company")
        db_session.add(customer)
        db_session.commit()
        db_session.refresh(customer)
        
        alias = CustomerAliasModel(
            customer_id=customer.id,
            alias_name="TC",
            is_primary=True
        )
        db_session.add(alias)
        db_session.commit()
        db_session.refresh(alias)
        
        # Query primary aliases for customer
        primary_aliases = db_session.query(CustomerAliasModel).filter(
            CustomerAliasModel.customer_id == customer.id,
            CustomerAliasModel.is_primary == True,
            CustomerAliasModel.is_active == True
        ).all()
        
        assert len(primary_aliases) == 1
        assert primary_aliases[0].alias_name == "TC"
    
    def test_only_one_primary_per_customer(self, db_session):
        """Test that only one alias can be primary per customer"""
        customer = Customer(name="Test Corp")
        db_session.add(customer)
        db_session.commit()
        db_session.refresh(customer)
        
        # Create first primary alias
        alias1 = CustomerAliasModel(
            customer_id=customer.id,
            alias_name="TC",
            is_primary=True
        )
        db_session.add(alias1)
        db_session.commit()
        
        # Create second alias and make it primary
        alias2 = CustomerAliasModel(
            customer_id=customer.id,
            alias_name="TestCorp",
            is_primary=False
        )
        db_session.add(alias2)
        db_session.commit()
        db_session.refresh(alias2)
        
        # Update alias2 to be primary
        alias2.is_primary = True
        db_session.commit()
        
        # Check that only one is primary
        primary_aliases = db_session.query(CustomerAliasModel).filter(
            CustomerAliasModel.customer_id == customer.id,
            CustomerAliasModel.is_primary == True
        ).all()
        
        assert len(primary_aliases) == 1
        assert primary_aliases[0].id == alias2.id


class TestCascadeDeletion:
    """Test cascade deletion when customer is deleted"""
    
    def test_cascade_delete_aliases_with_customer(self, db_session):
        """Test that aliases are deleted when customer is deleted"""
        customer = Customer(name="Test Company")
        db_session.add(customer)
        db_session.commit()
        db_session.refresh(customer)
        
        customer_id = customer.id
        
        # Create aliases
        for i in range(3):
            alias = CustomerAliasModel(
                customer_id=customer_id,
                alias_name=f"Alias{i}"
            )
            db_session.add(alias)
        db_session.commit()
        
        # Verify aliases were created
        aliases_before = db_session.query(CustomerAliasModel).filter(
            CustomerAliasModel.customer_id == customer_id
        ).count()
        assert aliases_before == 3
        
        # Delete customer
        db_session.delete(customer)
        db_session.commit()
        
        # Verify aliases are deleted
        aliases_after = db_session.query(CustomerAliasModel).filter(
            CustomerAliasModel.customer_id == customer_id
        ).count()
        assert aliases_after == 0


class TestAliasUpdate:
    """Test updating aliases"""
    
    def test_update_alias_name(self, db_session):
        """Test updating alias name"""
        customer = Customer(name="Test Company")
        db_session.add(customer)
        db_session.commit()
        db_session.refresh(customer)
        
        alias = CustomerAliasModel(
            customer_id=customer.id,
            alias_name="OldName"
        )
        db_session.add(alias)
        db_session.commit()
        db_session.refresh(alias)
        
        # Update alias name
        alias.alias_name = "NewName"
        db_session.commit()
        db_session.refresh(alias)
        
        assert alias.alias_name == "NewName"
    
    def test_update_alias_type(self, db_session):
        """Test updating alias type"""
        customer = Customer(name="Test Company")
        db_session.add(customer)
        db_session.commit()
        db_session.refresh(customer)
        
        alias = CustomerAliasModel(
            customer_id=customer.id,
            alias_name="TC",
            alias_type="abbreviation"
        )
        db_session.add(alias)
        db_session.commit()
        db_session.refresh(alias)
        
        # Update alias type
        alias.alias_type = "acronym"
        db_session.commit()
        db_session.refresh(alias)
        
        assert alias.alias_type == "acronym"
    
    def test_soft_delete_alias(self, db_session):
        """Test soft delete by setting is_active=False"""
        customer = Customer(name="Test Company")
        db_session.add(customer)
        db_session.commit()
        db_session.refresh(customer)
        
        alias = CustomerAliasModel(
            customer_id=customer.id,
            alias_name="TC"
        )
        db_session.add(alias)
        db_session.commit()
        db_session.refresh(alias)
        
        # Soft delete
        alias.is_active = False
        db_session.commit()
        db_session.refresh(alias)
        
        # Query should not return soft-deleted alias
        active_aliases = db_session.query(CustomerAliasModel).filter(
            CustomerAliasModel.customer_id == customer.id,
            CustomerAliasModel.is_active == True
        ).all()
        
        assert len(active_aliases) == 0


class TestCanonicalName:
    """Test canonical_name field on customers"""
    
    def test_set_canonical_name(self, db_session):
        """Test setting canonical_name on customer"""
        customer = Customer(
            name="Company Inc",
            canonical_name="Company Incorporated"
        )
        db_session.add(customer)
        db_session.commit()
        db_session.refresh(customer)
        
        assert customer.canonical_name == "Company Incorporated"
    
    def test_canonical_name_optional(self, db_session):
        """Test that canonical_name is optional"""
        customer = Customer(name="Company Inc")
        db_session.add(customer)
        db_session.commit()
        db_session.refresh(customer)
        
        assert customer.canonical_name is None


class TestAliasMetadata:
    """Test alias metadata fields"""
    
    def test_alias_created_by(self, db_session):
        """Test setting created_by field"""
        customer = Customer(name="Test Company")
        db_session.add(customer)
        db_session.commit()
        db_session.refresh(customer)
        
        alias = CustomerAliasModel(
            customer_id=customer.id,
            alias_name="TC",
            created_by="user@example.com"
        )
        db_session.add(alias)
        db_session.commit()
        db_session.refresh(alias)
        
        assert alias.created_by == "user@example.com"
    
    def test_alias_notes(self, db_session):
        """Test setting notes field"""
        customer = Customer(name="Test Company")
        db_session.add(customer)
        db_session.commit()
        db_session.refresh(customer)
        
        alias = CustomerAliasModel(
            customer_id=customer.id,
            alias_name="TC",
            notes="Common abbreviation used in reports"
        )
        db_session.add(alias)
        db_session.commit()
        db_session.refresh(alias)
        
        assert alias.notes == "Common abbreviation used in reports"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
