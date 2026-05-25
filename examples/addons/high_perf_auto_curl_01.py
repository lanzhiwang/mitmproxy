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
        # 限制队列大小, 防止 I/O 写入速度慢于网络抓包速度时导致内存撑爆 (OOM)
        self.queue = queue.Queue(maxsize=50000)
        self.running = True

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
        利用操作系统的 Page Cache 和 Python 的缓冲区实现高效的批量写入.
        """
        # 保持文件句柄常开, 避免频繁 open/close 带来的额外开销
        with open(self.output_file, "a", encoding="utf-8") as f:
            while self.running or not self.queue.empty():
                try:
                    # 阻塞等待, 超时时间 1 秒用于让出 CPU 并检查 self.running 状态
                    item = self.queue.get(timeout=1.0)
                    f.write(item)
                    self.queue.task_done()

                    # 注意: 为了极致性能, 这里不手动调用 f.flush()
                    # 依赖 Python 底层的 Block Buffering (通常是 4KB 或 8KB 自动刷盘)
                except queue.Empty:
                    continue
                except Exception as e:
                    logging.error(f"[Disk I/O Error] 写入文件失败: {e}")

    def response(self, flow: http.HTTPFlow):
        # 域名或静态文件过滤, 降低无用计算
        if self.target_domain and self.target_domain not in flow.request.pretty_host:
            return

        try:
            # 这一步是 CPU bound, 在 asyncio 循环中执行极快, 不会阻塞
            curl_cmd = export.curl_command(flow)
            record = f"# URL: {flow.request.url}\n# Status Code: {flow.response.status_code}\n{curl_cmd}\n\n"

            # 核心: 非阻塞式放入队列 (put_nowait)
            try:
                self.queue.put_nowait(record)
            except queue.Full:
                # 极端情况下触发背压, 丢弃日志保全代理的可用性
                logging.warning(
                    f"I/O 队列已满 (50000)! 丢弃 cURL 导出以防止内存溢出: {flow.request.path}"
                )

        except Exception as e:
            logging.error(f"导出 cURL 解析失败: {e}")

    def done(self):
        """
        mitmproxy 的生命周期钩子: 在 mitmproxy 优雅退出时调用.
        保证队列中剩余的数据能被安全刷入磁盘.
        """
        logging.info("收到关闭信号, 正在等待残留日志落盘...")
        self.running = False
        self.worker_thread.join(timeout=5.0)  # 最多等待 5 秒收尾
        logging.info("残留日志落盘完毕. ")


addons = [HighPerfAutoCurlExporter()]
