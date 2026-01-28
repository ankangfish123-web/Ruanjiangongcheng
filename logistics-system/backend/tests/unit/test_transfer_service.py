import pytest
from decimal import Decimal
from uuid import uuid4
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.organization_service import OrganizationService
from app.services.inventory_service import InventoryService
from app.services.transfer_service import TransferService
from app.schemas.organization import OrganizationCreate
from app.schemas.inventory import InventoryQuantityCreate
from app.schemas.transfer import TransferRequestCreate
from app.models.equipment import EquipmentType
from app.models.transfer import TransferType, TransferStatus


@pytest.mark.asyncio
async def test_create_pull_request_success(db_session: AsyncSession):
    """测试创建装备申请（成功案例）"""
    # 创建编制：大队 -> 中队
    battalion = await OrganizationService.create_organization(
        db_session,
        OrganizationCreate(name="第1大队", code="B001", level=1, parent_id=None)
    )
    
    company = await OrganizationService.create_organization(
        db_session,
        OrganizationCreate(name="第1中队", code="C001", level=2, parent_id=battalion.id)
    )
    
    # 为营添加库存
    equipment_id = uuid4()
    await InventoryService.create_inventory_quantity(
        db_session,
        InventoryQuantityCreate(
            equipment_id=equipment_id,
            organization_id=battalion.id,
            quantity=Decimal("100")
        )
    )
    
    # 连向营申请装备
    request_data = TransferRequestCreate(
        request_type=TransferType.PULL_REQUEST,
        from_org_id=battalion.id,
        to_org_id=company.id,
        equipment_id=equipment_id,
        equipment_type=EquipmentType.QUANTIFIED,
        quantity=Decimal("10"),
        reason="训练需要",
        requested_by=uuid4()
    )
    
    transfer = await TransferService.create_pull_request(db_session, request_data)
    
    assert transfer.id is not None
    assert transfer.status == TransferStatus.PENDING
    assert transfer.request_type == TransferType.PULL_REQUEST
    assert transfer.quantity == Decimal("10")


@pytest.mark.asyncio
async def test_create_pull_request_not_direct_child(db_session: AsyncSession):
    """测试跨级申请（应该失败）"""
    # 创建三层：大队 -> 中队 -> 小队
    battalion = await OrganizationService.create_organization(
        db_session,
        OrganizationCreate(name="第1大队", code="B001", level=1, parent_id=None)
    )
    
    company = await OrganizationService.create_organization(
        db_session,
        OrganizationCreate(name="第1中队", code="C001", level=2, parent_id=battalion.id)
    )
    
    platoon = await OrganizationService.create_organization(
        db_session,
        OrganizationCreate(name="第1小队", code="P001", level=3, parent_id=company.id)
    )
    
    equipment_id = uuid4()
    
    # 小队直接向大队申请（跨级）
    request_data = TransferRequestCreate(
        request_type=TransferType.PULL_REQUEST,
        from_org_id=battalion.id,
        to_org_id=platoon.id,
        equipment_id=equipment_id,
        equipment_type=EquipmentType.QUANTIFIED,
        quantity=Decimal("10"),
        requested_by=uuid4()
    )
    
    with pytest.raises(ValueError, match="只能向直接上级编制申请装备"):
        await TransferService.create_pull_request(db_session, request_data)


@pytest.mark.asyncio
async def test_approve_and_dispatch_transfer(db_session: AsyncSession):
    """测试批准和出库流程"""
    # 创建编制和库存
    battalion = await OrganizationService.create_organization(
        db_session,
        OrganizationCreate(name="第1大队", code="B001", level=1, parent_id=None)
    )
    
    company = await OrganizationService.create_organization(
        db_session,
        OrganizationCreate(name="第1中队", code="C001", level=2, parent_id=battalion.id)
    )
    
    equipment_id = uuid4()
    await InventoryService.create_inventory_quantity(
        db_session,
        InventoryQuantityCreate(
            equipment_id=equipment_id,
            organization_id=battalion.id,
            quantity=Decimal("100")
        )
    )
    
    # 创建申请
    request_data = TransferRequestCreate(
        request_type=TransferType.PULL_REQUEST,
        from_org_id=battalion.id,
        to_org_id=company.id,
        equipment_id=equipment_id,
        equipment_type=EquipmentType.QUANTIFIED,
        quantity=Decimal("10"),
        requested_by=uuid4()
    )
    transfer = await TransferService.create_pull_request(db_session, request_data)
    
    # 批准
    approver_id = uuid4()
    transfer = await TransferService.approve_request(db_session, transfer.id, approver_id)
    assert transfer.status == TransferStatus.APPROVED
    assert transfer.approved_by == approver_id
    
    # 出库
    transfer = await TransferService.dispatch_equipment(db_session, transfer.id)
    assert transfer.status == TransferStatus.IN_TRANSIT
    
    # 验证库存变化
    battalion_qty = await InventoryService.get_inventory_quantity(
        db_session, equipment_id, battalion.id
    )
    assert battalion_qty.quantity == Decimal("90")  # 100 - 10


@pytest.mark.asyncio
async def test_reject_request(db_session: AsyncSession):
    """测试拒绝申请"""
    battalion = await OrganizationService.create_organization(
        db_session,
        OrganizationCreate(name="第1大队", code="B001", level=1, parent_id=None)
    )
    
    company = await OrganizationService.create_organization(
        db_session,
        OrganizationCreate(name="第1中队", code="C001", level=2, parent_id=battalion.id)
    )
    
    equipment_id = uuid4()
    await InventoryService.create_inventory_quantity(
        db_session,
        InventoryQuantityCreate(
            equipment_id=equipment_id,
            organization_id=battalion.id,
            quantity=Decimal("100")
        )
    )
    
    # 创建申请
    request_data = TransferRequestCreate(
        request_type=TransferType.PULL_REQUEST,
        from_org_id=battalion.id,
        to_org_id=company.id,
        equipment_id=equipment_id,
        equipment_type=EquipmentType.QUANTIFIED,
        quantity=Decimal("10"),
        requested_by=uuid4()
    )
    transfer = await TransferService.create_pull_request(db_session, request_data)
    
    # 拒绝
    approver_id = uuid4()
    transfer = await TransferService.reject_request(
        db_session, transfer.id, approver_id, "库存紧张"
    )
    
    assert transfer.status == TransferStatus.REJECTED
    assert transfer.approved_by == approver_id
    assert "库存紧张" in transfer.reason
