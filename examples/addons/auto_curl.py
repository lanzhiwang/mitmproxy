import logging
from mitmproxy import http
from mitmproxy.addons import export


class AutoCurlExporter:
    def __init__(self):
        # 导出的目标 Bash 脚本文件
        self.output_file = "/export/exported_requests.sh"
        # 目标过滤域名(可选), 为空则捕获所有请求
        # 例如: self.target_domain = "api.example.com"
        self.target_domain = ""

        # 初始化输出文件, 写入 Shebang
        with open(self.output_file, "w", encoding="utf-8") as f:
            f.write("#!/bin/bash\n")
            f.write("# Auto-generated cURL commands by mitmproxy\n\n")

    def response(self, flow: http.HTTPFlow):
        """
        拦截 HTTP 响应事件.
        推荐挂载在 response 而不是 request 事件上.
        因为这样可以确保我们只导出真正发送成功(且服务端有响应)的完整请求.
        """
        # 1. 域名过滤: 防止操作系统后台的噪音流量污染我们的导出文件
        if self.target_domain and self.target_domain not in flow.request.pretty_host:
            return

        # 2. 静态资源过滤(可选): 排除常见的静态文件
        if flow.request.path.split("?")[0].endswith(
            (".js", ".css", ".png", ".jpg", ".webp", ".ico")
        ):
            return

        try:
            # 3. 核心: 调用 mitmproxy 内部的 export 工具直接生成 curl 命令
            curl_cmd = export.curl_command(flow)

            # 4. 追加写入到 shell 脚本中
            # 注: mitmproxy 底层是基于 asyncio 的, 单进程内追加写对于普通的抓包场景不会有冲突.
            with open(self.output_file, "a", encoding="utf-8") as f:
                f.write(f"# URL: {flow.request.url}\n")
                f.write(f"# Status Code: {flow.response.status_code}\n")
                f.write(curl_cmd + "\n\n")

            logging.info(f"已成功导出 cURL: {flow.request.path}")

        except Exception as e:
            # 当请求包含无法解析的流(Stream)等极端情况时可能会引发异常
            logging.error(f"导出 cURL 失败 ({flow.request.url}): {e}")


# mitmproxy 加载 Addon 的入口点
addons = [AutoCurlExporter()]
