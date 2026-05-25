import logging
import queue
import threading
from mitmproxy import http
from mitmproxy.addons import export


class HighPerfAutoCurlExporter:
    def __init__(self):
        self.output_file = "/export/exported_requests.sh"
        self.target_domain = ""
        self.queue = queue.Queue(maxsize=50000)
        self._is_working = True

        # 初始化 Bash 脚本
        with open(self.output_file, "w", encoding="utf-8") as f:
            f.write("#!/bin/bash\n")
            f.write("# High-Performance Auto-generated cURL commands by mitmproxy\n\n")

        self.worker_thread = threading.Thread(
            target=self._disk_writer_worker, daemon=True
        )
        self.worker_thread.start()

    def _disk_writer_worker(self):
        with open(self.output_file, "a", encoding="utf-8") as f:
            while self._is_working or not self.queue.empty():
                try:
                    item = self.queue.get(timeout=1.0)
                    f.write(item)
                    self.queue.task_done()
                except queue.Empty:
                    # [关键修复点]: 当队列为空(抓包出现间隙/空闲)时, 立刻将内存里的 curl 命令刷入磁盘!
                    # 这样你就能实时看到文件内容被更新, 且不会影响高并发时的写入性能.
                    f.flush()
                    continue
                except Exception as e:
                    logging.error(f"[Disk I/O Error] 写入文件失败: {e}")

    def response(self, flow: http.HTTPFlow):
        # 过滤非目标流量
        if self.target_domain and self.target_domain not in flow.request.pretty_host:
            return

        try:
            # 核心: 调用内置导出模块提取 curl
            curl_cmd = export.curl_command(flow)
            record = f"# URL: {flow.request.url}\n# Status Code: {flow.response.status_code}\n{curl_cmd}\n\n"

            try:
                self.queue.put_nowait(record)
            except queue.Full:
                logging.warning(f"I/O 队列已满! 丢弃 cURL: {flow.request.path}")

        except Exception as e:
            logging.error(f"导出 cURL 解析失败: {e}")

    def done(self):
        logging.info("收到关闭信号, 正在等待残留日志落盘...")
        self._is_working = False
        self.worker_thread.join(timeout=5.0)
        logging.info("残留日志落盘完毕. ")


addons = [HighPerfAutoCurlExporter()]
