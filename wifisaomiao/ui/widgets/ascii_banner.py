"""ASCII 艺术 Logo"""

from textual.widgets import Static

BANNER = """[bold #00f0ff]
 ██╗    ██╗██╗███████╗██╗  ███████╗ █████╗  ██████╗ ███╗   ███╗██╗ █████╗  ██████╗
 ██║    ██║██║██╔════╝██║  ██╔════╝██╔══██╗██╔═══██╗████╗ ████║██║██╔══██╗██╔═══██╗
 ██║ █╗ ██║██║█████╗  ██║  ███████╗███████║██║   ██║██╔████╔██║██║███████║██║   ██║
 ██║███╗██║██║██╔══╝  ██║  ╚════██║██╔══██║██║   ██║██║╚██╔╝██║██║██╔══██║██║   ██║
 ╚███╔███╔╝██║██║     ██║  ███████║██║  ██║╚██████╔╝██║ ╚═╝ ██║██║██║  ██║╚██████╔╝
  ╚══╝╚══╝ ╚═╝╚═╝     ╚═╝  ╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚═╝     ╚═╝╚═╝╚═╝  ╚═╝ ╚═════╝
[/][dim #8b949e]                        WiFi 质量分析器 v1.0[/]
"""

BANNER_COMPACT = "[bold #00f0ff]◆ WIFISAOMIAO[/] [dim #8b949e]WiFi 质量分析器[/]"


class AsciiBanner(Static):
    """ASCII 艺术标题组件"""

    DEFAULT_CSS = """
    AsciiBanner {
        height: auto;
        text-align: center;
        padding: 0;
        color: #00f0ff;
    }
    """

    def __init__(self, compact: bool = False, **kwargs):
        content = BANNER_COMPACT if compact else BANNER
        super().__init__(content, markup=True, **kwargs)
