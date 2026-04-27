<template>
  <div class="page-layout">
    <AdminSidebar />

    <main class="main-content">
      <div class="page-header">
        <div>
          <h1>知识库</h1>
          <p class="page-subtitle">{{ docs.length }} 个文件已入库</p>
        </div>
        <label class="btn btn-primary" :class="{ disabled: uploading }" style="cursor:pointer">
          <span v-if="uploading" class="spin-icon">⟳</span>
          <svg v-else width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M17 8l-5-5-5 5M12 3v12"/></svg>
          {{ uploading ? '上传中…' : '上传文档' }}
          <input type="file" accept=".md" multiple style="display:none" @change="handleFileSelect" :disabled="uploading" />
        </label>
      </div>

      <!-- Upload drop zone -->
      <div
        class="drop-zone"
        :class="{ dragging }"
        @dragover.prevent="dragging = true"
        @dragleave="dragging = false"
        @drop.prevent="handleDrop"
      >
        <div class="drop-icon">
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" style="color:var(--text-tertiary)">
            <polyline points="16 16 12 12 8 16"/><line x1="12" y1="12" x2="12" y2="21"/>
            <path d="M20.39 18.39A5 5 0 0 0 18 9h-1.26A8 8 0 1 0 3 16.3"/>
          </svg>
        </div>
        <p class="drop-text">拖拽 Markdown 文件到此处，或 <span class="drop-link" @click="triggerUpload">点击选择</span></p>
        <p class="drop-hint">仅支持 .md 格式，单文件最大 10MB，支持批量上传</p>
      </div>

      <!-- File table -->
      <div v-if="docs.length > 0" class="file-table-wrap">
        <table class="file-table">
          <thead>
            <tr>
              <th>文件名</th>
              <th>上传时间</th>
              <th>状态</th>
              <th>切片数</th>
              <th>QA 对</th>
              <th style="width:60px"></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="doc in docs" :key="doc.id">
              <td class="filename-cell">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--text-tertiary);flex-shrink:0">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/>
                </svg>
                {{ doc.filename.replace('[Mock] ', '') }}
              </td>
              <td class="text-secondary">{{ formatDate(doc.uploaded_at) }}</td>
              <td>
                <span class="status-pill" :class="doc.status">
                  <span v-if="doc.status === 'processing'" class="spin-icon">⟳</span>
                  {{ statusLabel[doc.status] }}
                </span>
              </td>
              <td class="text-secondary">{{ doc.status === 'completed' ? doc.chunk_count : '—' }}</td>
              <td class="text-secondary">{{ doc.status === 'completed' ? doc.qa_pair_count : '—' }}</td>
              <td>
                <button class="btn-icon" style="color:var(--error)" @click="handleDelete(doc.id)" title="删除">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/>
                  </svg>
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-else class="empty-state">
        <p>暂无文档，请先上传 Markdown 文件</p>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import AdminSidebar from '@/components/AdminSidebar.vue'
import { knowledgeService } from '@/services/knowledgeService'
import type { KnowledgeDocument } from '@/types'

const docs = ref<KnowledgeDocument[]>([])
const dragging = ref(false)
const uploading = ref(false)

const statusLabel: Record<string, string> = {
  processing: '入库中',
  completed: '已入库',
  failed: '失败',
}

let refreshTimer: ReturnType<typeof setTimeout> | null = null

onMounted(() => fetchAndSchedule())
onUnmounted(() => { if (refreshTimer) clearTimeout(refreshTimer) })

async function fetchAndSchedule() {
  try {
    const res = await knowledgeService.list()
    docs.value = res.items
  } catch { /* ignore */ }

  if (refreshTimer) clearTimeout(refreshTimer)
  const hasProcessing = docs.value.some(d => d.status === 'processing')
  if (hasProcessing) {
    refreshTimer = setTimeout(() => fetchAndSchedule(), 2000)
  }
}

function formatDate(iso: string) {
  return iso.slice(0, 10)
}

function triggerUpload() {
  document.querySelector<HTMLInputElement>('input[type=file]')?.click()
}

async function uploadFiles(fileList: File[]) {
  const mdFiles = fileList.filter(f => f.name.endsWith('.md'))
  if (mdFiles.length === 0) { alert('仅支持 .md 格式'); return }
  if (mdFiles.length < fileList.length) alert(`已过滤 ${fileList.length - mdFiles.length} 个非 .md 文件`)

  uploading.value = true
  const results = await Promise.allSettled(mdFiles.map(f => knowledgeService.upload(f)))

  for (const r of results) {
    if (r.status === 'fulfilled') docs.value.unshift(r.value)
  }
  const failCount = results.filter(r => r.status === 'rejected').length
  if (failCount) alert(`${failCount} 个文件上传失败`)
  uploading.value = false

  fetchAndSchedule()
}

function handleFileSelect(e: Event) {
  const input = e.target as HTMLInputElement
  if (!input.files?.length) return
  uploadFiles(Array.from(input.files))
  input.value = ''
}

function handleDrop(e: DragEvent) {
  dragging.value = false
  if (!e.dataTransfer?.files?.length) return
  uploadFiles(Array.from(e.dataTransfer.files))
}

async function handleDelete(id: number) {
  if (!confirm('确认删除该文档及其所有切片和 QA 数据？')) return
  await knowledgeService.remove(id)
  docs.value = docs.value.filter(d => d.id !== id)
}
</script>

<style scoped>
.page-layout {
  display: flex;
  height: 100vh;
  background: var(--bg);
}
.main-content {
  flex: 1;
  padding: 36px 40px;
  overflow-y: auto;
  min-width: 0;
}

.page-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  margin-bottom: 28px;
}
.page-header h1 { margin-bottom: 4px; }
.page-subtitle { color: var(--text-secondary); font-size: 14px; }

.drop-zone {
  border: 1.5px dashed var(--border-strong);
  border-radius: var(--radius-lg);
  padding: 40px 24px;
  text-align: center;
  background: var(--surface);
  cursor: pointer;
  transition: all 0.15s;
  margin-bottom: 24px;
}
.drop-zone.dragging {
  border-color: var(--primary);
  background: var(--primary-surface);
}
.drop-icon { margin-bottom: 12px; }
.drop-text { font-size: 14px; color: var(--text-secondary); margin-bottom: 6px; }
.drop-link { color: var(--primary); cursor: pointer; font-weight: 500; }
.drop-hint { font-size: 12px; color: var(--text-tertiary); }

.file-table-wrap {
  background: var(--surface);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}
.file-table {
  width: 100%;
  border-collapse: collapse;
}
.file-table th {
  padding: 12px 16px;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-tertiary);
  text-align: left;
  border-bottom: 1px solid var(--border);
  background: var(--surface2);
  text-transform: uppercase;
  letter-spacing: 0.04em;
}
.file-table td {
  padding: 14px 16px;
  font-size: 14px;
  border-bottom: 1px solid var(--border);
}
.file-table tr:last-child td { border-bottom: none; }
.file-table tr:hover td { background: var(--surface2); }

.filename-cell {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 500;
  color: var(--text-primary);
}
.text-secondary { color: var(--text-secondary); }

.status-pill {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 2px 10px;
  border-radius: var(--radius-pill);
  font-size: 12px;
  font-weight: 500;
}
.status-pill.completed { background: var(--success-surface); color: #15803d; }
.status-pill.processing { background: var(--warning-surface); color: #92400e; }
.status-pill.failed { background: var(--error-surface); color: var(--error); }

.spin-icon {
  display: inline-block;
  animation: spin 1s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: var(--text-tertiary);
  font-size: 14px;
}
.btn.disabled {
  opacity: 0.6;
  pointer-events: none;
}
</style>
