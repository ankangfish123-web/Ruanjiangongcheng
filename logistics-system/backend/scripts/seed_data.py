"""
Seed data script for the logistics system.
Creates initial organizations, users, equipment, and inventory for testing.
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal, engine, Base
from app.models.organization import Organization
from app.models.user import User, Role
from app.models.equipment import EquipmentCatalog, EquipmentType, EquipmentCategory
from app.models.inventory import InventoryItem, InventoryQuantity, ItemStatus
from app.core.security import get_password_hash


async def drop_all_tables():
    """Drop all tables (use with caution!)"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    print("✓ All tables dropped")


async def create_all_tables():
    """Create all tables"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✓ All tables created")


async def seed_organizations(db: AsyncSession):
    """Create organization hierarchy"""
    print("\n📊 Creating organizations...")
    
    # Level 1: Brigade (大队)
    brigade = Organization(
        name="第1大队",
        code="B001",
        level=1,
        parent_id=None,
        path="/",
        is_active=True
    )
    db.add(brigade)
    await db.flush()
    brigade.path = f"/{brigade.id}/"
    
    # Level 2: Battalions (中队)
    battalions = []
    for i in range(1, 4):
        battalion = Organization(
            name=f"第{i}中队",
            code=f"C{i:03d}",
            level=2,
            parent_id=brigade.id,
            path=f"/{brigade.id}/",
            is_active=True
        )
        db.add(battalion)
        await db.flush()
        battalion.path = f"/{brigade.id}/{battalion.id}/"
        battalions.append(battalion)
    
    # Level 3: Companies (小队)
    companies = []
    for i, battalion in enumerate(battalions):
        for j in range(1, 4):
            company = Organization(
                name=f"第{i+1}中队第{j}小队",
                code=f"P{i+1}{j:02d}",
                level=3,
                parent_id=battalion.id,
                path=f"/{brigade.id}/{battalion.id}/",
                is_active=True
            )
            db.add(company)
            await db.flush()
            company.path = f"/{brigade.id}/{battalion.id}/{company.id}/"
            companies.append(company)
    
    # Level 4: Squads (组)
    squads = []
    for i, company in enumerate(companies):
        for j in range(1, 4):
            squad = Organization(
                name=f"{company.name}第{j}组",
                code=f"S{i+1}{j:02d}",
                level=4,
                parent_id=company.id,
                path=company.path,
                is_active=True
            )
            db.add(squad)
            await db.flush()
            squad.path = f"{company.path}{squad.id}/"
            squads.append(squad)
    
    await db.commit()
    
    print(f"  ✓ Created 1 brigade")
    print(f"  ✓ Created {len(battalions)} battalions")
    print(f"  ✓ Created {len(companies)} companies")
    print(f"  ✓ Created {len(squads)} squads")
    
    return {
        'brigade': brigade,
        'battalions': battalions,
        'companies': companies,
        'squads': squads
    }


async def seed_users(db: AsyncSession, orgs: dict):
    """Create users with different roles"""
    print("\n👥 Creating users...")
    
    users = []
    
    # System Admin
    admin = User(
        username="admin",
        hashed_password=get_password_hash("admin123"),
        full_name="系统管理员",
        organization_id=None,
        role=Role.SYSTEM_ADMIN,
        is_active=True
    )
    db.add(admin)
    users.append(admin)
    
    # Brigade Leader
    brigade_leader = User(
        username="brigade_leader",
        hashed_password=get_password_hash("password123"),
        full_name="大队长",
        organization_id=orgs['brigade'].id,
        role=Role.ORG_LEADER,
        is_active=True
    )
    db.add(brigade_leader)
    users.append(brigade_leader)
    
    # Battalion Leaders
    for i, battalion in enumerate(orgs['battalions'], 1):
        leader = User(
            username=f"battalion_{i}_leader",
            hashed_password=get_password_hash("password123"),
            full_name=f"第{i}中队负责人",
            organization_id=battalion.id,
            role=Role.ORG_LEADER,
            is_active=True
        )
        db.add(leader)
        users.append(leader)
    
    # Company Leaders
    for i, company in enumerate(orgs['companies'][:6], 1):  # First 6 companies
        leader = User(
            username=f"company_{i}_leader",
            hashed_password=get_password_hash("password123"),
            full_name=f"小队{i}负责人",
            organization_id=company.id,
            role=Role.ORG_LEADER,
            is_active=True
        )
        db.add(leader)
        users.append(leader)
    
    # Squad Members
    for i, squad in enumerate(orgs['squads'][:6], 1):  # First 6 squads
        member = User(
            username=f"squad_{i}_member",
            hashed_password=get_password_hash("password123"),
            full_name=f"组{i}成员",
            organization_id=squad.id,
            role=Role.ORG_MEMBER,
            is_active=True
        )
        db.add(member)
        users.append(member)
    
    await db.commit()
    
    print(f"  ✓ Created {len(users)} users")
    print(f"    - 1 system admin (username: admin, password: admin123)")
    print(f"    - 1 brigade leader (username: brigade_leader, password: password123)")
    print(f"    - {len(orgs['battalions'])} battalion leaders")
    print(f"    - 6 company leaders")
    print(f"    - 6 squad members")
    
    return users


async def seed_equipment(db: AsyncSession):
    """Create equipment catalog"""
    print("\n🛠️ Creating equipment catalog...")
    
    equipment_list = []
    
    # Serialized Equipment
    serialized_items = [
        ("95式自动步枪", EquipmentCategory.WEAPON, "支", 3),
        ("运输车辆", EquipmentCategory.VEHICLE, "辆", 2),
        ("无线电台", EquipmentCategory.COMMUNICATION, "台", 3),
        ("医疗设备", EquipmentCategory.OTHER, "套", 2),
        ("夜视仪", EquipmentCategory.OTHER, "个", 3),
    ]
    
    for name, category, unit, min_level in serialized_items:
        equipment = EquipmentCatalog(
            name=name,
            category=category,
            equipment_type=EquipmentType.SERIALIZED,
            unit=unit,
            min_level=min_level,
            specifications={"type": "serialized", "tracked": True},
            is_active=True
        )
        db.add(equipment)
        equipment_list.append(equipment)
    
    # Quantified Equipment
    quantified_items = [
        ("5.56mm弹药", EquipmentCategory.AMMUNITION, "发", None),
        ("柴油", EquipmentCategory.FUEL, "升", None),
        ("作战服", EquipmentCategory.OTHER, "套", None),
        ("干粮", EquipmentCategory.OTHER, "箱", None),
        ("医疗用品", EquipmentCategory.OTHER, "盒", None),
    ]
    
    for name, category, unit, min_level in quantified_items:
        equipment = EquipmentCatalog(
            name=name,
            category=category,
            equipment_type=EquipmentType.QUANTIFIED,
            unit=unit,
            min_level=min_level,
            specifications={"type": "quantified", "bulk": True},
            is_active=True
        )
        db.add(equipment)
        equipment_list.append(equipment)
    
    await db.commit()
    
    print(f"  ✓ Created {len(equipment_list)} equipment types")
    print(f"    - 5 serialized equipment types")
    print(f"    - 5 quantified equipment types")
    
    return equipment_list


async def seed_inventory(db: AsyncSession, orgs: dict, equipment_list: list):
    """Create initial inventory"""
    print("\n📦 Creating initial inventory...")
    
    brigade = orgs['brigade']
    battalions = orgs['battalions']
    
    serialized_count = 0
    quantified_count = 0
    
    # Add inventory to brigade (most stock)
    for equipment in equipment_list:
        if equipment.equipment_type == EquipmentType.SERIALIZED:
            # Add 20 serialized items
            for i in range(1, 21):
                item = InventoryItem(
                    equipment_id=equipment.id,
                    serial_number=f"{equipment.name[:2]}-B-{i:04d}",
                    organization_id=brigade.id,
                    status=ItemStatus.NORMAL,
                    metadata_info={"location": "brigade_warehouse", "acquired_date": "2024-01-01"}
                )
                db.add(item)
                serialized_count += 1
        else:
            # Add quantified inventory
            qty = InventoryQuantity(
                equipment_id=equipment.id,
                organization_id=brigade.id,
                quantity=Decimal("1000.00"),
                reserved_quantity=Decimal("0.00")
            )
            db.add(qty)
            quantified_count += 1
    
    # Add some inventory to battalions
    for battalion in battalions:
        for equipment in equipment_list[:3]:  # First 3 equipment types
            if equipment.equipment_type == EquipmentType.SERIALIZED:
                # Add 5 serialized items per battalion
                for i in range(1, 6):
                    item = InventoryItem(
                        equipment_id=equipment.id,
                        serial_number=f"{equipment.name[:2]}-{battalion.code}-{i:04d}",
                        organization_id=battalion.id,
                        status=ItemStatus.NORMAL,
                        metadata_info={"location": f"{battalion.name}", "acquired_date": "2024-01-15"}
                    )
                    db.add(item)
                    serialized_count += 1
            else:
                # Add quantified inventory
                qty = InventoryQuantity(
                    equipment_id=equipment.id,
                    organization_id=battalion.id,
                    quantity=Decimal("200.00"),
                    reserved_quantity=Decimal("0.00")
                )
                db.add(qty)
                quantified_count += 1
    
    await db.commit()
    
    print(f"  ✓ Created {serialized_count} serialized inventory items")
    print(f"  ✓ Created {quantified_count} quantified inventory records")


async def main():
    """Main seed function"""
    print("\n" + "="*60)
    print("🌱 SEEDING DATABASE")
    print("="*60)
    
    # Confirm action
    print("\n⚠️  WARNING: This will DROP ALL TABLES and recreate them!")
    response = input("Are you sure you want to continue? (yes/no): ")
    if response.lower() != 'yes':
        print("❌ Aborted.")
        return
    
    # Drop and recreate tables
    await drop_all_tables()
    await create_all_tables()
    
    # Create session
    async with AsyncSessionLocal() as db:
        try:
            # Seed data
            orgs = await seed_organizations(db)
            users = await seed_users(db, orgs)
            equipment_list = await seed_equipment(db)
            await seed_inventory(db, orgs, equipment_list)
            
            print("\n" + "="*60)
            print("✅ DATABASE SEEDED SUCCESSFULLY!")
            print("="*60)
            print("\n📝 Test Credentials:")
            print("  - System Admin: admin / admin123")
            print("  - Brigade Leader: brigade_leader / password123")
            print("  - Battalion Leaders: battalion_1_leader / password123 (etc.)")
            print("  - Company Leaders: company_1_leader / password123 (etc.)")
            print("  - Squad Members: squad_1_member / password123 (etc.)")
            print("\n🚀 You can now start the API server and test the system!")
            print("="*60 + "\n")
            
        except Exception as e:
            print(f"\n❌ Error seeding database: {e}")
            raise


if __name__ == "__main__":
    asyncio.run(main())
