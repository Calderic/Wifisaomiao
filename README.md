# Wifisaomiao

macOS WiFi 质量分析器 —— 一款基于 [Textual](https://github.com/Textualize/textual) 的赛博朋克风终端 TUI 应用，用于实时监测和分析 WiFi 网络质量。

![image-20260305111247934](https://files.seeusercontent.com/2026/03/05/7uKd/image-20260305111247934.png)

## 功能特性

- **仪表盘** — 一览当前连接状态、信号强度、SNR、传输速率等核心指标
- **信号分析** — 信号强度 / 噪声 / SNR 历史趋势图，综合质量评分（信号 40% + SNR 35% + PHY 15% + 信道宽度 10%）
- **信道分析** — 2.4GHz / 5GHz 信道占用可视化，同频 & 邻频干扰评估，智能推荐最佳信道
- **网络扫描** — 列出周围所有可见 WiFi 网络，支持按信号强度等排序
- **健康报告** — 综合评级（A+ ~ F）、安全评分、干扰系数、专业改善建议，支持导出为文本文件

## 环境要求

- **macOS**（依赖 `system_profiler SPAirPortDataType` 获取 WiFi 数据）
- Python 3.9+

## 安装

```bash
# 克隆仓库
git clone https://github.com/your-username/Wifisaomiao.git
cd Wifisaomiao

# 创建虚拟环境并安装依赖
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 使用

```bash
# 方式一
python run.py

# 方式二
python -m wifisaomiao
```

## 快捷键

| 按键 | 功能 |
|------|------|
| `r` | 手动刷新扫描 |
| `t` | 切换自动刷新间隔（3s / 5s / 10s / 关闭） |
| `s` | 切换网络列表排序方式 |
| `e` | 导出健康报告到文件 |
| `1`-`5` | 快速切换标签页 |
| `q` | 退出 |

## 项目结构

```
wifisaomiao/
├── app.py              # 主应用入口，标签页布局与快捷键绑定
├── theme.py            # 赛博朋克配色主题
├── data/
│   ├── models.py       # 数据模型（WifiNetwork, ScanResult 等）
│   ├── collector.py    # 异步调用系统命令采集原始数据
│   ├── parser.py       # 解析 system_profiler 输出
│   └── scanner.py      # 扫描协调器，管理缓存与历史
├── analysis/
│   ├── signal.py       # 信号质量评分算法
│   ├── channel.py      # 信道干扰分析与最佳信道推荐
│   ├── network.py      # 综合健康评分与改善建议
│   └── history.py      # 信号历史记录
└── ui/
    ├── styles.py       # TUI 样式表
    ├── dashboard.py    # 仪表盘面板
    ├── signal_panel.py # 信号分析面板
    ├── channel_panel.py# 信道分析面板
    ├── network_scan.py # 网络扫描面板
    ├── health_report.py# 健康报告面板
    └── widgets/        # 自定义组件（仪表盘卡片、信号仪表、信道图表等）
```

## 依赖

- [textual](https://github.com/Textualize/textual) >= 0.85.0 — TUI 框架
- [textual-plotext](https://github.com/Textualize/textual-plotext) >= 0.2.1 — 终端图表

## 许可证

MIT
