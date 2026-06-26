# 附录4：opt目录与Linux规范资源路径对照表
**更新时间**：2026-04-22

## 文档简介（Agent 渐进式阅读指引）
本文档为 Linux 系统 `/opt` 自定义目录与系统标准原生路径的**完整映射对照表**，按资源类型分层划分，结构为：自用资源 → 交互资源（图形桌面、跨桌面、国际化、显示、特殊组件）→ 核心组件类（系统服务、库、开发链、驱动、固件、证书、输入法等）。
- 快速查阅：直接跳转对应分类表格匹配路径；
- 完整落地：依次按「自用资源→freedesktop图形资源→系统核心组件」顺序逐条适配；
- 特殊规则：文档内包含架构通配符 `*`、多源路径合并、目录映射规则等补充注释，适配迁移、容器、自定义根目录等场景。

---

## 1. 自用资源
用途：应用程序私有数据

| 原有路径 | 兼容路径 |
| ---- | ---- |
| - | `/opt/appdata/<package_name>/` |

---

## 2. 交互资源
### 2.1 freedesktop类（图形相关资源）
#### 2.1.1 图形界面标准
| 详细子类 | 原有路径 | 兼容路径 |
| ---- | ---- | ---- |
| 应用入口 | `/usr/share/applications/` | `/opt/system/resource/applications/` |
| 菜单分类 | `/usr/share/desktop-directories/` | `/opt/system/resource/desktop-directories/` |
| 图标 | `/usr/share/icons/` | `/opt/system/resource/icons/` |
| 图标 | `/usr/share/pixmaps/` | `/opt/system/resource/pixmaps/` |
| 壁纸 | `/usr/share/backgrounds/` | `/opt/system/resource/backgrounds/` |
| 字体 | `/usr/share/fonts/` | `/opt/system/resource/fonts/` |
| MIME类型 | `/usr/share/mime/` | `/opt/system/resource/mime/` |
| 应用自启动 | `/etc/xdg/autostart/` | `/opt/system/conf/xdg/autostart/` |

#### 2.1.2 跨桌面兼容
| 详细子类 | 原有路径 | 兼容路径 |
| ---- | ---- | ---- |
| UI主题 | `/usr/share/themes/` | `/opt/system/resource/themes/` |
| UI主题 | `/usr/share/config/globaltheme/` | `/opt/system/resource/config/globaltheme/` |
| 声音主题 | `/usr/share/sounds/` | `/opt/system/resource/sounds/` |

#### 2.1.3 国际化支持
| 详细子类 | 原有路径 | 兼容路径 |
| ---- | ---- | ---- |
| 本地化资源 | `/usr/share/locale/` | `/opt/system/resource/locale/` |

#### 2.1.4 显示
| 详细子类 | 原有路径 | 兼容路径 |
| ---- | ---- | ---- |
| 显示管理器 | `/usr/share/xgreeters/` | `/opt/system/resource/xgreeters/` |

#### 2.1.5 其他资源
| 详细子类 | 原有路径 | 兼容路径 |
| ---- | ---- | ---- |
| 配置模板 | `/usr/share/config/` | `/opt/system/resource/config/` |
| 权限控制 | `/usr/share/polkit-1/` | `/opt/system/resource/polkit-1/` |

#### 2.1.6 非标准规范
> 注：`*` 代表本机架构

| 详细子类 | 原有路径 | 兼容路径 |
| ---- | ---- | ---- |
| KYLIN组件 | `/usr/share/kylin-*/` | `/opt/system/resource/kylin/kylin-*/` |
| UKUI组件 | `/usr/share/ukui-*/` | `/opt/system/resource/ukui/ukui-*/` |
| 桌面环境插件 | `/usr/lib/*-linux-gnu/peony-extensions/` | `/opt/system/lib/peony-extensions/` |
| 桌面环境插件 | `/usr/lib/*-linux-gnu/ukui-control-center/` | `/opt/system/lib/ukui-control-center/` |
| 桌面环境插件 | `/usr/lib/*-linux-gnu/ukui-menu/extensions/` | `/opt/system/lib/ukui-menu/extensions/` |
| 桌面环境插件 | `/usr/lib/*-linux-gnu/ukui-shortcut-plugins/` | `/opt/system/lib/ukui-shortcut-plugins/` |
| nss插件 | `/usr/lib/x86_64-linux-gnu/` | `/opt/system/lib/shared-libs/` |

---

### 2.2 核心组件类
#### 2.2.1 Systemd
| 原有路径 | 兼容路径 |
| ---- | ---- |
| `/usr/lib/systemd/` | `/opt/system/lib/systemd/` |

#### 2.2.2 DBus
> 说明：`/usr` 路径和 `/etc` 路径统一对应同一条 opt 兼容路径

| 详细子类 | 原有路径 | 兼容路径 |
| ---- | ---- | ---- |
| 服务 | `/usr/share/dbus-1/services/` | `/opt/system/resource/dbus-1/services/` |
| 服务 | `/usr/share/dbus-1/system-services/` | `/opt/system/resource/dbus-1/system-services/` |
| 安全 | `/usr/share/dbus-1/conf/` | `/opt/system/resource/dbus-1/conf/` |
| 安全 | `/usr/share/dbus-1/system.d/` 或 `/etc/dbus-1/system.d/` | `/opt/system/conf/dbus-1/system.d/` |
| 安全 | `/etc/dbus-1/session.d/` | `/opt/system/conf/dbus-1/session.d/` |

#### 2.2.3 GSettings
| 原有路径 | 兼容路径 |
| ---- | ---- |
| `/usr/share/glib-2.0/schemas/` | `/opt/system/resource/glib-2.0/schemas/` |

#### 2.2.4 开发工具链
> 注：`*` 代表本机架构

| 详细子类 | 原有路径 | 兼容路径 |
| ---- | ---- | ---- |
| 可执行文件 | `/usr/bin/` | `/opt/system/bin/` |
| 开发库 | `/usr/lib/` | `/opt/system/lib/shared-libs/` |
| 开发库 | `/usr/lib/*-linux-gnu/` | `/opt/system/lib/*-linux-gnu/` |
| 库加载路径配置 | `/etc/ld.so.conf.d/` | `/opt/system/conf/ld.so.conf.d/` |
| 计算软件栈 | `/usr/local/xxxvendors/` | `/opt/system/local/xxxvendors/` |

#### 2.2.5 Qt
| 详细子类 | 原有路径 | 兼容路径 |
| ---- | ---- | ---- |
| QML | `/usr/lib/x86_64-linux-gnu/qt5/qml/` | `/opt/system/lib/qt5/qml/` |

#### 2.2.6 驱动
> 映射规则：`/usr/share/cups/*` → `/opt/system/resource/cups/*`；`/usr/lib/cups/*` → `/opt/system/lib/cups/*`

| 详细子类 | 原有路径 | 兼容路径 |
| ---- | ---- | ---- |
| 通用驱动 | `/usr/lib/modules/` | `/opt/system/lib/modules/` |
| 打印驱动 | `/usr/share/cups/drv/` | `/opt/system/resource/cups/drv/` |
| 打印驱动 | `/usr/share/cups/mime/` | `/opt/system/resource/cups/mime/` |
| 打印驱动 | `/usr/share/cups/model/` | `/opt/system/resource/cups/model/` |
| 打印驱动 | `/usr/share/cups/ppd-updaters/` | `/opt/system/resource/ppd-updaters/` |
| 打印驱动 | `/usr/lib/cups/backend/` | `/opt/system/lib/cups/backend/` |
| 打印驱动 | `/usr/lib/cups/driver/` | `/opt/system/lib/cups/driver/` |
| 打印驱动 | `/usr/lib/cups/filter/` | `/opt/system/lib/cups/filter/` |

#### 2.2.7 固件
| 原有路径 | 兼容路径 |
| ---- | ---- |
| `/usr/lib/firmware` | `/opt/system/lib/firmware/` |

#### 2.2.8 密钥
| 原有路径 | 兼容路径 |
| ---- | ---- |
| `/usr/share/keyrings/` | `/opt/system/resource/keyrings/` |

#### 2.2.9 证书
| 原有路径 | 兼容路径 |
| ---- | ---- |
| `/usr/share/ca-certificates/` | `/opt/system/resource/ca-certificates/` |

#### 2.2.10 输入法
| 原有路径 | 兼容路径 |
| ---- | ---- |
| `/usr/share/fcitx/` | `/opt/system/resource/fcitx/` |

#### 2.2.11 udev配置
| 原有路径 | 兼容路径 |
| ---- | ---- |
| `/etc/udev/` | `/opt/system/conf/udev/rules.d/` |