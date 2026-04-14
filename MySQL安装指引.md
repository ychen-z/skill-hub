# MySQL安装指引

## 环境要求

- MySQL 8.0+（Docker 或本地安装）

Docker 工具推荐 [Rancher Desktop](https://rancherdesktop.io/) 或 [Podman Desktop](https://podman-desktop.io/)。

> **注意：严禁使用 Docker Desktop**，请使用上述开源替代工具。


## MySQL 搭建

### Docker 方式

编写 `docker-compose.yml`（或等效命令）启动 MySQL 容器，建议：

- 使用 `mysql:8.0` 镜像
- 挂载初始化 SQL 脚本
- 配置健康检查

```bash
docker compose up -d --wait
```

### 本地安装

**macOS（Homebrew）**

```bash
brew install mysql@8.0
brew services start mysql@8.0
mysql_secure_installation          # 设置 root 密码
```

> 如果 `mysql` 命令找不到：`echo 'export PATH="/opt/homebrew/opt/mysql@8.0/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc`

**Windows**

从 [MySQL Installer](https://dev.mysql.com/downloads/installer/) 下载安装，安装时选择 Server Only，设置 root 密码即可。安装后 MySQL 会注册为 Windows 服务自动启动。

**Ubuntu / Debian**

```bash
sudo apt update
sudo apt install mysql-server-8.0
sudo systemctl start mysql
sudo mysql_secure_installation     # 设置 root 密码
```

**安装后验证**

```bash
mysql -u root -p                   # 能连上即可
```

## 常见问题

### Docker MySQL 连接失败

确认容器已启动且健康检查通过：

```bash
docker compose ps    # 状态应为 healthy
docker compose logs  # 查看日志
```

### Rancher Desktop / Podman Desktop 安装后 docker 命令找不到

**Rancher Desktop**：CLI 工具安装在 `~/.rd/bin/`，需要加入 PATH：

```bash
echo 'export PATH="$HOME/.rd/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc
```

> Windows 用户：Rancher Desktop 安装时会自动配置 PATH，一般无需手动设置。

**Podman Desktop**：安装后提供的是 `podman` 命令，需要额外启用 Docker 兼容：

```bash
# macOS / Linux
brew install podman-compose
# 启用 docker CLI 兼容（Podman Desktop 设置中也可开启）
podman machine init
podman machine start
```

> Podman Desktop 设置中开启 **Docker Compatibility** 后可直接使用 `docker` / `docker compose` 命令。

### Docker 拉取镜像超时

国内网络访问 Docker Hub 可能超时，需要配置镜像加速。

**Rancher Desktop 用户**（配置在 VM 内部）：

```bash
rdctl shell sh -c 'cat > /etc/docker/daemon.json << EOF
{
  "min-api-version": "1.41",
  "features": {
    "containerd-snapshotter": true
  },
  "registry-mirrors": [
    "https://docker.1ms.run",
    "https://docker.xuanyuan.me"
  ]
}
EOF'

# 重启使配置生效
rdctl shutdown && rdctl start
```

**Podman Desktop 用户**（配置在 VM 内部）：

```bash
podman machine ssh sh -c 'cat >> /etc/containers/registries.conf << EOF

[[registry]]
location = "docker.io"

[[registry.mirror]]
location = "docker.1ms.run"

[[registry.mirror]]
location = "docker.xuanyuan.me"
EOF'

# 重启使配置生效
podman machine stop && podman machine start
```

**验证加速是否生效**：

```bash
# Rancher Desktop
docker info | grep -A3 "Registry Mirrors"

# Podman Desktop
podman info | grep -A5 "registry"
```
