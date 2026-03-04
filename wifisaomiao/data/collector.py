"""异步执行系统命令收集 WiFi 数据"""

import asyncio


async def collect_airport_data() -> str:
    """运行 system_profiler SPAirPortDataType 并返回原始输出"""
    try:
        proc = await asyncio.create_subprocess_exec(
            "system_profiler", "SPAirPortDataType",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=15.0)
        return stdout.decode("utf-8", errors="replace")
    except asyncio.TimeoutError:
        return ""
    except FileNotFoundError:
        return ""
    except Exception:
        return ""


async def collect_preferred_networks() -> list:
    """获取首选网络列表（可能包含真实 SSID）"""
    try:
        proc = await asyncio.create_subprocess_exec(
            "networksetup", "-listpreferredwirelessnetworks", "en0",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=5.0)
        lines = stdout.decode("utf-8", errors="replace").strip().split("\n")
        # 第一行是 "Preferred networks on en0:"，跳过
        return [line.strip() for line in lines[1:] if line.strip()]
    except Exception:
        return []
