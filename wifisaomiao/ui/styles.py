"""Textual CSS 样式 - 科技风"""

STYLES = """
Screen {
    background: #0a0a0f;
}

Header {
    background: #0d1117;
    color: #00f0ff;
    text-style: bold;
    dock: top;
    height: 1;
}

Footer {
    background: #0d1117;
    color: #8b949e;
}

TabbedContent {
    background: #0a0a0f;
    height: 1fr;
}

ContentSwitcher {
    background: #0a0a0f;
    height: 1fr;
}

TabPane {
    background: #0a0a0f;
    padding: 1 1;
    height: 1fr;
}

Tabs {
    background: #0d1117;
    dock: top;
    width: 100%;
}

Tab {
    color: #8b949e;
    background: #0d1117;
    padding: 0 2;
}

Tab:hover {
    color: #e6edf3;
}

Tab.-active {
    color: #00f0ff;
    text-style: bold;
}

Underline > .underline--bar {
    color: #30363d;
}

/* 通用面板 */
.panel {
    background: #161b22;
    border: solid #30363d;
    padding: 1 2;
    margin: 0 0 1 0;
}

.panel-title {
    color: #00f0ff;
    text-style: bold;
    padding: 0 1;
}

/* 指标卡片 */
.metric-card {
    background: #161b22;
    border: solid #30363d;
    padding: 1 2;
    height: auto;
    min-width: 20;
}

.metric-card:hover {
    border: solid #00f0ff;
}

.metric-value {
    color: #00f0ff;
    text-style: bold;
}

.metric-label {
    color: #8b949e;
}

/* 信号等级颜色类 */
.signal-excellent {
    color: #05ffa1;
}
.signal-good {
    color: #00f0ff;
}
.signal-fair {
    color: #fcee0a;
}
.signal-poor {
    color: #ff8800;
}
.signal-critical {
    color: #ff2a6d;
}

/* DataTable */
DataTable {
    background: #0d1117;
    height: 100%;
}

DataTable > .datatable--header {
    background: #161b22;
    color: #00f0ff;
    text-style: bold;
}

DataTable > .datatable--cursor {
    background: #1f2937;
    color: #e6edf3;
}

DataTable > .datatable--even-row {
    background: #0d1117;
}

DataTable > .datatable--odd-row {
    background: #0a0a0f;
}

/* Sparkline */
Sparkline {
    min-height: 2;
    margin: 0 0;
}

/* 仪表盘布局 */
.dashboard-top {
    height: auto;
    layout: horizontal;
}

.dashboard-info {
    width: 1fr;
    height: auto;
}

.dashboard-score {
    width: 35;
    height: auto;
}

.dashboard-metrics {
    height: auto;
    layout: horizontal;
}

.dashboard-metrics .metric-card {
    width: 1fr;
    margin: 0 1 0 0;
}

.dashboard-history {
    height: 12;
    background: #161b22;
    border: solid #30363d;
    padding: 0 1;
}

/* 信号分析面板 */
.signal-detail-row {
    layout: horizontal;
    height: auto;
}

.signal-detail-col {
    width: 1fr;
    height: auto;
}

/* 信道分析 */
.channel-charts {
    layout: horizontal;
    height: 1fr;
}

.channel-chart-box {
    width: 1fr;
    height: 100%;
    background: #161b22;
    border: solid #30363d;
    padding: 0;
}

.channel-recommend {
    height: auto;
    background: #161b22;
    border: solid #30363d;
    padding: 1 2;
}

/* 网络扫描 */
.scan-header {
    height: 3;
    background: #161b22;
    padding: 1 2;
    layout: horizontal;
}

.scan-table {
    height: 1fr;
}

.scan-detail {
    height: auto;
    background: #161b22;
    border: solid #30363d;
    padding: 1 2;
}

/* 健康报告 */
.report-header {
    layout: horizontal;
    height: auto;
}

.report-grade {
    width: 25;
    height: auto;
    background: #161b22;
    border: solid #30363d;
    padding: 1 2;
    content-align: center middle;
}

.report-scores {
    width: 1fr;
    height: auto;
    background: #161b22;
    border: solid #30363d;
    padding: 1 2;
    margin: 0 0 0 1;
}

.report-recommendations {
    height: auto;
    background: #161b22;
    border: solid #30363d;
    padding: 1 2;
    margin: 1 0 0 0;
}

/* 信号仪表盘组件 */
.gauge-container {
    height: auto;
    background: #161b22;
    border: solid #30363d;
    padding: 1 2;
    content-align: center middle;
}

/* 占位提示 */
.no-data {
    content-align: center middle;
    color: #484f58;
    text-style: italic;
    height: 100%;
    width: 100%;
}

/* ASCII Banner */
.ascii-banner {
    color: #00f0ff;
    text-style: bold;
    text-align: center;
    height: auto;
    padding: 0;
}

/* 通知栏 */
.status-bar {
    dock: bottom;
    height: 1;
    background: #0d1117;
    color: #8b949e;
    padding: 0 2;
}
"""
