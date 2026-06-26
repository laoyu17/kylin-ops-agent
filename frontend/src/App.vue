<template>
  <div class="app-shell">
    <aside class="nav-rail">
      <div class="brand">
        <p class="eyebrow">Kylin V11</p>
        <h1>Ops Agent</h1>
        <p class="lede">A/B/C 决策链、审批卡片、执行时间线、证据抽屉与历史归档。</p>
      </div>
      <div class="view-list">
        <button
          v-for="view in views"
          :key="view.id"
          class="view-chip"
          :class="{ active: activeView === view.id }"
          @click="activeView = view.id"
        >
          <span>{{ view.label }}</span>
          <small>{{ view.caption }}</small>
        </button>
      </div>
      <div class="history-card">
        <p>历史任务</p>
        <strong class="mono">{{ tasks.length }}</strong>
        <span>已归档 / 进行中任务总数</span>
      </div>
    </aside>

    <main class="workspace">
      <section class="topbar">
        <div class="topbar-title">
          <h2>{{ current?.user_request || '尚未选择任务' }}</h2>
          <div class="run-indicator" :class="{ live: isRunning, waiting: isWaitingApproval }">
            <span v-if="isRunning || loadingTask" class="spinner" aria-hidden="true"></span>
            <span class="run-status">{{ humanStatus(current?.status) }}</span>
            <span v-if="liveStage" class="run-stage mono">正在：{{ liveStage.title }}</span>
            <span v-if="current?.llm_runs?.length" class="run-meta">· {{ current.llm_runs.length }} 次 LLM 调用</span>
          </div>
        </div>
        <div class="topbar-actions">
          <button class="ghost-btn" :disabled="loadingTask" @click="refreshTasks">刷新任务</button>
          <button class="primary-btn" :disabled="submitting" @click="submitTask">
            <span v-if="submitting" class="spinner" aria-hidden="true"></span>
            {{ submitting ? '提交中…' : '提交任务' }}
          </button>
        </div>
      </section>

      <section v-if="activeView === 'workbench'" class="card-grid">
        <article class="panel panel-wide">
          <header class="panel-head">
            <h3>自然语言运维请求</h3>
          </header>
          <textarea
            v-model="requestText"
            class="request-box"
            rows="5"
            placeholder="例如：帮我看看 journal 日志为何占满磁盘，并在合规前提下处理。"
          />
          <div class="badge-row">
            <span class="status-pill">{{ humanStatus(current?.status) }}</span>
            <span class="status-pill muted">{{ current?.scenario || 'pending' }}</span>
            <span class="status-pill muted">{{ current?.normalized_goal || 'waiting for agent A' }}</span>
          </div>
        </article>

        <article class="panel">
          <header class="panel-head">
            <h3>主机上下文</h3>
          </header>
          <div class="kv-grid">
            <div v-for="item in hostEntries" :key="item.key" class="kv-cell">
              <label>{{ hostLabel(item.key) }}</label>
              <p class="kv-val mono">{{ item.value }}</p>
            </div>
            <p v-if="!hostEntries.length" class="empty-hint">尚未采集主机上下文</p>
          </div>
        </article>

        <article class="panel">
          <header class="panel-head">
            <h3>LLM Runs</h3>
          </header>
          <div class="metric-list">
            <div v-for="run in current?.llm_runs || []" :key="run.call_id" class="metric-row">
              <strong>{{ run.agent }}</strong>
              <span class="mono">{{ run.node_name }}</span>
              <span class="mono">{{ run.model }}</span>
              <span class="status-tag" :class="{ ok: run.parse_status === 'OK', err: run.parse_status === 'ERROR' }">{{ run.parse_status }}</span>
            </div>
            <p v-if="!(current?.llm_runs || []).length" class="empty-hint">暂无调用记录</p>
          </div>
        </article>
      </section>

      <section v-else-if="activeView === 'approval'" class="card-grid">
        <article class="panel panel-wide">
          <header class="panel-head">
            <h3>Approval Gate</h3>
            <div v-if="needsApproval" class="approval-actions">
              <button class="primary-btn" :disabled="approving" @click="approve(true)">
                <span v-if="approving" class="spinner" aria-hidden="true"></span>批准
              </button>
              <button class="danger-btn" :disabled="approving" @click="approve(false)">拒绝</button>
            </div>
          </header>
          <div class="approval-meta">
            <div>
              <label>用户原始请求</label>
              <p>{{ current?.user_request || '-' }}</p>
            </div>
            <div>
              <label>风险等级</label>
              <p><span class="status-tag" :class="riskClass">{{ current?.approval_request?.risk_level || current?.current_review?.risk_level || '-' }}</span></p>
            </div>
            <div>
              <label>风险原因</label>
              <p>{{ current?.approval_request?.reason_summary || current?.current_review?.reason_summary || '-' }}</p>
            </div>
            <div>
              <label>影响范围</label>
              <p>{{ (current?.approval_request?.impact_scope || []).join(', ') || '-' }}</p>
            </div>
            <div>
              <label>回滚方案</label>
              <p>{{ current?.approval_request?.rollback_plan || current?.current_review?.rollback_plan || '-' }}</p>
            </div>
            <div>
              <label>审核意见</label>
              <p>{{ current?.current_review?.prompt_injection_notes || '无额外注入告警' }}</p>
            </div>
            <div class="approval-meta-wide">
              <label>绑定哈希 action_hash_digest</label>
              <p class="mono">{{ current?.approval_request?.action_hash_digest || '-' }}</p>
            </div>
          </div>
        </article>

        <article class="panel panel-wide">
          <header class="panel-head">
            <h3>审批动作清单</h3>
          </header>
          <div class="action-table">
            <div class="action-head">
              <span>Action</span>
              <span>Tool / Argv</span>
              <span>cwd</span>
              <span>run_as</span>
              <span>sudo</span>
              <span>effect</span>
              <span>impact</span>
            </div>
            <div
              v-for="action in current?.approval_request?.actions || current?.current_plan?.actions || []"
              :key="action.action_id"
              class="action-row"
            >
              <div class="cell-id">
                <strong class="mono">{{ action.action_id }}</strong>
                <small class="mono">{{ shortHash(action.hash) }}</small>
              </div>
              <span class="mono">{{ formatActionCommand(action) }}</span>
              <span class="mono">{{ action.cwd }}</span>
              <span class="mono">{{ action.run_as }}</span>
              <span>{{ action.requires_sudo ? 'yes' : 'no' }}</span>
              <span>{{ action.expected_effect }}</span>
              <span>{{ formatImpactScope(action.impact_scope) }}</span>
            </div>
          </div>
        </article>
      </section>

      <section v-else-if="activeView === 'timeline'" class="card-grid">
        <article class="panel panel-wide">
          <header class="panel-head">
            <h3>Audit + Execution Timeline</h3>
          </header>
          <div class="timeline">
            <div v-for="event in current?.latest_events || []" :key="event.event_id" class="timeline-item">
              <span class="timeline-stamp mono">{{ formatDate(event.created_at) }}</span>
              <div class="timeline-body">
                <strong>{{ event.title }}</strong>
                <p>{{ event.detail }}</p>
                <small class="mono">{{ event.event_type }} / {{ event.status }}</small>
              </div>
            </div>
            <p v-if="!(current?.latest_events || []).length" class="empty-hint">暂无时间线事件</p>
          </div>
        </article>

        <article class="panel">
          <header class="panel-head">
            <h3>审计摘要</h3>
          </header>
          <div v-if="current?.audit_summary" class="report">
            <div class="report-section">
              <label>最终状态</label>
              <p><span class="status-tag">{{ current.audit_summary.final_status }}</span></p>
            </div>
            <div class="report-section">
              <label>摘要</label>
              <p>{{ current.audit_summary.summary || '—' }}</p>
            </div>
            <div v-if="current.audit_summary.key_points?.length" class="report-section">
              <label>关键点</label>
              <ul><li v-for="(p, i) in current.audit_summary.key_points" :key="i">{{ p }}</li></ul>
            </div>
            <div v-if="current.audit_summary.evidence_refs?.length" class="report-section">
              <label>证据引用</label>
              <div class="chip-row">
                <span v-for="r in current.audit_summary.evidence_refs" :key="r" class="ref-chip mono">{{ r }}</span>
              </div>
            </div>
            <details class="raw-toggle">
              <summary>展开查看原文 JSON</summary>
              <pre class="detail-block">{{ pretty(current.audit_summary) }}</pre>
            </details>
          </div>
          <p v-else class="empty-hint">审计摘要尚未生成</p>
        </article>
      </section>

      <section v-else-if="activeView === 'evidence'" class="card-grid">
        <article class="panel">
          <header class="panel-head">
            <h3>Artifacts</h3>
          </header>
          <div class="link-list">
            <button
              v-for="artifact in current?.artifact_refs || []"
              :key="artifact.event_id"
              class="drawer-link evidence-item"
              @click="openArtifact(artifact.event_id)"
            >
              <span class="ev-title">{{ eventMap[artifact.event_id]?.title || '执行产物' }}</span>
              <span class="ev-meta mono">{{ eventMap[artifact.event_id]?.event_type || 'ARTIFACT' }} · {{ eventMap[artifact.event_id] ? formatDate(eventMap[artifact.event_id].created_at) : artifact.event_id }}</span>
            </button>
            <p v-if="!(current?.artifact_refs || []).length" class="empty-hint">暂无执行产物</p>
          </div>
        </article>

        <article class="panel">
          <header class="panel-head">
            <h3>Chunk References</h3>
          </header>
          <div class="link-list">
            <button
              v-for="(chunkId, idx) in ragRefs"
              :key="chunkId"
              class="drawer-link evidence-item"
              @click="openRagChunk(chunkId)"
            >
              <span class="ev-title">知识片段 {{ idx + 1 }}</span>
              <span class="ev-meta mono">{{ chunkId }}</span>
            </button>
            <p v-if="!ragRefs.length" class="empty-hint">暂无 RAG 引用</p>
          </div>
        </article>

        <article class="panel panel-wide">
          <header class="panel-head">
            <h3>User Report</h3>
          </header>
          <div v-if="current?.report" class="report">
            <div class="report-section">
              <label>结论</label>
              <p>{{ current.report.summary || '—' }}</p>
            </div>
            <div v-if="current.report.findings?.length" class="report-section">
              <label>根因 / 发现</label>
              <ul><li v-for="(f, i) in current.report.findings" :key="i">{{ f }}</li></ul>
            </div>
            <div v-if="current.report.actions_taken?.length" class="report-section">
              <label>已执行动作</label>
              <ul><li v-for="(a, i) in current.report.actions_taken" :key="i">{{ a }}</li></ul>
            </div>
            <div v-if="current.report.recommendations?.length" class="report-section">
              <label>后续建议</label>
              <ul><li v-for="(r, i) in current.report.recommendations" :key="i">{{ r }}</li></ul>
            </div>
            <div v-if="current.report.evidence_refs?.length || current.report.rag_refs?.length" class="report-section">
              <label>证据链</label>
              <div class="chip-row">
                <span v-for="r in current.report.evidence_refs" :key="r" class="ref-chip mono">{{ r }}</span>
                <span v-for="r in current.report.rag_refs" :key="r" class="ref-chip mono">{{ r }}</span>
              </div>
            </div>
            <p v-if="current.report.blocked_reason" class="blocked-note">阻断原因：{{ current.report.blocked_reason }}</p>
            <details class="raw-toggle">
              <summary>展开查看原文 JSON</summary>
              <pre class="detail-block">{{ pretty(current.report) }}</pre>
            </details>
          </div>
          <p v-else class="empty-hint">报告尚未生成</p>
        </article>
      </section>

      <section v-else class="card-grid">
        <article class="panel panel-wide">
          <header class="panel-head">
            <h3>Task History</h3>
          </header>
          <div class="history-table">
            <div class="action-head">
              <span>Task</span>
              <span>状态</span>
              <span>场景</span>
              <span>更新时间</span>
            </div>
            <button
              v-for="task in tasks"
              :key="task.id"
              class="history-row"
              :class="{ active: task.id === current?.id }"
              @click="selectTask(task.id)"
            >
              <strong class="mono">{{ task.id }}</strong>
              <span>{{ humanStatus(task.status) }}</span>
              <span>{{ task.scenario }}</span>
              <span class="mono">{{ formatDate(task.updated_at) }}</span>
            </button>
            <p v-if="!tasks.length" class="empty-hint">暂无历史任务</p>
          </div>
        </article>
      </section>
    </main>

    <el-drawer v-model="drawerOpen" :title="drawerTitle" size="45%">
      <pre class="detail-block">{{ drawerContent }}</pre>
    </el-drawer>
  </div>
</template>

<script setup>
import { computed, h, onBeforeUnmount, onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { openTaskStream, request } from './api/client'

const views = [
  { id: 'workbench', label: '任务工作台', caption: '提交请求与主机上下文' },
  { id: 'approval', label: '审批卡片页', caption: '风险、回滚与动作清单' },
  { id: 'timeline', label: '执行时间线', caption: 'SSE 驱动的实时链路' },
  { id: 'evidence', label: '证据抽屉', caption: '执行产物与 RAG 引用' },
  { id: 'history', label: '任务历史页', caption: '归档任务和审计结果' },
]

const STATUS_LABEL = {
  CREATED: '环境观察中',
  PLANNED: '已生成计划',
  REVIEWED: '安全审查完成',
  WAITING_APPROVAL: '等待人工审批',
  EXECUTING: '执行中',
  EXECUTED: '执行完成',
  REPORTING: '生成报告中',
  COMPLETED: '已完成',
  REVISE: '计划修订中',
  BLOCKED: '已阻断',
  FAILED: '失败',
}
const TERMINAL = new Set(['COMPLETED', 'FAILED', 'BLOCKED'])

const activeView = ref('workbench')
const requestText = ref('帮我看看系统磁盘为什么快满了，先排查再在审批后处理。')
const tasks = ref([])
const current = ref(null)
const drawerOpen = ref(false)
const drawerTitle = ref('')
const drawerContent = ref('')
const submitting = ref(false)
const approving = ref(false)
const loadingTask = ref(false)
let stream = null

const needsApproval = computed(() => current.value?.current_review?.needs_user_approval)
const isWaitingApproval = computed(() => current.value?.status === 'WAITING_APPROVAL')
const isRunning = computed(() => {
  const s = current.value?.status
  return !!s && !TERMINAL.has(s) && s !== 'WAITING_APPROVAL'
})
const liveStage = computed(() => {
  const events = current.value?.latest_events || []
  return events.length ? events[events.length - 1] : null
})
const hostEntries = computed(() => {
  const ctx = current.value?.host_context || {}
  return Object.entries(ctx).map(([key, value]) => ({
    key,
    value: typeof value === 'string' ? value : JSON.stringify(value, null, 2),
  }))
})
const eventMap = computed(() => {
  const map = {}
  for (const event of current.value?.latest_events || []) {
    map[event.event_id] = event
  }
  return map
})
const ragRefs = computed(() => current.value?.report?.rag_refs || current.value?.current_plan?.rag_chunk_ids || [])
const riskClass = computed(() => {
  const level = current.value?.approval_request?.risk_level || current.value?.current_review?.risk_level
  return { err: level === 'HIGH' || level === 'BLOCKED', ok: level === 'LOW' }
})

const HOST_LABEL = { system_overview: '系统概览', service_name: '目标服务' }
function hostLabel(key) {
  return HOST_LABEL[key] || key
}

function humanStatus(status) {
  return status ? (STATUS_LABEL[status] || status) : '空闲'
}

function shortHash(value) {
  return value ? `${value.slice(0, 12)}…` : '—'
}

function errText(err) {
  const message = err?.message || ''
  if (message.includes('token is not configured')) {
    return '未配置 API Token：请在 localStorage 设置 kylinAgentToken 或注入 VITE_KYLIN_AGENT_API_TOKEN。'
  }
  try {
    const parsed = JSON.parse(message)
    if (parsed?.detail) {
      return typeof parsed.detail === 'string' ? parsed.detail : JSON.stringify(parsed.detail)
    }
  } catch {
    // message is plain text, fall through
  }
  return message || '请求失败'
}

function pretty(value) {
  return value ? JSON.stringify(value, null, 2) : '-'
}

function formatActionCommand(action) {
  if (!action) {
    return '-'
  }
  if (action.tool_name === 'shell.run_readonly' || action.tool_name === 'shell.run_reviewed') {
    return `${action.tool_name} ${(action.tool_args?.argv || []).join(' ')}`
  }
  if (action.tool_name) {
    const payload = action.tool_args && Object.keys(action.tool_args).length ? JSON.stringify(action.tool_args) : ''
    return payload ? `${action.tool_name} ${payload}` : action.tool_name
  }
  return (action.argv || []).join(' ')
}

function formatImpactScope(scope) {
  return scope?.length ? scope.join(', ') : '-'
}

function formatDate(value) {
  return new Date(value).toLocaleString()
}

async function refreshTasks() {
  try {
    tasks.value = await request('/api/tasks')
  } catch (err) {
    ElMessage.error(errText(err))
  }
}

async function selectTask(taskId) {
  loadingTask.value = true
  try {
    current.value = await request(`/api/tasks/${taskId}`)
    attachStream(taskId)
  } catch (err) {
    ElMessage.error(errText(err))
  } finally {
    loadingTask.value = false
  }
}

function attachStream(taskId) {
  if (stream) {
    stream.close()
  }
  try {
    stream = openTaskStream(taskId, (detail) => {
      current.value = detail
    })
  } catch (err) {
    ElMessage.error(errText(err))
  }
}

async function submitTask() {
  if (!requestText.value.trim()) {
    ElMessage.warning('请输入运维请求内容')
    return
  }
  submitting.value = true
  try {
    const detail = await request('/api/tasks', {
      method: 'POST',
      body: JSON.stringify({ user_request: requestText.value }),
    })
    ElMessage.success('任务已提交，Agent 开始处理')
    await refreshTasks()
    await selectTask(detail.id)
  } catch (err) {
    ElMessage.error(errText(err))
  } finally {
    submitting.value = false
  }
}

async function approve(approved) {
  if (!current.value) {
    return
  }
  if (approved) {
    const actions = current.value?.approval_request?.actions || []
    const lines = actions.map((action) => `· ${formatActionCommand(action)}（${action.expected_effect}）`)
    const digest = current.value?.approval_request?.action_hash_digest
    const confirmed = await ElMessageBox.confirm(
      h('div', { style: 'white-space:pre-wrap;line-height:1.6' }, [
        `将批准以下 ${actions.length} 个动作并放行执行：\n`,
        lines.length ? lines.join('\n') : '（无动作明细）',
        `\n\n绑定哈希 ${shortHash(digest)}，确认这正是你审阅过的动作集？`,
      ]),
      '高危操作二次确认',
      { confirmButtonText: '确认批准', cancelButtonText: '取消', type: 'warning' },
    ).then(() => true).catch(() => false)
    if (!confirmed) {
      return
    }
  }
  approving.value = true
  try {
    await request(`/api/tasks/${current.value.id}/approval`, {
      method: 'POST',
      body: JSON.stringify({ actor: 'operator', approved }),
    })
    ElMessage.success(approved ? '已批准，任务进入执行' : '已拒绝该计划')
  } catch (err) {
    ElMessage.error(errText(err))
  } finally {
    approving.value = false
  }
}

async function openArtifact(eventId) {
  try {
    const blobs = await request(`/api/tasks/${current.value.id}/artifacts/${eventId}`)
    drawerTitle.value = `Artifact ${eventId}`
    drawerContent.value = JSON.stringify(blobs, null, 2)
    drawerOpen.value = true
  } catch (err) {
    ElMessage.error(errText(err))
  }
}

async function openRagChunk(chunkId) {
  try {
    const chunk = await request(`/api/rag/chunks/${chunkId}`)
    drawerTitle.value = chunkId
    drawerContent.value = JSON.stringify(chunk, null, 2)
    drawerOpen.value = true
  } catch (err) {
    ElMessage.error(errText(err))
  }
}

onMounted(async () => {
  await refreshTasks()
  if (tasks.value.length) {
    await selectTask(tasks.value[0].id)
  }
})

onBeforeUnmount(() => {
  if (stream) {
    stream.close()
  }
})
</script>
