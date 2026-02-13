-- 企业微信智能客户消息分流系统 数据库初始化脚本
-- Database initialization script

CREATE DATABASE IF NOT EXISTS wework_router
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE wework_router;

-- 路由规则表
CREATE TABLE IF NOT EXISTS routing_rules (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL COMMENT '规则名称',
    description TEXT COMMENT '规则描述',
    priority INT DEFAULT 0 COMMENT '优先级，数值越小优先级越高',
    conditions JSON NOT NULL COMMENT '匹配条件',
    target_type VARCHAR(50) NOT NULL COMMENT '目标类型: staff/department/group',
    target_id INT NOT NULL COMMENT '目标ID',
    status TINYINT DEFAULT 1 COMMENT '状态: 0=禁用, 1=启用',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='路由规则表';

-- 员工表
CREATE TABLE IF NOT EXISTS staff (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL COMMENT '员工姓名',
    wework_userid VARCHAR(100) NOT NULL UNIQUE COMMENT '企业微信UserID',
    department VARCHAR(200) COMMENT '所属部门',
    max_customers INT DEFAULT 100 COMMENT '最大接待客户数',
    current_customers INT DEFAULT 0 COMMENT '当前接待客户数',
    status TINYINT DEFAULT 1 COMMENT '状态: 0=离线, 1=在线, 2=忙碌',
    skills JSON COMMENT '技能标签',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='员工表';

-- 客户员工关系表
CREATE TABLE IF NOT EXISTS customer_staff_relations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_external_userid VARCHAR(100) NOT NULL COMMENT '客户外部联系人UserID',
    staff_id INT NOT NULL COMMENT '分配的员工ID',
    assigned_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '分配时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_customer (customer_external_userid),
    FOREIGN KEY (staff_id) REFERENCES staff(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='客户员工关系表';

-- 消息日志表
CREATE TABLE IF NOT EXISTS message_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    msg_id VARCHAR(100) NOT NULL COMMENT '企业微信消息ID',
    from_external_userid VARCHAR(100) NOT NULL COMMENT '发送者',
    to_userid VARCHAR(100) NOT NULL COMMENT '接收者',
    msg_type VARCHAR(50) NOT NULL COMMENT '消息类型',
    content TEXT COMMENT '消息内容',
    routed_to_staff_id INT COMMENT '路由到的员工ID',
    route_rule_id INT COMMENT '匹配的路由规则ID',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_msg_id (msg_id),
    INDEX idx_from_user (from_external_userid),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (routed_to_staff_id) REFERENCES staff(id) ON DELETE SET NULL,
    FOREIGN KEY (route_rule_id) REFERENCES routing_rules(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='消息日志表';
