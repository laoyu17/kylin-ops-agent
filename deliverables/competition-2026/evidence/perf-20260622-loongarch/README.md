# 性能测试真机证据

- 主机：`win000k10091`
- 架构：`loongarch64`
- release：`/opt/kylin-ops-agent/releases/20260622140842-svc-restart`
- 数据库：`/var/lib/kylin-ops-agent/app.db`
- 生成时间：见 `perf-metrics.json.generated_at`

## 文件说明

- `perf-metrics.json`：由 `ops/bench/extract_perf_metrics.py` 在真机上只读提取生成。

## 复现命令

```bash
cd /home/vmuser/kylin-ops-agent-src
sudo -n python3 ops/bench/extract_perf_metrics.py \
  --resource-samples 20 \
  --resource-interval-sec 0.5 \
  --output /tmp/kylin-perf-metrics.json
```

脚本只输出统计指标，不输出鉴权值、模型服务密钥、prompt/response 原文或模型原始思维链。
