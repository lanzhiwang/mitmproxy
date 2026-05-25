import logging
import queue
import threading
from mitmproxy import http
from mitmproxy.addons import export


class HighPerfAutoCurlExporter:
    def __init__(self):
        self.output_file = "/export/exported_requests.sh"
        self.target_domain = ""

        # 1. 引入有界队列处理背压 (Backpressure)
        self.queue = queue.Queue(maxsize=50000)

        # [修复点] 将 running 改为 _is_working, 避免与 mitmproxy 的 running() 生命周期钩子冲突
        self._is_working = True

        # 2. 初始化 Bash 脚本
        with open(self.output_file, "w", encoding="utf-8") as f:
            f.write("#!/bin/bash\n")
            f.write("# High-Performance Auto-generated cURL commands by mitmproxy\n\n")

        # 3. 启动后台 I/O 守护线程
        self.worker_thread = threading.Thread(
            target=self._disk_writer_worker, daemon=True
        )
        self.worker_thread.start()

    def _disk_writer_worker(self):
        """
        后台独立线程, 专职负责磁盘 I/O.
        """
        with open(self.output_file, "a", encoding="utf-8") as f:
            # 检查新的标志位
            while self._is_working or not self.queue.empty():
                try:
                    item = self.queue.get(timeout=1.0)
                    f.write(item)
                    self.queue.task_done()
                except queue.Empty:
                    continue
                except Exception as e:
                    logging.error(f"[Disk I/O Error] 写入文件失败: {e}")

    def response(self, flow: http.HTTPFlow):
        # 域名过滤
        if self.target_domain and self.target_domain not in flow.request.pretty_host:
            return

        try:
            # 生成 cURL
            curl_cmd = export.curl_command(flow)
            record = f"# URL: {flow.request.url}\n# Status Code: {flow.response.status_code}\n{curl_cmd}\n\n"

            # 放入队列
            try:
                self.queue.put_nowait(record)
            except queue.Full:
                logging.warning(
                    f"I/O 队列已满 (50000)! 丢弃 cURL 导出以防止内存溢出: {flow.request.path}"
                )

        except Exception as e:
            logging.error(f"导出 cURL 解析失败: {e}")

    def done(self):
        """
        mitmproxy 的生命周期钩子: 在优雅退出时调用, 确保日志落盘.
        """
        logging.info("收到关闭信号, 正在等待残留日志落盘...")
        # 修改为新的标志位
        self._is_working = False
        self.worker_thread.join(timeout=5.0)
        logging.info("残留日志落盘完毕. ")


addons = [HighPerfAutoCurlExporter()]
