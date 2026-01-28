"""Initial schema with all tables including users

Revision ID: 001_initial
Revises: 
Create Date: 2024-01-20 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create organizations table
    op.create_table('organizations',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('code', sa.String(length=50), nullable=False),
        sa.Column('level', sa.Integer(), nullable=False),
        sa.Column('parent_id', sa.UUID(), nullable=True),
        sa.Column('path', sa.String(length=255), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['parent_id'], ['organizations.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_organizations_code'), 'organizations', ['code'], unique=True)
    op.create_index(op.f('ix_organizations_id'), 'organizations', ['id'], unique=False)
    op.create_index(op.f('ix_organizations_path'), 'organizations', ['path'], unique=False)

    # Create users table
    op.create_table('users',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('username', sa.String(length=50), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('full_name', sa.String(length=100), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=True),
        sa.Column('role', sa.Enum('SYSTEM_ADMIN', 'ORG_LEADER', 'ORG_MEMBER', name='role'), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)
    op.create_index(op.f('ix_users_username'), 'users', ['username'], unique=True)

    # Create equipment_catalog table
    op.create_table('equipment_catalog',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('category', sa.Enum('WEAPON', 'VEHICLE', 'AMMUNITION', 'FUEL', 'COMMUNICATION', 'OTHER', name='equipmentcategory'), nullable=False),
        sa.Column('equipment_type', sa.Enum('SERIALIZED', 'QUANTIFIED', name='equipmenttype'), nullable=False),
        sa.Column('unit', sa.String(length=20), nullable=False),
        sa.Column('min_level', sa.Integer(), nullable=True),
        sa.Column('specifications', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_equipment_catalog_id'), 'equipment_catalog', ['id'], unique=False)
    op.create_index(op.f('ix_equipment_catalog_name'), 'equipment_catalog', ['name'], unique=False)

    # Create inventory_items table
    op.create_table('inventory_items',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('equipment_id', sa.UUID(), nullable=False),
        sa.Column('serial_number', sa.String(length=100), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=True),
        sa.Column('status', sa.Enum('NORMAL', 'DAMAGED', 'UNDER_REPAIR', 'SCRAPPED', name='itemstatus'), nullable=False),
        sa.Column('acquired_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('metadata_info', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.ForeignKeyConstraint(['equipment_id'], ['equipment_catalog.id'], ),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_inventory_items_id'), 'inventory_items', ['id'], unique=False)
    op.create_index(op.f('ix_inventory_items_serial_number'), 'inventory_items', ['serial_number'], unique=True)

    # Create inventory_quantity table
    op.create_table('inventory_quantity',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('equipment_id', sa.UUID(), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('quantity', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('reserved_quantity', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('last_updated', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['equipment_id'], ['equipment_catalog.id'], ),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_inventory_quantity_id'), 'inventory_quantity', ['id'], unique=False)

    # Create transfer_requests table
    op.create_table('transfer_requests',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('request_type', sa.Enum('PULL_REQUEST', 'PUSH_ALLOCATION', 'RECALL', name='transfertype'), nullable=False),
        sa.Column('status', sa.Enum('PENDING', 'APPROVED', 'REJECTED', 'IN_TRANSIT', 'RECEIVED', 'RETURNED', 'CANCELLED', name='transferstatus'), nullable=False),
        sa.Column('from_org_id', sa.UUID(), nullable=False),
        sa.Column('to_org_id', sa.UUID(), nullable=False),
        sa.Column('equipment_id', sa.UUID(), nullable=False),
        sa.Column('equipment_type', sa.Enum('SERIALIZED', 'QUANTIFIED', name='equipmenttype'), nullable=False),
        sa.Column('quantity', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('reason', sa.Text(), nullable=True),
        sa.Column('requested_by', sa.UUID(), nullable=False),
        sa.Column('approved_by', sa.UUID(), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['equipment_id'], ['equipment_catalog.id'], ),
        sa.ForeignKeyConstraint(['from_org_id'], ['organizations.id'], ),
        sa.ForeignKeyConstraint(['to_org_id'], ['organizations.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_transfer_requests_id'), 'transfer_requests', ['id'], unique=False)
    op.create_index(op.f('ix_transfer_requests_status'), 'transfer_requests', ['status'], unique=False)

    # Create transfer_items table
    op.create_table('transfer_items',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('transfer_id', sa.UUID(), nullable=False),
        sa.Column('inventory_item_id', sa.UUID(), nullable=False),
        sa.Column('status', sa.Enum('PENDING', 'IN_TRANSIT', 'RECEIVED', 'REJECTED', name='transferitemstatus'), nullable=False),
        sa.ForeignKeyConstraint(['inventory_item_id'], ['inventory_items.id'], ),
        sa.ForeignKeyConstraint(['transfer_id'], ['transfer_requests.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_transfer_items_id'), 'transfer_items', ['id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_transfer_items_id'), table_name='transfer_items')
    op.drop_table('transfer_items')
    op.drop_index(op.f('ix_transfer_requests_status'), table_name='transfer_requests')
    op.drop_index(op.f('ix_transfer_requests_id'), table_name='transfer_requests')
    op.drop_table('transfer_requests')
    op.drop_index(op.f('ix_inventory_quantity_id'), table_name='inventory_quantity')
    op.drop_table('inventory_quantity')
    op.drop_index(op.f('ix_inventory_items_serial_number'), table_name='inventory_items')
    op.drop_index(op.f('ix_inventory_items_id'), table_name='inventory_items')
    op.drop_table('inventory_items')
    op.drop_index(op.f('ix_equipment_catalog_name'), table_name='equipment_catalog')
    op.drop_index(op.f('ix_equipment_catalog_id'), table_name='equipment_catalog')
    op.drop_table('equipment_catalog')
    op.drop_index(op.f('ix_users_username'), table_name='users')
    op.drop_index(op.f('ix_users_id'), table_name='users')
    op.drop_table('users')
    op.drop_index(op.f('ix_organizations_path'), table_name='organizations')
    op.drop_index(op.f('ix_organizations_id'), table_name='organizations')
    op.drop_index(op.f('ix_organizations_code'), table_name='organizations')
    op.drop_table('organizations')
