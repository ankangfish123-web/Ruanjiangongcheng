"""
Integration tests for complete transfer flows.
Tests the entire lifecycle: Request -> Approve -> Dispatch -> Receive
"""
import pytest
from decimal import Decimal
from sqlalchemy import select

from app.models.organization import Organization
from app.models.equipment import EquipmentCatalog, EquipmentType, EquipmentCategory
from app.models.inventory import InventoryItem, InventoryQuantity, ItemStatus
from app.models.transfer import TransferRequest, TransferStatus, TransferType
from app.models.user import User, Role
from app.services.organization_service import OrganizationService
from app.services.equipment_service import EquipmentService
from app.services.inventory_service import InventoryService
from app.services.transfer_service import TransferService
from app.schemas.transfer import TransferRequestCreate
from app.core.security import get_password_hash


@pytest.mark.asyncio
async def test_complete_pull_request_flow(db_session):
    """Test complete pull request flow from creation to receipt"""
    
    # 1. Setup: Create organizations
    brigade = Organization(
        name="测试大队", code="TB001", level=1,
        parent_id=None, path="/", is_active=True
    )
    db_session.add(brigade)
    await db_session.flush()
    brigade.path = f"/{brigade.id}/"
    
    battalion = Organization(
        name="测试中队", code="TC001", level=2,
        parent_id=brigade.id, path=f"/{brigade.id}/", is_active=True
    )
    db_session.add(battalion)
    await db_session.flush()
    battalion.path = f"/{brigade.id}/{battalion.id}/"
    
    # 2. Create equipment
    equipment = EquipmentCatalog(
        name="测试步枪",
        category=EquipmentCategory.WEAPON,
        equipment_type=EquipmentType.SERIALIZED,
        unit="支",
        is_active=True
    )
    db_session.add(equipment)
    await db_session.flush()
    
    # 3. Add inventory to brigade
    for i in range(1, 6):
        item = InventoryItem(
            equipment_id=equipment.id,
            serial_number=f"TEST-{i:04d}",
            organization_id=brigade.id,
            status=ItemStatus.NORMAL
        )
        db_session.add(item)
    
    # 4. Create users
    brigade_leader = User(
        username="test_brigade_leader",
        hashed_password=get_password_hash("test123"),
        full_name="测试大队长",
        organization_id=brigade.id,
        role=Role.ORG_LEADER,
        is_active=True
    )
    db_session.add(brigade_leader)
    
    battalion_leader = User(
        username="test_battalion_leader",
        hashed_password=get_password_hash("test123"),
        full_name="测试中队长",
        organization_id=battalion.id,
        role=Role.ORG_LEADER,
        is_active=True
    )
    db_session.add(battalion_leader)
    
    await db_session.commit()
    
    # 5. STEP 1: Create pull request (battalion requests from brigade)
    request_data = TransferRequestCreate(
        request_type=TransferType.PULL_REQUEST,
        from_org_id=brigade.id,
        to_org_id=battalion.id,
        equipment_id=equipment.id,
        equipment_type=EquipmentType.SERIALIZED,
        quantity=Decimal("2"),
        reason="训练需要",
        requested_by=battalion_leader.id
    )
    
    transfer = await TransferService.create_pull_request(db_session, request_data)
    
    assert transfer.status == TransferStatus.PENDING
    assert transfer.from_org_id == brigade.id
    assert transfer.to_org_id == battalion.id
    assert transfer.quantity == Decimal("2")
    
    # 6. STEP 2: Approve request
    transfer = await TransferService.approve_request(
        db_session, transfer.id, brigade_leader.id
    )
    
    assert transfer.status == TransferStatus.APPROVED
    assert transfer.approved_by == brigade_leader.id
    
    # 7. STEP 3: Dispatch equipment
    transfer = await TransferService.dispatch_equipment(db_session, transfer.id)
    
    assert transfer.status == TransferStatus.IN_TRANSIT
    
    # Verify items are marked as in-transit (organization_id = NULL)
    result = await db_session.execute(
        select(InventoryItem).where(
            InventoryItem.equipment_id == equipment.id,
            InventoryItem.organization_id.is_(None)
        )
    )
    in_transit_items = list(result.scalars().all())
    assert len(in_transit_items) == 2
    
    # 8. STEP 4: Confirm receipt
    transfer = await TransferService.confirm_receipt(
        db_session, transfer.id, battalion_leader.id
    )
    
    assert transfer.status == TransferStatus.RECEIVED
    assert transfer.completed_at is not None
    
    # Verify items are now with battalion
    battalion_items = await InventoryService.list_org_items(
        db_session, battalion.id, equipment.id
    )
    assert len(battalion_items) == 2
    
    # Verify brigade inventory decreased
    brigade_items = await InventoryService.list_org_items(
        db_session, brigade.id, equipment.id
    )
    assert len(brigade_items) == 3  # Started with 5, transferred 2


@pytest.mark.asyncio
async def test_quantified_equipment_transfer(db_session):
    """Test transfer flow for quantified equipment"""
    
    # Setup organizations
    brigade = Organization(
        name="测试大队", code="TB002", level=1,
        parent_id=None, path="/", is_active=True
    )
    db_session.add(brigade)
    await db_session.flush()
    brigade.path = f"/{brigade.id}/"
    
    battalion = Organization(
        name="测试中队", code="TC002", level=2,
        parent_id=brigade.id, path=f"/{brigade.id}/", is_active=True
    )
    db_session.add(battalion)
    await db_session.flush()
    battalion.path = f"/{brigade.id}/{battalion.id}/"
    
    # Create quantified equipment
    equipment = EquipmentCatalog(
        name="测试弹药",
        category=EquipmentCategory.AMMUNITION,
        equipment_type=EquipmentType.QUANTIFIED,
        unit="发",
        is_active=True
    )
    db_session.add(equipment)
    await db_session.flush()
    
    # Add quantity inventory to brigade
    qty = InventoryQuantity(
        equipment_id=equipment.id,
        organization_id=brigade.id,
        quantity=Decimal("1000.00"),
        reserved_quantity=Decimal("0.00")
    )
    db_session.add(qty)
    
    # Create users
    brigade_leader = User(
        username="test_qty_brigade",
        hashed_password=get_password_hash("test123"),
        full_name="测试负责人",
        organization_id=brigade.id,
        role=Role.ORG_LEADER,
        is_active=True
    )
    db_session.add(brigade_leader)
    
    battalion_leader = User(
        username="test_qty_battalion",
        hashed_password=get_password_hash("test123"),
        full_name="测试申请人",
        organization_id=battalion.id,
        role=Role.ORG_LEADER,
        is_active=True
    )
    db_session.add(battalion_leader)
    
    await db_session.commit()
    
    # Create and process transfer
    request_data = TransferRequestCreate(
        request_type=TransferType.PULL_REQUEST,
        from_org_id=brigade.id,
        to_org_id=battalion.id,
        equipment_id=equipment.id,
        equipment_type=EquipmentType.QUANTIFIED,
        quantity=Decimal("200.00"),
        reason="训练弹药申请",
        requested_by=battalion_leader.id
    )
    
    transfer = await TransferService.create_pull_request(db_session, request_data)
    transfer = await TransferService.approve_request(db_session, transfer.id, brigade_leader.id)
    transfer = await TransferService.dispatch_equipment(db_session, transfer.id)
    
    # Verify brigade quantity decreased and battalion reserved increased
    brigade_qty = await InventoryService.get_inventory_quantity(
        db_session, equipment.id, brigade.id
    )
    assert brigade_qty.quantity == Decimal("800.00")
    
    battalion_qty = await InventoryService.get_inventory_quantity(
        db_session, equipment.id, battalion.id
    )
    assert battalion_qty.reserved_quantity == Decimal("200.00")
    
    # Confirm receipt
    transfer = await TransferService.confirm_receipt(db_session, transfer.id, battalion_leader.id)
    
    # Verify reserved converted to actual quantity
    battalion_qty = await InventoryService.get_inventory_quantity(
        db_session, equipment.id, battalion.id
    )
    assert battalion_qty.quantity == Decimal("200.00")
    assert battalion_qty.reserved_quantity == Decimal("0.00")


@pytest.mark.asyncio
async def test_reject_request(db_session):
    """Test rejecting a transfer request"""
    
    # Setup
    brigade = Organization(
        name="测试大队", code="TB003", level=1,
        parent_id=None, path="/", is_active=True
    )
    db_session.add(brigade)
    await db_session.flush()
    brigade.path = f"/{brigade.id}/"
    
    battalion = Organization(
        name="测试中队", code="TC003", level=2,
        parent_id=brigade.id, path=f"/{brigade.id}/", is_active=True
    )
    db_session.add(battalion)
    await db_session.flush()
    battalion.path = f"/{brigade.id}/{battalion.id}/"
    
    equipment = EquipmentCatalog(
        name="测试装备",
        category=EquipmentCategory.OTHER,
        equipment_type=EquipmentType.SERIALIZED,
        unit="件",
        is_active=True
    )
    db_session.add(equipment)
    await db_session.flush()
    
    # Add inventory
    item = InventoryItem(
        equipment_id=equipment.id,
        serial_number="REJECT-001",
        organization_id=brigade.id,
        status=ItemStatus.NORMAL
    )
    db_session.add(item)
    
    # Create users
    brigade_leader = User(
        username="test_reject_brigade",
        hashed_password=get_password_hash("test123"),
        full_name="拒绝方",
        organization_id=brigade.id,
        role=Role.ORG_LEADER,
        is_active=True
    )
    db_session.add(brigade_leader)
    
    battalion_leader = User(
        username="test_reject_battalion",
        hashed_password=get_password_hash("test123"),
        full_name="申请方",
        organization_id=battalion.id,
        role=Role.ORG_LEADER,
        is_active=True
    )
    db_session.add(battalion_leader)
    
    await db_session.commit()
    
    # Create request
    request_data = TransferRequestCreate(
        request_type=TransferType.PULL_REQUEST,
        from_org_id=brigade.id,
        to_org_id=battalion.id,
        equipment_id=equipment.id,
        equipment_type=EquipmentType.SERIALIZED,
        quantity=Decimal("1"),
        reason="测试申请",
        requested_by=battalion_leader.id
    )
    
    transfer = await TransferService.create_pull_request(db_session, request_data)
    
    # Reject the request
    transfer = await TransferService.reject_request(
        db_session, transfer.id, brigade_leader.id, "库存紧张，暂时无法批准"
    )
    
    assert transfer.status == TransferStatus.REJECTED
    assert "拒绝原因" in transfer.reason
    
    # Verify inventory unchanged
    brigade_items = await InventoryService.list_org_items(
        db_session, brigade.id, equipment.id
    )
    assert len(brigade_items) == 1
    assert brigade_items[0].organization_id == brigade.id
