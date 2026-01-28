# 系统详细设计文档
## 数据库与架构设计

**版本**: 1.0
**日期**: 2026-01-28

---

### 1. 核心实体关系图 (ER Diagram)

```mermaid
erDiagram
    Organization ||--o{ Organization : "parent"
    Organization ||--o{ User : "has_members"
    Organization ||--o{ InventoryItem : "owns_serialized"
    Organization ||--o{ InventoryQuantity : "owns_quantified"
    Organization ||--o{ TransferRequest : "initiates_or_receives"

    EquipmentCatalog ||--o{ InventoryItem : "defines"
    EquipmentCatalog ||--o{ InventoryQuantity : "defines"
    EquipmentCatalog ||--o{ TransferRequest : "subject_of"

    User ||--o{ TransferRequest : "requests/approves"
    User ||--o{ AuditLog : "performs"

    TransferRequest ||--o{ TransferItem : "contains"
    InventoryItem ||--o{ TransferItem : "involved_in"

    Organization {
        UUID id PK
        string name
        string code
        int level
        UUID parent_id FK
        string path
    }

    EquipmentCatalog {
        UUID id PK
        string name
        enum type "SERIALIZED|QUANTIFIED"
        jsonb specs
    }

    InventoryItem {
        UUID id PK
        UUID equipment_id FK
        UUID organization_id FK
        string serial_number
        enum status
    }

    TransferRequest {
        UUID id PK
        enum type "PULL|PUSH|RECALL"
        UUID from_org_id FK
        UUID to_org_id FK
        enum status
    }
```

---

### 2. 数据库表结构详细设计

#### 2.1 基础模块

**`organizations` (编制表)**
| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PK | 主键 |
| `name` | VARCHAR(100) | NOT NULL | 编制名称 |
| `code` | VARCHAR(50) | UNIQUE | 编制代码（如 B01-C02） |
| `level` | INTEGER | NOT NULL | 层级（1=大队, 2=中队...） |
| `parent_id` | UUID | FK | 父编制ID |
| `path` | VARCHAR(255) | INDEX | 物化路径（如 /root_id/parent_id/this_id） |
| `is_active` | BOOLEAN | DEFAULT true | 是否启用 |

**`users` (用户表)**
| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PK | 主键 |
| `username` | VARCHAR(50) | UNIQUE | 用户名 |
| `password_hash` | VARCHAR(255) | NOT NULL | 密码哈希 |
| `role` | VARCHAR(50) | NOT NULL | 角色（枚举） |
| `organization_id` | UUID | FK | 所属编制 |
| `real_name` | VARCHAR(50) | | 真实姓名 |

#### 2.2 装备与库存模块

**`equipment_catalog` (装备目录)**
| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PK | 主键 |
| `name` | VARCHAR(100) | NOT NULL | 装备名称 |
| `category` | VARCHAR(50) | | 类别（武器/车辆/耗材） |
| `equipment_type` | VARCHAR(20) | NOT NULL | 类型（SERIALIZED/QUANTIFIED） |
| `unit` | VARCHAR(20) | NOT NULL | 计量单位 |
| `min_level` | INTEGER | | 允许下发的最低层级 |

**`inventory_items` (单件库存)**
| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PK | 主键 |
| `equipment_id` | UUID | FK | 关联装备目录 |
| `organization_id` | UUID | FK | 当前归属编制 |
| `serial_number` | VARCHAR(100) | UNIQUE | 唯一序列号 |
| `status` | VARCHAR(20) | | 状态（NORMAL/DAMAGED/etc） |

**`inventory_quantity` (数量库存)**
| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PK | 主键 |
| `equipment_id` | UUID | FK | 关联装备目录 |
| `organization_id` | UUID | FK | 归属编制 |
| `quantity` | DECIMAL(10,2) | >= 0 | 当前可用数量 |
| `reserved_quantity` | DECIMAL(10,2) | >= 0 | 锁定/在途数量 |

#### 2.3 流转模块

**`transfer_requests` (流转请求)**
| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PK | 主键 |
| `request_type` | VARCHAR(20) | | PULL/PUSH/RECALL |
| `from_org_id` | UUID | FK | 源编制 |
| `to_org_id` | UUID | FK | 目标编制 |
| `equipment_id` | UUID | FK | 涉及装备 |
| `quantity` | DECIMAL(10,2) | > 0 | 数量（单件为1） |
| `status` | VARCHAR(20) | | PENDING/APPROVED/IN_TRANSIT/etc |
| `requested_by` | UUID | FK | 发起人 |
| `approved_by` | UUID | FK | 审批人 |

**`transfer_items` (流转明细 - 仅单件)**
| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PK | 主键 |
| `transfer_id` | UUID | FK | 关联请求 |
| `inventory_item_id` | UUID | FK | 关联具体装备 |
| `status` | VARCHAR(20) | | 明细状态 |

---

### 3. 系统架构决策

#### 3.1 状态机设计
采用 **State Pattern** 管理复杂的流转状态，主要状态包括：
*   `PENDING`: 待处理
*   `APPROVED`: 已批准（待发货）
*   `REJECTED`: 已拒绝
*   `IN_TRANSIT`: 在途（库存已扣减/转移）
*   `RECEIVED`: 已接收（库存入库）
*   `RETURNED`: 退回（运输失败等）

#### 3.2 并发控制
*   **乐观锁**: `inventory_quantity` 表使用 `version` 字段或数据库行级锁 (`SELECT FOR UPDATE`) 保证扣减原子性。
*   **分布式锁**: 对于关键的流转操作，使用 Redis 分布式锁 `lock:org:{id}:equip:{id}` 防止重复处理。

#### 3.3 审计设计
*   独立审计服务，异步记录。
*   记录 `before_state` 和 `after_state` 的 JSON 快照，便于追溯。
