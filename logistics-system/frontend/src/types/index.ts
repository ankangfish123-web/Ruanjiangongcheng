// 用户相关类型
export interface User {
  id: string
  username: string
  role: 'SYSTEM_ADMIN' | 'ORG_LEADER' | 'MEMBER'
  organization_id: string
  is_active: boolean
}

export interface LoginRequest {
  username: string
  password: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
  user: User
}

// 编制相关类型
export interface Organization {
  id: string
  name: string
  code: string
  level: number
  parent_id: string | null
  path: string
  is_active: boolean
  created_at: string
  updated_at: string
}

// 装备相关类型
export type EquipmentCategory =
  | 'WEAPON'
  | 'VEHICLE'
  | 'AMMUNITION'
  | 'FUEL'
  | 'COMMUNICATION'
  | 'OTHER'

export type EquipmentType = 'SERIALIZED' | 'QUANTIFIED'

export interface Equipment {
  id: string
  name: string
  category: EquipmentCategory
  equipment_type: EquipmentType
  unit: string
  min_level: number | null
  specifications: Record<string, any> | null
  is_active: boolean
  created_at: string
  updated_at: string
}

// 库存相关类型
export type ItemStatus =
  | 'NORMAL'
  | 'DAMAGED'
  | 'UNDER_REPAIR'
  | 'SCRAPPED'
  | 'LOST'

export interface InventoryItem {
  id: string
  equipment_id: string
  organization_id: string | null
  serial_number: string
  status: ItemStatus
  acquired_at: string | null
  metadata_info: Record<string, any> | null
}

export interface InventoryQuantity {
  id: string
  equipment_id: string
  organization_id: string
  quantity: string
  updated_at: string
}

// 流转相关类型
export type TransferType = 'PULL_REQUEST' | 'PUSH_ALLOCATION' | 'RECALL'

export type TransferStatus =
  | 'PENDING'
  | 'APPROVED'
  | 'REJECTED'
  | 'IN_TRANSIT'
  | 'RECEIVED'
  | 'RETURNED'
  | 'CANCELLED'

export interface TransferRequest {
  id: string
  request_type: TransferType
  status: TransferStatus
  from_org_id: string
  to_org_id: string
  equipment_id: string
  equipment_type: EquipmentType
  quantity: string
  reason: string | null
  requested_by: string
  approved_by: string | null
  created_at: string
  updated_at: string
  completed_at: string | null
  from_org?: Organization
  to_org?: Organization
  equipment?: Equipment
}

// API响应类型
export interface ApiResponse<T> {
  data: T
  message?: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  size: number
}
