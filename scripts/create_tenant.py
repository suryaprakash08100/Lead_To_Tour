"""
Create a new tenant in the database.

Usage:
    python scripts/create_tenant.py

This script will prompt you for the tenant name and create a new tenant.
"""

import sys
import os
import uuid
from datetime import datetime

# Add project root to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session

from db.session import engine
from domain.models.tenant import Tenant


def create_tenant(name: str, tenant_id: str = None, settings: dict = None) -> Tenant:
    """
    Create a new tenant in the database.
    
    Args:
        name: Tenant name (e.g., "Fitness First Mumbai")
        tenant_id: Optional custom tenant ID. If not provided, UUID will be generated.
        settings: Optional settings dict (timezone, max_daily_tours, etc.)
    
    Returns:
        The created Tenant object
    """
    with Session(engine) as db:
        # Generate tenant_id if not provided
        if not tenant_id:
            tenant_id = str(uuid.uuid4())
        
        # Default settings for India
        if settings is None:
            settings = {
                "timezone": "Asia/Kolkata",
                "reminder_policy": {
                    "t24h": True,
                    "t3h": True,
                    "t30m": True
                },
                "max_daily_tours": 50,
                "business_hours": {
                    "start": "06:00",
                    "end": "22:00"
                }
            }
        
        # Create tenant
        tenant = Tenant(
            id=tenant_id,
            name=name,
            is_active=True,
            settings=settings,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        db.add(tenant)
        db.commit()
        db.refresh(tenant)
        
        return tenant


def list_tenants():
    """List all active tenants."""
    with Session(engine) as db:
        tenants = db.query(Tenant).filter(Tenant.is_active == True).all()
        
        if not tenants:
            print("\n❌ No tenants found in database.")
            return
        
        print("\n📋 Active Tenants:")
        print("-" * 80)
        for tenant in tenants:
            print(f"ID: {tenant.id}")
            print(f"Name: {tenant.name}")
            print(f"Created: {tenant.created_at}")
            print("-" * 80)


def main():
    print("=" * 80)
    print("🏋️  Lead-to-Tour Agent - Tenant Creation")
    print("=" * 80)
    
    # Show existing tenants
    list_tenants()
    
    print("\n📝 Create New Tenant")
    print("-" * 80)
    
    # Get tenant name
    name = input("\nEnter tenant name (e.g., 'Fitness First Mumbai'): ").strip()
    
    if not name:
        print("❌ Tenant name is required!")
        sys.exit(1)
    
    # Ask if custom ID is needed
    use_custom_id = input("\nUse custom tenant ID? (y/N): ").strip().lower()
    
    tenant_id = None
    if use_custom_id == 'y':
        tenant_id = input("Enter custom tenant ID (e.g., 'gym-001'): ").strip()
        if not tenant_id:
            print("❌ Custom ID cannot be empty!")
            sys.exit(1)
    
    # Create tenant
    print("\n⏳ Creating tenant...")
    
    try:
        tenant = create_tenant(name=name, tenant_id=tenant_id)
        
        print("\n" + "=" * 80)
        print("✅ Tenant created successfully!")
        print("=" * 80)
        print(f"Tenant ID: {tenant.id}")
        print(f"Name: {tenant.name}")
        print(f"Status: {'Active' if tenant.is_active else 'Inactive'}")
        print(f"Created: {tenant.created_at}")
        print("=" * 80)
        
        print("\n📋 Next Steps:")
        print(f"1. Copy this tenant_id: {tenant.id}")
        print("2. Update Google Apps Script CONFIG.TENANT_ID with this value")
        print("3. Update any test payloads with this tenant_id")
        print("4. Test your form submission!")
        
    except Exception as e:
        print(f"\n❌ Error creating tenant: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
