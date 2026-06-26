---

# 2. Node.js环境部署手册

## 软件概述
Node.js是一个基于Chrome V8引擎的JavaScript运行环境，可用于构建高性能的网络应用，支持异步I/O和事件驱动模型，适用于Web服务、API开发、前端构建工具等场景。

## 环境说明及安装方式
### 适用的操作系统版本
| 操作系统版本 | 操作系统架构 |
| ---- | ---- |
| 银河麒麟服务器操作系统 V10 SP系列 | X86-64 / ARM64 |

### 安装方式
| 安装方式 | 推荐版本 |
| ---- | ---- |
| 二进制安装 | Node.js 16.x / 18.x / 20.x |
| NVM管理安装 | 多版本共存 |

## 安装与配置
### 二进制安装Node.js
1. 下载对应架构的Node.js包（推荐国内镜像）
```bash
wget https://npm.taobao.org/mirrors/node/v18.19.0/node-v18.19.0-linux-aarch64.tar.gz
```

2. 解压并配置
```bash
tar -zxvf node-v18.19.0-linux-aarch64.tar.gz -C /usr/local
mv /usr/local/node-v18.19.0-linux-aarch64 /usr/local/node
```

3. 配置环境变量
```bash
echo 'export NODE_HOME=/usr/local/node' >> /etc/profile
echo 'export PATH=$NODE_HOME/bin:$PATH' >> /etc/profile
source /etc/profile
```

4. 验证安装
```bash
node -v
npm -v
```

### NVM管理多版本
1. 安装NVM
```bash
wget -qO- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.7/install.sh | bash
source ~/.bashrc
```

2. 安装指定版本
```bash
nvm install 18.19.0
nvm alias default 18.19.0
```

## 环境测试
### 编写测试程序
创建`app.js`文件：
```javascript
const http = require('http');
const server = http.createServer((req, res) => {
    res.end('Node.js环境部署成功！');
});
server.listen(3000, () => {
    console.log('Server running at http://localhost:3000/');
});
```

### 运行测试
```bash
node app.js
```
访问`http://localhost:3000`可看到输出内容。

---