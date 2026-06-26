# SDK 开发指南 3.0-4 正文内容整理
## 目录结构
- 4.1.8 容器模块
  - 4.1.8.1 KBackgroundGroup
  - 4.1.8.2 KButtonBox
  - 4.1.8.3 KColorComboBox
  - 4.1.8.4 KBaseFrame
  - 4.1.8.5 KComboBoxFrame
  - 4.1.8.6 KLineEditFrame
  - 4.1.8.7 KPushButtonFrame
  - 4.1.8.8 KRadioButtonFrame
  - 4.1.8.9 KSettingGroup
  - 4.1.8.10 KSliderFrame
  - 4.1.8.11 KSwitchButtonFrame
- 4.1.9 面包屑 KBreadCrumb
- 4.1.10 KCommentPanel
- 4.1.11 KListView
- 4.1.12 标签模块
  - 4.1.12.1 KTag
  - 4.1.12.2 KLabel
- 4.1.13 KTranslucentFloor
- 4.1.14 KDragWidget
- 4.1.15 KFileWidget
- 4.1.16 KAddButton
- 4.1.17 KFlowLayout
- 4.2 Wayland-helper
  - 4.2.1 WindowManager
  - 4.2.2 WindowInfo
  - 4.2.3 UkuiStyleHelper
- 4.3 应用通用功能模块
  - 4.3.1 日志模块
  - 4.3.2 系统相关模块
  - 4.3.3 d-bus 模块
  - 4.3.4 系统信息模块
- 5 基础开发 SDK
  - 5.1 日志模块
  - 5.2 定时器
  - 5.3 常用工具模块
  - 5.4 配置文件操作
  - 5.5 GSettings 配置
  - 5.6 埋点数据
  - 5.7 统一配置
- 6 系统安全 SDK
  - 6.1 桌面管控
    - 6.1.1 控制面板管控
    - 6.1.2 开始菜单管控
    - 6.1.3 桌面应用管控
    - 6.1.4 软件商店管控
    - 6.1.5 登录管控
    - 6.1.6 电源管控
    - 6.1.7 屏保管控
    - 6.1.8 任务栏管控
    - 6.1.9 壁纸管控
    - 6.1.10 水印管控

---

## 4.1.8 容器模块
### 4.1.8.1 KBackgroundGroup
**功能描述**：提供了一个用于存储部件的容器。

#### 添加一个 widget 控件（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void addWidget(QWidget* widget)` |
| 描述 | 添加一个 widget 控件 |
| 参数 | `widget` — 将 widget 添加到容器中 |
| 返回值 | 无 |
| 备注 | 无 |

#### 添加一个 widget list（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void addWidgetList(QList list)` |
| 描述 | 添加一个 widget list |
| 参数 | `list` — 将 list 中的 widget 逐个添加到容器中 |
| 返回值 | 无 |
| 备注 | 无 |

#### 删除一个指定 index 的 widget（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void removeWidget(int index)` |
| 描述 | 删除一个指定 index 的 widget |
| 参数 | `index` — 删除一个指定 index 的 widget |
| 返回值 | 无 |
| 备注 | 无 |

#### 删除一个 widget（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void removeWidget(QWidget* widget)` |
| 描述 | 删除一个 widget |
| 参数 | `widget` — 将 widget 从容器中删除 |
| 返回值 | 无 |
| 备注 | 无 |

#### 删除一个 widget list（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void removeWidgetList(QList list)` |
| 描述 | 删除一个 widget list |
| 参数 | `list` — 将 list 中的 widget 逐个删除 |
| 返回值 | 无 |
| 备注 | 无 |

#### 指定位置插入一个 widget（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void insertWidgetAt(int index, QWidget *widget)` |
| 描述 | 指定位置插入一个 widget |
| 参数 | `index` — 需要插入的 index；`widget` — 在 index 位置需要插入的 widget |
| 返回值 | 无 |
| 备注 | 无 |

#### 指定位置插入一个 widget list（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void insertWidgetList(int index, QList list)` |
| 描述 | 指定位置插入一个 widget list |
| 参数 | `index` — 从 index 位置开始插入；`list` — 从 index 位置开始，逐个添加 list 中的 widget |
| 返回值 | 无 |
| 备注 | 无 |

#### 设置 KBackgroundGroup 的圆角（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setBorderRadius(int radius)` |
| 描述 | 设置 KBackgroundGroup 的圆角 |
| 参数 | `radius` — 设置四个圆角半径 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取 KBackgroundGroup 的圆角（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `int borderRadius()` |
| 描述 | 获取 KBackgroundGroup 的圆角 |
| 参数 | 无 |
| 返回值 | `int` — 获取四个角的圆角半径 |
| 备注 | 无 |

#### 设置背景颜色（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setBackgroundRole(QPalette::ColorRole role)` |
| 描述 | 设置背景颜色 |
| 参数 | `role` — 设置背景色的 role |
| 返回值 | 无 |
| 备注 | 无 |

#### 返回背景颜色（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QPalette::ColorRole backgroundRole() const` |
| 描述 | 返回背景颜色 |
| 参数 | 无 |
| 返回值 | `QPalette::ColorRole` — 返回背景色的 role |
| 备注 | 无 |

#### 设置窗体是否可以响应三态（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setStateEnable(QWidget* widget, bool flag)` |
| 描述 | 设置窗体是否可以响应三态 |
| 参数 | `widget` — 指定 widget；`true` — widget 响应三态；`false` — widget 不响应三态 |
| 返回值 | 无 |
| 备注 | 无 |

#### 返回 widget 列表（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QList widgetList()` |
| 描述 | 返回 widget 列表 |
| 参数 | 无 |
| 返回值 | `QList` — 以列表的形式获取容器中所有的 widget |
| 备注 | 无 |

---

### 4.1.8.2 KButtonBox
**功能描述**：提供了一个按钮类容器。

#### 获取 KButtonBox 的布局类型（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `Qt::Orientation orientation()` |
| 描述 | 获取 KButtonBox 的布局类型 |
| 参数 | 无 |
| 返回值 | `Qt::Orientation` — 获取 KButtonBox 的布局类型 |
| 备注 | 无 |

#### 设置 KButtonBox 的布局类型（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setOrientation(Qt::Orientation orientation)` |
| 描述 | 设置 KButtonBox 的布局类型，包括水平类型和垂直类型 |
| 参数 | `orientation` — 设置 KButtonBox 的布局类型，包括水平类型和垂直类型 |
| 返回值 | 无 |
| 备注 | 无 |

#### 添加按钮（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void addButton(KPushButton *button, int i = -1)` |
| 描述 | 添加按钮 |
| 参数 | `button` — 需要添加到 buttonbox 的 button；`i` — 添加 button 的位置，默认按顺序添加 |
| 返回值 | 无 |
| 备注 | 无 |

#### 删除按钮（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void removeButton(KPushButton *button)` |
| 描述 | 删除按钮 |
| 参数 | `button` — 从 buttonbox 中删除按钮 |
| 返回值 | 无 |
| 备注 | 无 |

#### 按 id 删除指定按钮（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void removeButton(int i)` |
| 描述 | 按 id 删除指定按钮 |
| 参数 | `i` — 删除指定 id 的 button |
| 返回值 | 无 |
| 备注 | 无 |

#### 以列表形式向 KButtonBox 中添加按钮（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setButtonList(const QList &list)` |
| 描述 | 以列表形式向 KButtonBox 中添加按钮 |
| 参数 | `list` — 以列表形式向 KButtonBox 中添加按钮 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取 KButtonBox 中的按钮列表（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QList buttonList()` |
| 描述 | 获取 KButtonBox 中的按钮列表 |
| 参数 | 无 |
| 返回值 | `QList` — 获取 KButtonBox 中的按钮列表 |
| 备注 | 无 |

#### 设置 KButtonBox 首尾部分按钮的圆角（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setBorderRadius(int radius)` |
| 描述 | 设置 KButtonBox 首尾部分按钮的圆角 |
| 参数 | `radius` — 设置 buttonbox 的四角圆角半径 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取 KButtonBox 首尾部分按钮的圆角（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `int borderRadius()` |
| 描述 | 获取 KButtonBox 首尾部分按钮的圆角 |
| 参数 | 无 |
| 返回值 | `int` — 获取 KButtonBox 四个圆角半径 |
| 备注 | 无 |

#### 设置按钮 id（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setId(KPushButton *button, int id)` |
| 描述 | 设置按钮 id |
| 参数 | `button` — 指定要设置 id 的 button；`id` — 将指定 button 设置为指定 id |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取按钮 id（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `int id(KPushButton *button)` |
| 描述 | 获取按钮 id |
| 参数 | `button` — 指定按钮 button |
| 返回值 | `int` — 获取指定按钮的 id |
| 备注 | 无 |

#### 返回已选中的按钮（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `KPushButton* checkedButton()` |
| 描述 | 返回已选中的按钮 |
| 参数 | 无 |
| 返回值 | `KPushButton*` — 获取当前选中的按钮 |
| 备注 | 无 |

#### 通过按钮 id 获取按钮（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `KPushButton* button(int id)` |
| 描述 | 通过按钮 id 获取按钮 |
| 参数 | `id` — 指定 id |
| 返回值 | `KPushButton*` — 获取指定 id 的 button |
| 备注 | 无 |

#### 返回已选中按钮的 id（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `int checkedId()` |
| 描述 | 返回已选中按钮的 id |
| 参数 | 无 |
| 返回值 | `int` — 获取当前选中按钮的 id |
| 备注 | 无 |

#### 设置 KButtonBox 按钮间是否互斥（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setExclusive(bool)` |
| 描述 | 设置 KButtonBox 按钮间是否互斥 |
| 参数 | `true` — 互斥；`false` — 不互斥 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取 KButtonBox 按钮间是否互斥（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `bool exclusiv()` |
| 描述 | 获取 KButtonBox 按钮间是否互斥 |
| 参数 | 无 |
| 返回值 | `true` — 互斥；`false` — 不互斥 |
| 备注 | 无 |

#### 设置 KButtonBox 中的按钮是否可以选中（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setCheckable(bool flag)` |
| 描述 | 设置 KButtonBox 中的按钮是否可以选中 |
| 参数 | `true` — 可选中；`false` — 不可选中 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取 KButtonBox 中的按钮是否可以选中（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `bool isCheckable()` |
| 描述 | 获取 KButtonBox 中的按钮是否可以选中 |
| 参数 | 无 |
| 返回值 | `true` — 可选中；`false` — 不可选中 |
| 备注 | 无 |

#### 设置是否启动阴影效果（自 2.4 启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setShadow(bool flag)` |
| 描述 | 设置是否启动阴影效果（自 2.4 启用） |
| 参数 | `true` — 启动阴影效果；`false` — 未启动阴影效果 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取是否启用阴影效果（自 2.4 启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `bool shadow()` |
| 描述 | 获取是否启用阴影效果（自 2.4 启用） |
| 参数 | 无 |
| 返回值 | `true` — 启动阴影效果；`false` — 未启动阴影效果 |
| 备注 | 无 |

---

### 4.1.8.3 KColorComboBox
**功能描述**：可以选择容器中的任何颜色。

**数据结构**：
```cpp
enum ComboType
{
    Circle,
    RoundedRect
};
```

#### 以列表形式添加颜色选项（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setColorList(const QList &list)` |
| 描述 | 以列表形式添加颜色选项 |
| 参数 | `list` — 以列表形式添加颜色选项 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取颜色列表（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QList colorList()` |
| 描述 | 获取颜色列表 |
| 参数 | 无 |
| 返回值 | `QList` — 获取颜色列表 |
| 备注 | 无 |

#### 添加颜色列表（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void addColor(const QColor& color)` |
| 描述 | 添加颜色列表 |
| 参数 | `color` — 添加颜色列表 |
| 返回值 | 无 |
| 备注 | 无 |

#### 设置显示样式（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setComboType(const ComboType& type)` |
| 描述 | 设置显示样式 |
| 参数 | `type` — 设置显示样式 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取显示样式（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `ComboType comboType()` |
| 描述 | 获取显示样式 |
| 参数 | 无 |
| 返回值 | `ComboType` — 获取显示样式 |
| 备注 | 无 |

#### 设置 item 尺寸（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setPopupItemSize(const QSize &size)` |
| 描述 | 设置 item 尺寸 |
| 参数 | `size` — 设置 item 尺寸 |
| 返回值 | 无 |
| 备注 | 无 |

#### 返回 item 尺寸（自 2.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QSize popupItemSize()` |
| 描述 | 返回 item 尺寸 |
| 参数 | 无 |
| 返回值 | `QSize` — 返回 item 尺寸 |
| 备注 | 无 |

---

### 4.1.8.4 KBaseFrame
**功能描述**：基础容器，可基于此类实现其他容器模块，V11 自 3.0.1.0 启用。

**数据结构**：
```cpp
enum BorderRadiusStyle
{
    Top,
    None,
    Bottom,
    Around
};
```

#### 设置圆角风格
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setRadiusType(BorderRadiusStyle style);` |
| 描述 | 设置圆角风格 |
| 参数 | `style` — 需要设置的圆角风格 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取平板模式
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `bool getTabletMode()` |
| 描述 | 获取是否是平板模式 |
| 参数 | 无 |
| 返回值 | `true` — 是平板模式；`false` — 非平板模式 |
| 备注 | 无 |

#### 获取是否是一个容器 frame
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `bool isContainer()` |
| 描述 | 获取是否是一个容器 frame |
| 参数 | 无 |
| 返回值 | `true` — 是；`false` — 不是 |
| 备注 | 无 |

#### 设置该 frame 是否是一个容器 frame
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setContainer(bool b = false)` |
| 描述 | 设置该 frame 是否是一个容器 frame |
| 参数 | `true` — 是；`false` — 不是 |
| 返回值 | 无 |
| 备注 | 无 |

---

### 4.1.8.5 KComboBoxFrame
**功能描述**：创建一个带 QComboBox 的 Frame，V11 自 3.0.1.0 启用。

#### 获取 label
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `KLabel *titleLabel()` |
| 描述 | 获取 label |
| 参数 | 无 |
| 返回值 | `QLabel *` — label 指针 |
| 备注 | 无 |

#### 获取 layout
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QHBoxLayout* mainHLayout()` |
| 描述 | 获取 layout |
| 参数 | 无 |
| 返回值 | `QHBoxLayout *` — layout 指针 |
| 备注 | 无 |

#### 获取下拉框控件
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QComboBox* comboBox()` |
| 描述 | 获取下拉框控件 |
| 参数 | 无 |
| 返回值 | `QComboBox *` — QComboBox 指针 |
| 备注 | 无 |

---

### 4.1.8.6 KLineEditFrame
**功能描述**：创建一个带 QLineEdit 的 Frame，V11 自 3.0.1.0 启用。

#### 获取输入框控件
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QLineEdit *lineEdit()` |
| 描述 | 获取输入框 |
| 参数 | 无 |
| 返回值 | `QLineEdit *` — QLLineEdit 指针 |
| 备注 | 无 |

#### 获取 label
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `KLabel *titleLabel()` |
| 描述 | 获取 label |
| 参数 | 无 |
| 返回值 | `KLabel *` — label 指针 |
| 备注 | 无 |

#### 获取 layout
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QHBoxLayout *mainHLayout()` |
| 描述 | 获取 layout |
| 参数 | 无 |
| 返回值 | `QHBoxLayout *` — QHboxLayout 指针 |
| 备注 | 无 |

---

### 4.1.8.7 KPushButtonFrame
**功能描述**：创建一个带 KPushButton 的 Frame，V11 自 3.0.1.0 启用。

#### 获取按钮控件
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `KPushButton *pushButton()` |
| 描述 | 获取 pushbutton |
| 参数 | 无 |
| 返回值 | `KPushButton *` — KPushButton 指针 |
| 备注 | 无 |

#### 获取 label
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `KLabel* titleLabel` |
| 描述 | 获取 label |
| 参数 | 无 |
| 返回值 | `KLabel *` — KLabel 指针 |
| 备注 | 无 |

#### 获取 layout
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QHBoxLayout *mainHLayout()` |
| 描述 | 获取 layout |
| 参数 | 无 |
| 返回值 | `QHBoxLayout *` — QHBoxLayout 指针 |
| 备注 | 无 |

---

### 4.1.8.8 KRadioButtonFrame
**功能描述**：创建一个带 QButtonGroup 的 Frame，V11 自 3.0.1.0 启用。

#### 添加一个 id = id 的 QRadioButton 到 m_buttonGroup，并放到 radioLayout 中
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void addButton(QRadioButton *button, int id = -1, bool addStretch = false)` |
| 描述 | 添加一个 id = id 的 QRadioButton 到 m_buttonGroup，并放到 radioLayout 中 |
| 参数 | `button` — 需要添加的 button 指针；`id` — 需要插入的位置；`addStretch` — 是否 add stretch |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取 radio layout
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QHBoxLayout *radioHLayout()` |
| 描述 | 获取 radio layout |
| 参数 | 无 |
| 返回值 | `QHBoxLayout *` — QHBoxLayout 指针 |
| 备注 | 无 |

#### 获取 buttongroup
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QButtonGroup *buttonGroup()` |
| 描述 | 获取 buttongroup |
| 参数 | 无 |
| 返回值 | `QButtonGroup *` — QButtonGroup 指针 |
| 备注 | 无 |

#### 获取 label
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `KLabel *titleLabel()` |
| 描述 | 获取 label |
| 参数 | 无 |
| 返回值 | `KLabel *` — KLabel 指针 |
| 备注 | 无 |

#### 获取 layout
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QHBoxLayout* mainHLayout()` |
| 描述 | 获取 layout |
| 参数 | 无 |
| 返回值 | `QHBoxLayout *` — QHBoxLayout 指针 |
| 备注 | 无 |

---

### 4.1.8.9 KSettingGroup
**功能描述**：创建一个 Spacing 为 1 的垂直布局 Frame（V11 自 3.0.1.0 启用）。

#### 为 mainLayout 添加控件并更新圆角
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void addWidget(QFrame *item, bool autoUpdateShape = true, bool visible = true)` |
| 描述 | 为 mainLayout 添加控件并更新圆角 |
| 参数 | `item` — 需要添加的控件；`autoUpdateShape` — 是否自动更新 item 圆角样式；`visible` — 设置 item 是否可见 |
| 返回值 | 无 |
| 备注 | 无 |

#### 为 mainlayout 插入控件并更新圆角
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void insertWidget(int index, QFrame *item, bool autoUpdateShape = true, bool visible)` |
| 描述 | 为 mainlayout 插入控件并更新圆角 |
| 参数 | `index` — 插入的序号；`item` — 需要添加的控件；`autoUpdateShape` — 是否自动更新 item 圆角样式；`visible` — 设置 item 是否可见 |
| 返回值 | 无 |
| 备注 | 无 |

#### 为 mainlayout 移除控件并更新圆角
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void removeWidget(QWidget *w, bool autoUpdateShape = true)` |
| 描述 | 为 mainlayout 移除控件并更新圆角 |
| 参数 | `w` — 需要移除的控件；`autoUpdateShape` — 是否自动更新 item 圆角样式 |
| 返回值 | 无 |
| 备注 | 无 |

#### 更新圆角
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void updateShape()` |
| 描述 | 更新圆角 |
| 参数 | 无 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取 mainlayout
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QVBoxLayout *layout()` |
| 描述 | 获取 mainLayout |
| 参数 | 无 |
| 返回值 | `QVBoxLayout *` — QVBoxLayout 指针 |
| 备注 | 无 |

#### 设置最后一个 frame 的圆角风格
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setLastRadiusStyle(BorderRadiusStyle style)` |
| 描述 | 设置最后一个圆角风格 |
| 参数 | `style` — 需要设置的圆角风格 |
| 返回值 | 无 |
| 备注 | 无 |

#### 设置仅一个 frame 时的圆角风格
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setOneRadiusStyle(BorderRadiusStyle style)` |
| 描述 | 设置仅一个 frame 时的圆角风格 |
| 参数 | `style` — 需要设置的圆角风格 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取显示的子控件个数
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `int showItemCount()` |
| 描述 | 获取显示的子控件个数 |
| 参数 | 无 |
| 返回值 | `int` — 显示的子控件个数 |
| 备注 | 无 |

#### 移除并删除所有子控件
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void removeAndDeleteAllWidget()` |
| 描述 | 移除并删除所有子控件 |
| 参数 | 无 |
| 返回值 | 无 |
| 备注 | 无 |

---

### 4.1.8.10 KSliderFrame
**功能描述**：创建一个带 slider 的 frame（V11 自 3.0.1.0 启用）。

#### 获取 slider
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `KSlider *slider()` |
| 描述 | 获取 slider |
| 参数 | 无 |
| 返回值 | `KSlider *` — KSlider 指针 |
| 备注 | 无 |

#### 获取滑动条左侧 label
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QLabel *leftLabel()` |
| 描述 | 获取滑动条左侧 label |
| 参数 | 无 |
| 返回值 | `QLabel *` — QLabel 指针 |
| 备注 | 无 |

#### 获取滑动条右侧 label
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QLabel *rightLabel()` |
| 描述 | 获取滑动条右侧 label |
| 参数 | 无 |
| 返回值 | `QLabel *` — QLabel 指针 |
| 备注 | 无 |

#### 获取 label
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `KLabel *titleLabel` |
| 描述 | 获取 label |
| 参数 | 无 |
| 返回值 | `KLabel *` — KLabel 指针 |
| 备注 | 无 |

#### 获取 layout
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QHBoxLayout *mainHLayout()` |
| 描述 | 获取 layout |
| 参数 | 无 |
| 返回值 | `QHBoxLayout *` — QHBoxLayout 指针 |
| 备注 | 无 |

---

### 4.1.8.11 KSwitchButtonFrame
**功能描述**：创建一个带 KSwitchButton 的 frame（V11 自 3.0.1.0 启用）。

#### 设置提示文案
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setHintText(QString &hintText)` |
| 描述 | 设置提示文案 |
| 参数 | `hintText` — 需要设置的文本 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取 switchbutton
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `KSwitchButton *switchbutton()` |
| 描述 | 获取 kswitchbutton |
| 参数 | 无 |
| 返回值 | `KSwitchButton *` — KSwitchButton 指针 |
| 备注 | 无 |

#### 获取 label
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `KLabel *titleLabel()` |
| 描述 | 获取 label |
| 参数 | 无 |
| 返回值 | `KLabel *` — KLabel 指针 |
| 备注 | 无 |

#### 获取 layout
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QHBoxLayout *mainHLayout()` |
| 描述 | 获取 layout |
| 参数 | 无 |
| 返回值 | `QHBoxLayout *` — QHBoxLayout 指针 |
| 备注 | 无 |

---

## 4.1.9 面包屑 KBreadCrumb
**功能描述**：无边框的标签栏，可以添加文字和图标，支持点击和 hover 高亮。

**数据结构**：
```cpp
enum KBreadCrumbType
{
    FlatBreadCrumb,
    CubeBreadCrumb
};
```

#### 设置图标（自 1.2 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setIcon(const QIcon &icon);` |
| 描述 | 设置图标 |
| 参数 | `icon` — 需要设置给部件的 icon |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取图标（自 1.2 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QIcon icon() const;` |
| 描述 | 获取图标 |
| 参数 | 无 |
| 返回值 | `QIcon` — 获取控件的图标 |
| 备注 | 无 |

#### 获取 KBreadCrumb 是否为 flat 类型（自 1.2 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `bool isFlat() const;` |
| 描述 | 获取 KBreadCrumb 是否为 flat 类型 |
| 参数 | 无 |
| 返回值 | `true` — flat 类型；`false` — 不是 flat 类型 |
| 备注 | 无 |

#### 设置 KBreadCrumb 是否为 flat 类型（自 1.2 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setFlat(bool flat);` |
| 描述 | 设置 KBreadCrumb 是否为 flat 类型 |
| 参数 | `true` — flat 类型；`false` — 不是 flat 类型 |
| 返回值 | 无 |
| 备注 | 无 |

---

## 4.1.10 KCommentPanel
**数据结构**：
```cpp
enum StarLevel
{
    LevelZero = 0,
    LevelOne,
    LevelTwo,
    LevelThree,
    LevelFour,
    LevelFive
};
```

#### 设置图标（自 1.2 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setIcon(const QIcon&);` |
| 描述 | 设置图标 |
| 参数 | `QIcon` — 设置图标 |
| 返回值 | 无 |
| 备注 | 无 |

#### 设置评论时间（自 1.2 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setTime(const QString&);` |
| 描述 | 设置评论时间 |
| 参数 | `QString` — 设置评论的时间 |
| 返回值 | 无 |
| 备注 | 无 |

#### 设置评论名称（自 1.2 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setName(const QString&);` |
| 描述 | 设置评论名称 |
| 参数 | `QString` — 设置评论者的名称 |
| 返回值 | 无 |
| 备注 | 无 |

#### 设置评论内容（自 1.2 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setText(const QString&);` |
| 描述 | 设置评论内容 |
| 参数 | `QString` — 设置评论的内容 |
| 返回值 | 无 |
| 备注 | 无 |

#### 设置评论等级（自 1.2 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setGrade(StarLevel level);` |
| 描述 | 设置评论等级 |
| 参数 | `level` — 设置评论的等级 |
| 返回值 | 无 |
| 备注 | 无 |

---

## 4.1.11 KListView
**功能描述**：提供一个图片两行文字的显示效果，若只有一行文字，则对于 icon 居中显示，**已弃用**。

---

## 4.1.12 标签模块
### 4.1.12.1 KTag
**功能描述**：标签，分为默认和可关闭的两种。

**数据结构**：
```cpp
enum TagStyle
{
    HighlightTag,
    BoderTag,
    BaseBoderTag,
    GrayTag,
    IconTag (since 2.4)
};
```

#### 设置标签是否可以关闭（自 1.2 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setClosable(bool flag)` |
| 描述 | 设置标签是否可以关闭 |
| 参数 | `true` — 显示关闭按钮，可关闭；`false` — 隐藏关闭按钮，不可关闭 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取标签是否可以关闭（自 1.2 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `bool closable()` |
| 描述 | 获取标签是否可以关闭 |
| 参数 | 无 |
| 返回值 | `true` — 显示关闭按钮，可关闭；`false` — 隐藏关闭按钮，不可关闭 |
| 备注 | 无 |

#### 设置标签的文本（自 1.2 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setText(const QString &text)` |
| 描述 | 设置标签的文本 |
| 参数 | `text` — 设置文本 |
| 返回值 | 无 |
| 备注 | 无 |

#### 设置标签的样式（自 1.2 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setTagStyle(TagStyle style)` |
| 描述 | 设置标签的样式 |
| 参数 | `style` — 设置 tag 的样式 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取标签的样式（自 1.2 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `TagStyle tagStyle()` |
| 描述 | 获取标签的样式 |
| 参数 | 无 |
| 返回值 | `TagStyle` — 获取标签的样式 |
| 备注 | 无 |

#### 获取标签的文本（自 1.2 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QString text()` |
| 描述 | 获取标签的文本 |
| 参数 | 无 |
| 返回值 | `QString` — 获取标签的文本 |
| 备注 | 无 |

#### 设置半透明（自 2.4 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setTranslucent(bool flag)` |
| 描述 | 设置半透明 since 2.4 |
| 参数 | `true` — 启用半透明效果；`false` — 禁用半透明效果 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取是否启用半透明（自 2.4 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `bool translucent()` |
| 描述 | 获取是否启用半透明 since 2.4 |
| 参数 | 无 |
| 返回值 | `true` — 启用半透明；`false` — 禁用半透明 |
| 备注 | 无 |

#### 设置背景颜色（自 2.4 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setBackgroundColor(QColor color)` |
| 描述 | 设置背景颜色 |
| 参数 | `color` — 设置控件的背景颜色 |
| 返回值 | 无 |
| 备注 | 无 |

---

### 4.1.12.2 KLabel
**功能描述**：会显示省略文本的 label 以及存在一些特定样式，自 2.4 启用。

**数据结构**：
```cpp
enum KLabelType
{
    NormalType,
    DataType
};
```

#### 设置 label 类型（自 2.4 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setLabelType(KLabelType type = KLabelType::DataType)` |
| 描述 | 设置 label 类型 |
| 参数 | `type` — 设置 label 的类型 |
| 返回值 | 无 |
| 备注 | 无 |

#### 设置是否启用文本/图标高亮色（自 2.4 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setDateHightColor(bool flag)` |
| 描述 | 设置是否启用文本/图标高亮色 |
| 参数 | `true` — 启用高亮色；`false` — 禁用高亮色 |
| 返回值 | 无 |
| 备注 | 无 |

#### 设置图标 pixmap（自 2.4 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setPixmap(const QPixmap &pixmap)` |
| 描述 | 设置图标 pixmap |
| 参数 | `pixmap` — label 设置 pixmap |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取图标（自 2.4 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `const QPixmap *pixmap() const` |
| 描述 | 获取图标 |
| 参数 | 无 |
| 返回值 | `QPixmap` — 获取 label 的图标 |
| 备注 | 无 |

#### 是否启用自定义背景并设置自定义背景色（自 2.4 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setBackgroundColor(bool flag, QColor color = Qt::white)` |
| 描述 | 是否启用自定义背景并设置自定义背景色 |
| 参数 | `true` — 启用自定义背景色；`false` — 禁用自定义背景色；`color` — 自定义背景色的色值 |
| 返回值 | 无 |
| 备注 | 无 |

#### 设置圆角（自 2.4 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setBorderRadius(int bottomLeft, int topLeft, int topRight, int bottomRight);` |
| 描述 | 设置圆角 |
| 参数 | `bottomLeft` — 左下角圆角半径；`topLeft` — 左上角圆角半径；`topRight` — 右上角圆角半径；`bottomRight` — 右下角圆角半径 |
| 返回值 | 无 |
| 备注 | 无 |

#### 设置圆角（自 2.4 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setBorderRadius(int radius);` |
| 描述 | 设置圆角 |
| 参数 | `radius` — 设置圆角半径 |
| 返回值 | 无 |
| 备注 | 无 |

#### 设置字体颜色 colorRole（V11 自 3.0.1.0 启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setFontColorRole(QPalette::ColorRole role)` |
| 描述 | 设置字体颜色 colorRole |
| 参数 | `role` — QPalette::ColorRole |
| 返回值 | 无 |
| 备注 | 无 |

#### 设置三态是否开启（V11 自 3.0.1.0 启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setTristate(bool flag)` |
| 描述 | 设置三态是否开启 |
| 参数 | `flag` — 设置三态是否开启 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取三态是否开启（V11 自 3.0.1.0 启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `bool isTristate()` |
| 描述 | 获取三态是否开启 |
| 参数 | 无 |
| 返回值 | `true` — 开启；`false` — 未开启 |
| 备注 | 无 |

---

## 4.1.13 KTranslucentFloor
KTranslucentFloor，继承自 QFrame，提供一个毛玻璃底板，可以设置圆角以及是否添加阴影效果。自 1.2.0.12 版本启用。

#### 设置圆角半径（自 1.2.0.12 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setBorderRadious(int radious);` |
| 描述 | 设置圆角半径大小 |
| 参数 | `radious` — 设置圆角半径大小 |
| 返回值 | 无 |
| 备注 | 无 |

#### 返回圆角半径大小（自 1.2.0.12 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `int borderRadius();` |
| 描述 | 返回圆角半径大小 |
| 参数 | 无 |
| 返回值 | `int` — 获取圆角半径大小 |
| 备注 | 无 |

#### 设置是否显示阴影（自 1.2.0.12 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setShadow(bool flag);` |
| 描述 | 设置是否显示阴影 |
| 参数 | `true` — 启用阴影；`false` — 禁用阴影 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取是否显示阴影（自 1.2.0.12 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `bool shadow();` |
| 描述 | 获取是否显示阴影 |
| 参数 | 无 |
| 返回值 | `true` — 启用阴影；`false` — 禁用阴影 |
| 备注 | 无 |

#### 设置是否启用毛玻璃效果（自 2.0.0.0 启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setEnableBlur(bool flag);` |
| 描述 | 设置是否启用毛玻璃效果（自 2.0.0.0 启用） |
| 参数 | `true` — 启用毛玻璃效果；`false` — 禁用毛玻璃效果 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取是否已启用毛玻璃效果（自 2.0.0.0 启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `bool enableBlur();` |
| 描述 | 获取是否已启用毛玻璃效果（自 2.0.0.0 启用） |
| 参数 | 无 |
| 返回值 | `true` — 启用毛玻璃效果；`false` — 禁用毛玻璃效果 |
| 备注 | 无 |

#### 设置透明度（自 2.0.0.0 启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setOpacity(qreal opacity);` |
| 描述 | 设置透明度（自 2.0.0.0 启用） |
| 参数 | `opacity` — 设置控件透明度的值 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取透明度（自 2.0.0.0 启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `qreal opacity();` |
| 描述 | 获取透明度（自 2.0.0.0 启用） |
| 参数 | 无 |
| 返回值 | `qreal` — 获取当前透明度的值 |
| 备注 | 无 |

---

## 4.1.14 KDragWidget
**功能描述**：KDragWidget，继承自 QWidget，可以获取拖动进入控件或者选中的文件夹或文件的路径，提供获取设置图片的按钮，获取设置文本的 label，获取 filedialog 等接口，自 2.3.0.0 启用。

#### 返回设置图标的 button（自 2.3.0.0 启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `KPushbutton *iconButton();` |
| 描述 | 返回设置图标的 button，自 2.3.0.0 启用 |
| 参数 | 无 |
| 返回值 | `KPushbutton*` — 获取设置图标的 button |
| 备注 | 无 |

#### 返回设置文本的 label（自 2.3.0.0 启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QLabel *textlabel();` |
| 描述 | 返回设置文本的 label，自 2.3.0.0 启用 |
| 参数 | 无 |
| 返回值 | `QLabel*` — 返回设置文本的 label |
| 备注 | 无 |

#### 返回打开的文件对话框（自 2.3.0.0 启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `QFileDialog *fileDialog()` |
| 描述 | 返回打开的文件对话框，自 2.3.0.0 启用 |
| 参数 | 无 |
| 返回值 | `QFileDialog*` — 返回打开的文件对话框 |
| 备注 | 无 |

#### 将文件对话框中使用的过滤器设置为给定的过滤器（自 2.3.0.0 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setNameFilter(const QString &filter)` |
| 描述 | 将文件对话框中使用的过滤器设置为给定的过滤器，自 2.3.0.0 启用 |
| 参数 | `filter` — 将文件对话框中使用的过滤器设置为给定的过滤器 |
| 返回值 | 无 |
| 备注 | 无 |

#### 设置文件对话框中使用的过滤器（自 2.3.0.0 启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setNameFilters(const QString &filters)` |
| 描述 | 设置文件对话框中使用的过滤器，自 2.3.0.0 启用 |
| 参数 | `filters` — 设置文件对话框中使用的过滤器 |
| 返回值 | 无 |
| 备注 | 无 |

---

## 4.1.15 KFileWidget
**功能描述**：图片 + 两行文本的组合（自 2.4 启用）。

#### 设置主文本（自 2.4 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setMainText(QString str)` |
| 描述 | 设置主文本 |
| 参数 | `str` — 设置主文本 |
| 返回值 | 无 |
| 备注 | 无 |

#### 设置次文本（自 2.4 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setSubText(QString str)` |
| 描述 | 设置次级文本 |
| 参数 | `str` — 设置次级文本 |
| 返回值 | 无 |
| 备注 | 无 |

#### 设置图片（自 2.4 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setIcon(QIcon icon)` |
| 描述 | 设置图片 |
| 参数 | `icon` — 设置图片 |
| 返回值 | 无 |
| 备注 | 无 |

#### 获取左边栏 widget（自 2.4 版本启用）
| 属性 | 内容 |
|------|------|
| 子模块 | qt 控件扩展模块 |
| 接口类型 | C++ |
| 原型 | `void setBorderRadius(int radius)` |
| 描述 | 获取左边栏 widget |
| 参数 | 无 |