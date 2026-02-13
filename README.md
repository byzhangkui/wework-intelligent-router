# wework-intelligent-router

智能企业微信客户消息分流系统 - Intelligent customer message router for WeCom (WeChat Work)

## 项目简介

本系统用于企业微信客户消息的智能分流，通过可配置的路由规则，将客户消息自动分配给合适的客服人员。

### 核心功能

- **消息回调处理**: 接收并处理企业微信回调消息（加解密、签名验证）
- **智能路由引擎**: 基于优先级的规则匹配，支持关键词、消息类型、正则表达式等条件
- **客户分配管理**: 自动分配客户到客服，支持已有客户关系保持
- **员工管理**: 客服人员的增删改查，在线状态管理，工作负载均衡
- **路由规则管理**: 路由规则的完整 CRUD，支持动态调整
- **数据看板**: 消息统计、员工负载、趋势分析

## 技术栈

| 组件 | 技术 |
|------|------|
| 语言 | Python 3.11+ |
| Web 框架 | FastAPI |
| ORM | SQLAlchemy 2.0 |
| 数据库 | MySQL 8.0 |
| 缓存 | Redis 7 |
| 数据库迁移 | Alembic |
| 容器化 | Docker + Docker Compose |

## 项目结构

```
wework-intelligent-router/
├── app/
│   ├── main.py              # FastAPI 应用入口
│   ├── config.py             # 配置管理
│   ├── database.py           # 数据库连接
│   ├── models/               # SQLAlchemy 数据模型
│   │   ├── routing_rule.py   # 路由规则表
│   │   ├── staff.py          # 员工表
│   │   ├── customer_staff_relation.py  # 客户员工关系表
│   │   └── message_log.py    # 消息日志表
│   ├── schemas/              # Pydantic 请求/响应模型
│   │   ├── routing_rule.py
│   │   ├── staff.py
│   │   └── common.py
│   ├── api/                  # API 路由
│   │   ├── callback.py       # 企业微信回调接口
│   │   ├── rules.py          # 路由规则 CRUD
│   │   ├── staff.py          # 员工管理 CRUD
│   │   └── dashboard.py      # 数据看板
│   ├── services/             # 业务逻辑
│   │   ├── router.py         # 智能路由引擎
│   │   ├── wework.py         # 企业微信 API 服务
│   │   └── message.py        # 消息处理服务
│   └── utils/
│       └── crypto.py         # 企业微信消息加解密
├── tests/                    # 测试
├── scripts/
│   ├── init.sql              # 数据库初始化 SQL
│   └── init_db.py            # Python 初始化脚本
├── alembic/                  # 数据库迁移
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## 数据库设计

### routing_rules (路由规则表)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT (PK) | 主键 |
| name | VARCHAR(100) | 规则名称 |
| description | TEXT | 规则描述 |
| priority | INT | 优先级（数值越小越高） |
| conditions | JSON | 匹配条件 |
| target_type | VARCHAR(50) | 目标类型 (staff/department) |
| target_id | INT | 目标 ID |
| status | TINYINT | 0=禁用, 1=启用 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### staff (员工表)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT (PK) | 主键 |
| name | VARCHAR(100) | 员工姓名 |
| wework_userid | VARCHAR(100) | 企业微信 UserID |
| department | VARCHAR(200) | 所属部门 |
| max_customers | INT | 最大接待客户数 |
| current_customers | INT | 当前接待客户数 |
| status | TINYINT | 0=离线, 1=在线, 2=忙碌 |
| skills | JSON | 技能标签 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### customer_staff_relations (客户员工关系表)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT (PK) | 主键 |
| customer_external_userid | VARCHAR(100) | 客户外部联系人 UserID |
| staff_id | INT (FK) | 分配的员工 ID |
| assigned_at | DATETIME | 分配时间 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### message_logs (消息日志表)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT (PK) | 主键 |
| msg_id | VARCHAR(100) | 企业微信消息 ID |
| from_external_userid | VARCHAR(100) | 发送者 |
| to_userid | VARCHAR(100) | 接收者 |
| msg_type | VARCHAR(50) | 消息类型 |
| content | TEXT | 消息内容 |
| routed_to_staff_id | INT (FK) | 路由到的员工 ID |
| route_rule_id | INT (FK) | 匹配的路由规则 ID |
| created_at | DATETIME | 创建时间 |

## API 接口

### 企业微信回调

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/callback/wework` | URL 验证（企业微信配置回调时调用） |
| POST | `/api/callback/wework` | 消息回调（接收客户消息和事件） |

### 路由规则管理

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/rules` | 获取路由规则列表（分页） |
| GET | `/api/rules/{id}` | 获取路由规则详情 |
| POST | `/api/rules` | 创建路由规则 |
| PUT | `/api/rules/{id}` | 更新路由规则 |
| DELETE | `/api/rules/{id}` | 删除路由规则 |

### 员工管理

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/staff` | 获取员工列表（分页、按部门/状态筛选） |
| GET | `/api/staff/{id}` | 获取员工详情 |
| POST | `/api/staff` | 添加员工 |
| PUT | `/api/staff/{id}` | 更新员工信息 |
| DELETE | `/api/staff/{id}` | 删除员工 |

### 数据看板

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/dashboard/stats` | 获取统计数据 |
| GET | `/api/dashboard/messages/trend` | 获取消息趋势 |
| GET | `/api/dashboard/staff/workload` | 获取员工负载 |

## 路由规则条件格式

路由规则的 `conditions` 字段为 JSON 格式，支持以下匹配条件：

```json
{
    "msg_type": ["text", "image"],
    "keywords": ["VIP", "重要客户"],
    "regex": "订单号[A-Z0-9]+"
}
```

- `msg_type`: 匹配消息类型（text/image/voice/video/file/link）
- `keywords`: 关键词匹配（任一命中即匹配）
- `regex`: 正则表达式匹配

## 消息路由流程

```
客户发送消息 → 企业微信回调 → 签名验证 → 消息解密
     ↓
检查客户是否已有分配的客服
     ↓ 是                    ↓ 否
路由到已分配客服     按优先级匹配路由规则
                          ↓
                    找到可用目标客服
                          ↓ 未找到
                    兜底：分配给最空闲客服
                          ↓
                    创建客户-客服关系
                          ↓
                    记录消息日志
                          ↓
                    通知客服人员
```

## 快速开始

### Docker 部署（推荐）

```bash
# 1. 复制环境变量文件
cp .env.example .env

# 2. 编辑 .env 填入企业微信配置
vim .env

# 3. 启动所有服务
docker-compose up -d

# 4. 查看日志
docker-compose logs -f app
```

### 本地开发

```bash
# 1. 创建虚拟环境
python -m venv venv
source venv/bin/activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 复制并编辑配置
cp .env.example .env

# 4. 初始化数据库（可选 --seed 添加示例数据）
python -m scripts.init_db --seed

# 5. 启动开发服务器
uvicorn app.main:app --reload --port 8000
```

### 运行测试

```bash
pytest tests/ -v
```

### API 文档

启动服务后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
