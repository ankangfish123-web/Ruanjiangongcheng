import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.organization_service import OrganizationService
from app.schemas.organization import OrganizationCreate


@pytest.mark.asyncio
async def test_create_root_organization(db_session: AsyncSession):
    """测试创建根编制"""
    org_data = OrganizationCreate(
        name="第1营",
        code="B001",
        level=1,
        parent_id=None
    )
    
    org = await OrganizationService.create_organization(db_session, org_data)
    
    assert org.id is not None
    assert org.name == "第1营"
    assert org.code == "B001"
    assert org.level == 1
    assert org.parent_id is None
    assert org.path == "/"


@pytest.mark.asyncio
async def test_create_child_organization(db_session: AsyncSession):
    """测试创建子编制"""
    # 创建父编制
    parent_data = OrganizationCreate(
        name="第1营",
        code="B001",
        level=1,
        parent_id=None
    )
    parent = await OrganizationService.create_organization(db_session, parent_data)
    
    # 创建子编制
    child_data = OrganizationCreate(
        name="第1连",
        code="C001",
        level=2,
        parent_id=parent.id
    )
    child = await OrganizationService.create_organization(db_session, child_data)
    
    assert child.parent_id == parent.id
    assert child.level == 2
    assert str(parent.id) in child.path


@pytest.mark.asyncio
async def test_create_organization_invalid_level(db_session: AsyncSession):
    """测试层级验证：子编制层级必须是父编制层级+1"""
    # 创建父编制（level=1）
    parent_data = OrganizationCreate(
        name="第1营",
        code="B001",
        level=1,
        parent_id=None
    )
    parent = await OrganizationService.create_organization(db_session, parent_data)
    
    # 尝试创建 level=3 的子编制（应该失败）
    child_data = OrganizationCreate(
        name="第1排",
        code="P001",
        level=3,  # 错误：应该是 2
        parent_id=parent.id
    )
    
    with pytest.raises(ValueError, match="层级错误"):
        await OrganizationService.create_organization(db_session, child_data)


@pytest.mark.asyncio
async def test_get_children(db_session: AsyncSession):
    """测试获取下级编制"""
    # 创建编制树：营 -> 连1, 连2
    parent = await OrganizationService.create_organization(
        db_session,
        OrganizationCreate(name="第1营", code="B001", level=1, parent_id=None)
    )
    
    child1 = await OrganizationService.create_organization(
        db_session,
        OrganizationCreate(name="第1连", code="C001", level=2, parent_id=parent.id)
    )
    
    child2 = await OrganizationService.create_organization(
        db_session,
        OrganizationCreate(name="第2连", code="C002", level=2, parent_id=parent.id)
    )
    
    children = await OrganizationService.get_children(db_session, parent.id)
    
    assert len(children) == 2
    assert child1.id in [c.id for c in children]
    assert child2.id in [c.id for c in children]


@pytest.mark.asyncio
async def test_is_direct_child(db_session: AsyncSession):
    """测试验证直接上下级关系"""
    # 创建三层：营 -> 连 -> 排
    battalion = await OrganizationService.create_organization(
        db_session,
        OrganizationCreate(name="第1营", code="B001", level=1, parent_id=None)
    )
    
    company = await OrganizationService.create_organization(
        db_session,
        OrganizationCreate(name="第1连", code="C001", level=2, parent_id=battalion.id)
    )
    
    platoon = await OrganizationService.create_organization(
        db_session,
        OrganizationCreate(name="第1排", code="P001", level=3, parent_id=company.id)
    )
    
    # 连 是 营 的直接下级
    assert await OrganizationService.is_direct_child(db_session, battalion.id, company.id) is True
    
    # 排 不是 营 的直接下级（跨级）
    assert await OrganizationService.is_direct_child(db_session, battalion.id, platoon.id) is False
