"""
Integration tests for authentication and authorization.
"""
import pytest
from uuid import uuid4

from app.models.organization import Organization
from app.models.user import User, Role
from app.services.user_service import UserService
from app.schemas.user import UserCreate
from app.core.security import verify_password, create_access_token, decode_access_token
from app.core.permissions import PermissionChecker, require_permission
from fastapi import HTTPException


@pytest.mark.asyncio
async def test_user_registration_and_authentication(db_session):
    """Test user creation and authentication"""
    
    # Create organization
    org = Organization(
        name="测试编制", code="AUTH001", level=1,
        parent_id=None, path="/", is_active=True
    )
    db_session.add(org)
    await db_session.flush()
    org.path = f"/{org.id}/"
    await db_session.commit()
    
    # Register user
    user_data = UserCreate(
        username="test_auth_user",
        password="secure_password_123",
        full_name="测试认证用户",
        organization_id=org.id,
        role=Role.ORG_LEADER,
        is_active=True
    )
    
    user = await UserService.create_user(db_session, user_data)
    
    assert user.username == "test_auth_user"
    assert user.full_name == "测试认证用户"
    assert user.role == Role.ORG_LEADER
    assert verify_password("secure_password_123", user.hashed_password)
    
    # Test authentication with correct password
    authenticated_user = await UserService.authenticate_user(
        db_session, "test_auth_user", "secure_password_123"
    )
    assert authenticated_user is not None
    assert authenticated_user.id == user.id
    
    # Test authentication with wrong password
    wrong_auth = await UserService.authenticate_user(
        db_session, "test_auth_user", "wrong_password"
    )
    assert wrong_auth is None
    
    # Test authentication with non-existent user
    no_user = await UserService.authenticate_user(
        db_session, "nonexistent", "password"
    )
    assert no_user is None


@pytest.mark.asyncio
async def test_jwt_token_creation_and_decoding(db_session):
    """Test JWT token lifecycle"""
    
    # Create test organization
    org = Organization(
        name="JWT测试", code="JWT001", level=1,
        parent_id=None, path="/", is_active=True
    )
    db_session.add(org)
    await db_session.flush()
    await db_session.commit()
    
    # Create test user
    user = User(
        username="jwt_test_user",
        hashed_password="hashed",
        full_name="JWT测试用户",
        organization_id=org.id,
        role=Role.ORG_MEMBER,
        is_active=True
    )
    db_session.add(user)
    await db_session.commit()
    
    # Create token
    token = create_access_token(
        user_id=user.id,
        username=user.username,
        org_id=user.organization_id,
        role=user.role
    )
    
    assert token is not None
    assert isinstance(token, str)
    
    # Decode token
    payload = decode_access_token(token)
    
    assert payload is not None
    assert payload["sub"] == str(user.id)
    assert payload["username"] == user.username
    assert payload["org_id"] == str(org.id)
    assert payload["role"] == Role.ORG_MEMBER.value
    
    # Test with invalid token
    invalid_payload = decode_access_token("invalid_token_string")
    assert invalid_payload is None


@pytest.mark.asyncio
async def test_permission_checks(db_session):
    """Test RBAC permission system"""
    
    # Create organizations
    brigade = Organization(
        name="权限测试大队", code="PERM001", level=1,
        parent_id=None, path="/", is_active=True
    )
    db_session.add(brigade)
    await db_session.flush()
    brigade.path = f"/{brigade.id}/"
    
    battalion = Organization(
        name="权限测试中队", code="PERM002", level=2,
        parent_id=brigade.id, path=f"/{brigade.id}/", is_active=True
    )
    db_session.add(battalion)
    await db_session.flush()
    await db_session.commit()
    
    # Create users with different roles
    admin = User(
        username="test_admin",
        hashed_password="hashed",
        full_name="管理员",
        organization_id=None,
        role=Role.SYSTEM_ADMIN,
        is_active=True
    )
    
    leader = User(
        username="test_leader",
        hashed_password="hashed",
        full_name="负责人",
        organization_id=brigade.id,
        role=Role.ORG_LEADER,
        is_active=True
    )
    
    member = User(
        username="test_member",
        hashed_password="hashed",
        full_name="成员",
        organization_id=battalion.id,
        role=Role.ORG_MEMBER,
        is_active=True
    )
    
    checker = PermissionChecker()
    
    # Test admin permissions
    assert checker.is_admin(admin) is True
    assert checker.is_leader(admin) is True
    assert checker.can_manage_organization(admin, brigade.id) is True
    assert checker.can_manage_organization(admin, battalion.id) is True
    
    # Test leader permissions
    assert checker.is_admin(leader) is False
    assert checker.is_leader(leader) is True
    assert checker.can_manage_organization(leader, brigade.id) is True
    assert checker.can_manage_organization(leader, battalion.id) is False
    
    # Test member permissions
    assert checker.is_admin(member) is False
    assert checker.is_leader(member) is False
    assert checker.can_manage_organization(member, battalion.id) is False
    
    # Test pull request permissions
    assert checker.can_create_pull_request(member, brigade.id, battalion.id) is True
    assert checker.can_create_pull_request(member, battalion.id, brigade.id) is False
    
    # Test push allocation permissions
    assert checker.can_create_push_allocation(admin, brigade.id) is True
    assert checker.can_create_push_allocation(leader, brigade.id) is True
    assert checker.can_create_push_allocation(member, battalion.id) is False


@pytest.mark.asyncio
async def test_permission_exceptions(db_session):
    """Test that permission violations raise HTTPException"""
    
    org = Organization(
        name="异常测试", code="EXC001", level=1,
        parent_id=None, path="/", is_active=True
    )
    db_session.add(org)
    await db_session.flush()
    await db_session.commit()
    
    # Create regular member
    member = User(
        username="restricted_user",
        hashed_password="hashed",
        full_name="受限用户",
        organization_id=org.id,
        role=Role.ORG_MEMBER,
        is_active=True
    )
    
    # Test that member cannot manage organization
    with pytest.raises(HTTPException) as exc_info:
        require_permission(member, "manage_organization", org_id=org.id)
    
    assert exc_info.value.status_code == 403
    assert "权限不足" in exc_info.value.detail
