# AI 创作运营管理平台 V2

> 基于 Python FastAPI 重写，统一 NAS 部署栈（与 video-dedup-system 共用 venv）

## 技术栈
- **后端**: Python FastAPI + SQLAlchemy + PyMySQL
- **数据库**: MySQL 8（复用 NAS）
- **缓存**: Redis（复用 NAS）
- **鉴权**: JWT（bcrypt + python-jose）
- **同步**: APScheduler（待 P2 接入 QwenPaw 真实数据源）

## 模块

| 模块 | 接口前缀 | 功能 |
|------|---------|------|
| Auth | `/api/v1/auth` | 登录、JWT 签发 |
| Monitor | `/api/v1/monitor` | KPI 概览、趋势、调用日志、CSV 导出 |
| Novel | `/api/v1/novels` | 小说 CRUD、大纲、章节、版本回滚 |
| Relation | `/api/v1/relations` | 章节关联插图/音乐 |
| Sync | `/api/v1/sync` | 同步任务管理（P2 接入真实数据） |

## 快速启动

```bash
# 1. 建库
mysql -u root -p < sql/001_init.sql

# 2. 启动后端
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env：MYSQL_PASSWORD / JWT_SECRET / QWENPAW_*

uvicorn app.main:app --host 0.0.0.0 --port 18081 --reload
```

默认账号：`admin` / `admin123`

## API 文档
启动后访问 `http://localhost:18081/docs`

## 当前进度
- [x] P1: FastAPI 骨架 + 5模块（auth/monitor/novel/relation/sync）
- [x] P1: MySQL DDL（9 张表）
- [x] P2: 同步模块接入 QwenPaw 文件系统数据源
- [x] P2: 适配器架构（QwenPawFileAdapter）+ 调用日志/小说提取
- [x] P2: 定时自动同步（APScheduler，每10分钟）
- [x] P2: 聚合表自动刷新（MySQL DML）
- [ ] P3: Vue3 前端适配
