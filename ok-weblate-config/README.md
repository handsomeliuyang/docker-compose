# Weblate 权限组和用户配置说明

本目录包含用于管理 Weblate 用户组、权限和用户的配置文件和脚本。

## 文件说明

- `bootstrap.yaml` - 权限组和用户的配置文件
- `sync_bootstrap.py` - Django 管理命令，用于同步配置到 Weblate 数据库

## 配置文件结构

### bootstrap.yaml

配置文件采用 YAML 格式，包含两个主要部分：

1. **groups** - 定义用户组和权限
2. **users** - 定义用户和所属组

### 常用权限列表

#### 翻译相关权限
- `weblate_trans.add_translation` - 添加翻译
- `weblate_trans.change_translation` - 修改翻译
- `weblate_trans.delete_translation` - 删除翻译
- `weblate_trans.review_translation` - 审核翻译
- `weblate_trans.accept_suggestion` - 接受建议
- `weblate_trans.add_suggestion` - 添加建议

#### 组件管理权限
- `weblate_trans.add_component` - 添加组件
- `weblate_trans.change_component` - 修改组件
- `weblate_trans.delete_component` - 删除组件

#### 项目管理权限
- `weblate_project.manage_project` - 管理项目
- `weblate_project.add_project` - 添加项目
- `weblate_project.change_project` - 修改项目
- `weblate_project.delete_project` - 删除项目

#### 源字符串权限
- `weblate_trans.add_sourcestring` - 添加源字符串
- `weblate_trans.change_sourcestring` - 修改源字符串

#### 版本控制权限
- `weblate_trans.push_translation` - 推送翻译到版本控制
- `weblate_trans.commit_translation` - 提交翻译

#### 附加组件权限
- `weblate_addons.add_component` - 添加附加组件
- `weblate_addons.change_component` - 修改附加组件

## 如何添加用户

### 1. 编辑 bootstrap.yaml

在 `users` 部分添加新用户：

```yaml
users:
  # 现有用户...
  
  # 添加新用户
  - username: zhangsan
    email: zhangsan@58.com
    full_name: 张三
    groups:
      - translators
      - reviewers
```

### 2. 用户字段说明

- `username` - 用户名（必填，唯一标识）
- `email` - 电子邮件地址
- `full_name` - 用户全名或显示名称
- `groups` - 用户所属的权限组列表（可以属于多个组）

## 执行命令

### 前提条件

确保 Weblate 容器正在运行：

```bash
docker-compose ps
```

### 进入容器内部执行

```bash
# 1. 进入容器
docker exec -it <容器ID> bash

# 2. 在容器内执行命令
cd /data/weblate
weblate sync_bootstrap

# 3. 退出容器
exit
```

