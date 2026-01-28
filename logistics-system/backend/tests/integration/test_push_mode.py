"""
Integration tests for push-mode transfers and recalls.
"""
import pytest
from decimal import Decimal

from app.models.organization import Organization
from app.models.equipment import EquipmentCatalog, EquipmentType, EquipmentCategory
from app.models.inventory import InventoryItem, InventoryQuantity, ItemStatus
from app.models.transfer import TransferStatus, TransferType
from app.models.user import User, Role
from app.services.inventory_service import InventoryService
from app.services.transfer_service import TransferService
from app.core.security import get_password_hash


@pytest.mark.asyncio
async def test_push_allocation_flow(db_session):
    """Test push allocation: superior actively distributes to subordinate"""
    
    # Setup organizations
    brigade = Organization(
        name="主动下发大队", code="PB001", level=1,
        parent_id=None, path="/", is_active=True
    )
    db_session.add(brigade)
    await db_session.flush()
    brigade.path = f"/{brigade.id}/"
    
    battalion = Organization(
        name="接收中队", code="PC001", level=2,
        parent_id=brigade.id, path=f"/{brigade.id}/", is_active=True
    )
    db_session.add(battalion)
    await db_session.flush()
    battalion.path = f"/{brigade.id}/{battalion.id}/"
    
    # Create equipment
    equipment = EquipmentCatalog(
        name="下发步枪",
        category=EquipmentCategory.WEAPON,
        equipment_type=EquipmentType.SERIALIZED,
        unit="支",
        is_active=True
    )
    db_session.add(equipment)
    await db_session.flush()
    
    # Add inventory to brigade
    for i in range(1, 11):
        item = InventoryItem(
            equipment_id=equipment.id,
            serial_number=f"PUSH-{i:04d}",
            organization_id=brigade.id,
            status=ItemStatus.NORMAL
        )
        db_session.add(item)
    
    # Create brigade leader
    brigade_leader = User(
        username="test_push_leader",
        hashed_password=get_password_hash("test123"),
        full_name="主动下发负责人",
        organization_id=brigade.id,
        role=Role.ORG_LEADER,
        is_active=True
    )
    db_session.add(brigade_leader)
    
    battalion_member = User(
        username="test_push_receiver",
        hashed_password=get_password_hash("test123"),
        full_name="接收方",
        organization_id=battalion.id,
        role=Role.ORG_MEMBER,
        is_active=True
    )
    db_session.add(battalion_member)
    
    await db_session.commit()
    
    # Execute push allocation
    transfer = await TransferService.create_push_allocation(
        db_session,
        from_org_id=brigade.id,
        to_org_id=battalion.id,
        equipment_id=equipment.id,
        equipment_type=EquipmentType.SERIALIZED,
        quantity=Decimal("3"),
        allocator_id=brigade_leader.id,
        reason="战备需要，主动下发"
    )
    
    # Verify transfer created with correct status
    assert transfer.request_type == TransferType.PUSH_ALLOCATION
    assert transfer.status == TransferStatus.IN_TRANSIT  # Already dispatched
    assert transfer.approved_by == brigade_leader.id
    
    # Confirm receipt
    transfer = await TransferService.confirm_receipt(
        db_session, transfer.id, battalion_member.id
    )
    
    assert transfer.status == TransferStatus.RECEIVED
    
    # Verify inventory transferred
    battalion_items = await InventoryService.list_org_items(
        db_session, battalion.id, equipment.id
    )
    assert len(battalion_items) == 3
    
    brigade_items = await InventoryService.list_org_items(
        db_session, brigade.id, equipment.id
    )
    assert len(brigade_items) == 7


@pytest.mark.asyncio
async def test_recall_flow(db_session):
    """Test recall: superior recalls equipment from subordinate"""
    
    # Setup organizations
    brigade = Organization(
        name="召回大队", code="RB001", level=1,
        parent_id=None, path="/", is_active=True
    )
    db_session.add(brigade)
    await db_session.flush()
    brigade.path = f"/{brigade.id}/"
    
    battalion = Organization(
        name="被召回中队", code="RC001", level=2,
        parent_id=brigade.id, path=f"/{brigade.id}/", is_active=True
    )
    db_session.add(battalion)
    await db_session.flush()
    battalion.path = f"/{brigade.id}/{battalion.id}/"
    
    # Create equipment
    equipment = EquipmentCatalog(
        name="召回车辆",
        category=EquipmentCategory.VEHICLE,
        equipment_type=EquipmentType.SERIALIZED,
        unit="辆",
        is_active=True
    )
    db_session.add(equipment)
    await db_session.flush()
    
    # Add inventory to battalion (subordinate has the equipment)
    for i in range(1, 6):
        item = InventoryItem(
            equipment_id=equipment.id,
            serial_number=f"RECALL-{i:04d}",
            organization_id=battalion.id,
            status=ItemStatus.NORMAL
        )
        db_session.add(item)
    
    # Create users
    brigade_leader = User(
        username="test_recall_issuer",
        hashed_password=get_password_hash("test123"),
        full_name="召回发起人",
        organization_id=brigade.id,
        role=Role.ORG_LEADER,
        is_active=True
    )
    db_session.add(brigade_leader)
    
    battalion_leader = User(
        username="test_recall_executor",
        hashed_password=get_password_hash("test123"),
        full_name="召回执行人",
        organization_id=battalion.id,
        role=Role.ORG_LEADER,
        is_active=True
    )
    db_session.add(battalion_leader)
    
    await db_session.commit()
    
    # Execute recall
    transfer = await TransferService.create_recall(
        db_session,
        from_org_id=battalion.id,  # Source: subordinate
        to_org_id=brigade.id,      # Destination: superior
        equipment_id=equipment.id,
        equipment_type=EquipmentType.SERIALIZED,
        quantity=Decimal("2"),
        issuer_id=brigade_leader.id,
        reason="紧急任务需要，立即召回"
    )
    
    # Verify recall created
    assert transfer.request_type == TransferType.RECALL
    assert transfer.status == TransferStatus.IN_TRANSIT
    assert transfer.from_org_id == battalion.id
    assert transfer.to_org_id == brigade.id
    
    # Confirm receipt by superior
    transfer = await TransferService.confirm_receipt(
        db_session, transfer.id, brigade_leader.id
    )
    
    assert transfer.status == TransferStatus.RECEIVED
    
    # Verify inventory moved back to brigade
    brigade_items = await InventoryService.list_org_items(
        db_session, brigade.id, equipment.id
    )
    assert len(brigade_items) == 2
    
    battalion_items = await InventoryService.list_org_items(
        db_session, battalion.id, equipment.id
    )
    assert len(battalion_items) == 3


@pytest.mark.asyncio
async def test_push_allocation_with_quantified_equipment(db_session):
    """Test push allocation with quantified equipment"""
    
    # Setup
    brigade = Organization(
        name="主动下发大队2", code="PB002", level=1,
        parent_id=None, path="/", is_active=True
    )
    db_session.add(brigade)
    await db_session.flush()
    brigade.path = f"/{brigade.id}/"
    
    battalion = Organization(
        name="接收中队2", code="PC002", level=2,
        parent_id=brigade.id, path=f"/{brigade.id}/", is_active=True
    )
    db_session.add(battalion)
    await db_session.flush()
    battalion.path = f"/{brigade.id}/{battalion.id}/"
    
    # Create quantified equipment
    equipment = EquipmentCatalog(
        name="下发燃油",
        category=EquipmentCategory.FUEL,
        equipment_type=EquipmentType.QUANTIFIED,
        unit="升",
        is_active=True
    )
    db_session.add(equipment)
    await db_session.flush()
    
    # Add quantity inventory
    qty = InventoryQuantity(
        equipment_id=equipment.id,
        organization_id=brigade.id,
        quantity=Decimal("5000.00"),
        reserved_quantity=Decimal("0.00")
    )
    db_session.add(qty)
    
    # Create users
    brigade_leader = User(
        username="test_push_qty_leader",
        hashed_password=get_password_hash("test123"),
        full_name="下发负责人",
        organization_id=brigade.id,
        role=Role.ORG_LEADER,
        is_active=True
    )
    db_session.add(brigade_leader)
    
    await db_session.commit()
    
    # Execute push allocation
    transfer = await TransferService.create_push_allocation(
        db_session,
        from_org_id=brigade.id,
        to_org_id=battalion.id,
        equipment_id=equipment.id,
        equipment_type=EquipmentType.QUANTIFIED,
        quantity=Decimal("500.00"),
        allocator_id=brigade_leader.id,
        reason="燃油补给"
    )
    
    # Verify status
    assert transfer.status == TransferStatus.IN_TRANSIT
    
    # Verify brigade quantity decreased and battalion reserved
    brigade_qty = await InventoryService.get_inventory_quantity(
        db_session, equipment.id, brigade.id
    )
    assert brigade_qty.quantity == Decimal("4500.00")
    
    battalion_qty = await InventoryService.get_inventory_quantity(
        db_session, equipment.id, battalion.id
    )
    assert battalion_qty.reserved_quantity == Decimal("500.00")
    
    # Confirm receipt
    transfer = await TransferService.confirm_receipt(
        db_session, transfer.id, brigade_leader.id
    )
    
    # Verify final inventory
    battalion_qty = await InventoryService.get_inventory_quantity(
        db_session, equipment.id, battalion.id
    )
    assert battalion_qty.quantity == Decimal("500.00")
    assert battalion_qty.reserved_quantity == Decimal("0.00")
