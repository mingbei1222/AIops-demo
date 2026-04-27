<template>
  <div class="page-layout">
    <AdminSidebar />

    <main class="main-content">
      <div class="page-header">
        <div>
          <h1>数据统计</h1>
          <p v-if="stats" class="page-subtitle">{{ stats.period.start }} 至 {{ stats.period.end }}</p>
        </div>
        <div class="time-filter">
          <button
            v-for="f in timeFilters" :key="f.value"
            class="filter-btn"
            :class="{ active: timeRange === f.value }"
            @click="setTimeRange(f.value)"
          >{{ f.label }}</button>
        </div>
      </div>

      <template v-if="stats">
        <!-- Metric cards -->
        <div class="metrics-grid">
          <div class="metric-card highlight">
            <div class="metric-label">自助解决率</div>
            <div class="metric-value">{{ pct(stats.metrics.self_service_rate) }}</div>
            <div class="metric-sub">近30天目标 ≥ 70%</div>
          </div>
          <div class="metric-card">
            <div class="metric-label">总对话数</div>
            <div class="metric-value">{{ stats.metrics.total_conversations }}</div>
            <div class="metric-sub">包含所有状态</div>
          </div>
          <div class="metric-card">
            <div class="metric-label">工单总量</div>
            <div class="metric-value">{{ stats.metrics.total_tickets }}</div>
            <div class="metric-sub">转人工对话数</div>
          </div>
          <div class="metric-card">
            <div class="metric-label">平均处理时长</div>
            <div class="metric-value">{{ stats.metrics.avg_ticket_resolve_minutes }}<span class="metric-unit">分钟</span></div>
            <div class="metric-sub">已结束工单均值</div>
          </div>
        </div>

        <!-- Charts row -->
        <div class="charts-row">
          <!-- Bar chart: daily trend -->
          <div class="chart-card">
            <div class="chart-title">每日对话趋势</div>
            <div class="bar-chart">
              <div
                v-for="item in stats.daily_trend" :key="item.date"
                class="bar-group"
              >
                <div class="bar-wrap">
                  <div
                    class="bar conv-bar"
                    :style="{ height: barHeight(item.conversations, maxConvs) }"
                    :title="`对话: ${item.conversations}`"
                  />
                  <div
                    class="bar ticket-bar"
                    :style="{ height: barHeight(item.tickets, maxConvs) }"
                    :title="`工单: ${item.tickets}`"
                  />
                </div>
                <div class="bar-label">{{ item.date }}</div>
              </div>
            </div>
            <div class="chart-legend">
              <span class="legend-item"><span class="legend-dot" style="background:var(--primary)" />对话数</span>
              <span class="legend-item"><span class="legend-dot" style="background:var(--warning)" />工单数</span>
            </div>
          </div>

          <!-- Donut chart: category distribution -->
          <div class="chart-card">
            <div class="chart-title">工单分类分布</div>
            <div class="donut-wrap">
              <svg viewBox="0 0 120 120" class="donut-svg">
                <circle cx="60" cy="60" r="46" fill="none" stroke="var(--surface2)" stroke-width="16" />
                <circle
                  v-for="(seg, i) in donutSegments" :key="i"
                  cx="60" cy="60" r="46"
                  fill="none"
                  :stroke="seg.color"
                  stroke-width="16"
                  :stroke-dasharray="`${seg.dash} ${seg.gap}`"
                  :stroke-dashoffset="seg.offset"
                  stroke-linecap="butt"
                  transform="rotate(-90 60 60)"
                />
                <text x="60" y="57" text-anchor="middle" class="donut-center-num">{{ stats.metrics.total_tickets }}</text>
                <text x="60" y="70" text-anchor="middle" class="donut-center-label">工单</text>
              </svg>
            </div>
            <div class="donut-legend">
              <div
                v-for="(item, i) in stats.category_distribution" :key="item.category"
                class="donut-legend-item"
              >
                <span class="legend-dot" :style="{ background: donutColors[i] }" />
                <span class="legend-cat">{{ item.category }}</span>
                <span class="legend-count">{{ item.count }}</span>
                <span class="legend-pct">{{ pct(item.count / stats.metrics.total_tickets) }}</span>
              </div>
            </div>
          </div>
        </div>
      </template>

      <div v-else class="loading-state">加载中…</div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import AdminSidebar from '@/components/AdminSidebar.vue'
import { statsService } from '@/services/statsService'
import type { Statistics } from '@/types'

const stats = ref<Statistics | null>(null)
const timeRange = ref('30d')

const timeFilters = [
  { value: '7d', label: '近7天' },
  { value: '30d', label: '近30天' },
  { value: '90d', label: '近90天' },
]

const donutColors = ['#4338CA', '#34C759', '#FF9F0A', '#86868B']

onMounted(fetchStats)

async function fetchStats() {
  stats.value = await statsService.get()
}

async function setTimeRange(v: string) {
  timeRange.value = v
  await fetchStats()
}

function pct(v: number): string {
  return (v * 100).toFixed(1) + '%'
}

const maxConvs = computed(() =>
  Math.max(...(stats.value?.daily_trend.map(d => d.conversations) ?? [1]))
)

function barHeight(val: number, max: number): string {
  return Math.max(4, Math.round((val / max) * 100)) + 'px'
}

const circumference = 2 * Math.PI * 46

const donutSegments = computed(() => {
  if (!stats.value) return []
  const total = stats.value.category_distribution.reduce((s, d) => s + d.count, 0) || 1
  let cumulative = 0
  return stats.value.category_distribution.map((item, i) => {
    const frac = item.count / total
    const dash = frac * circumference
    const gap = circumference - dash
    const offset = -cumulative * circumference
    cumulative += frac
    return { dash, gap, offset, color: donutColors[i] }
  })
})
</script>

<style scoped>
.page-layout { display: flex; height: 100vh; background: var(--bg); }
.main-content { flex: 1; padding: 36px 40px; overflow-y: auto; min-width: 0; }

.page-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  margin-bottom: 28px;
}
.page-header h1 { margin-bottom: 4px; }
.page-subtitle { color: var(--text-secondary); font-size: 14px; }

.time-filter { display: flex; gap: 4px; background: var(--surface); border-radius: var(--radius-pill); padding: 3px; }
.filter-btn {
  padding: 6px 16px;
  border-radius: var(--radius-pill);
  border: none;
  background: transparent;
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  font-family: inherit;
  transition: all 0.15s;
}
.filter-btn.active { background: var(--dark); color: #fff; }

/* Metric cards */
.metrics-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}
.metric-card {
  background: var(--surface);
  border-radius: var(--radius-lg);
  padding: 22px 24px;
  box-shadow: var(--shadow-sm);
}
.metric-card.highlight {
  background: var(--dark);
  color: #fff;
}
.metric-label {
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--text-tertiary);
  margin-bottom: 10px;
}
.metric-card.highlight .metric-label { color: rgba(255,255,255,0.5); }
.metric-value {
  font-size: 36px;
  font-weight: 700;
  letter-spacing: -0.04em;
  color: var(--text-primary);
  line-height: 1.1;
  margin-bottom: 6px;
  display: flex;
  align-items: baseline;
  gap: 4px;
}
.metric-card.highlight .metric-value { color: #fff; }
.metric-unit { font-size: 16px; font-weight: 500; color: var(--text-secondary); letter-spacing: 0; }
.metric-card.highlight .metric-unit { color: rgba(255,255,255,0.5); }
.metric-sub { font-size: 12px; color: var(--text-tertiary); }
.metric-card.highlight .metric-sub { color: rgba(255,255,255,0.4); }

/* Charts */
.charts-row {
  display: grid;
  grid-template-columns: 1fr 380px;
  gap: 16px;
}
.chart-card {
  background: var(--surface);
  border-radius: var(--radius-lg);
  padding: 24px;
  box-shadow: var(--shadow-sm);
}
.chart-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 20px;
}

/* Bar chart */
.bar-chart {
  display: flex;
  align-items: flex-end;
  gap: 8px;
  height: 120px;
  margin-bottom: 12px;
}
.bar-group {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  height: 100%;
}
.bar-wrap {
  flex: 1;
  display: flex;
  align-items: flex-end;
  gap: 2px;
  width: 100%;
  justify-content: center;
}
.bar {
  width: 10px;
  border-radius: 4px 4px 0 0;
  transition: height 0.3s ease;
  min-height: 4px;
}
.conv-bar { background: var(--primary); opacity: 0.85; }
.ticket-bar { background: var(--warning); opacity: 0.85; }
.bar-label { font-size: 10px; color: var(--text-tertiary); white-space: nowrap; }

.chart-legend { display: flex; gap: 16px; }
.legend-item { display: flex; align-items: center; gap: 5px; font-size: 12px; color: var(--text-secondary); }
.legend-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }

/* Donut chart */
.donut-wrap {
  display: flex;
  justify-content: center;
  margin-bottom: 16px;
}
.donut-svg { width: 140px; height: 140px; }
.donut-center-num {
  font-size: 22px;
  font-weight: 700;
  fill: var(--text-primary);
  font-family: 'Inter', sans-serif;
}
.donut-center-label {
  font-size: 11px;
  fill: var(--text-tertiary);
  font-family: 'Inter', sans-serif;
}

.donut-legend { display: flex; flex-direction: column; gap: 8px; }
.donut-legend-item { display: flex; align-items: center; gap: 8px; }
.legend-cat { flex: 1; font-size: 13px; color: var(--text-secondary); }
.legend-count { font-size: 13px; font-weight: 600; color: var(--text-primary); min-width: 24px; text-align: right; }
.legend-pct { font-size: 12px; color: var(--text-tertiary); min-width: 40px; text-align: right; }

.loading-state { text-align: center; padding: 80px; color: var(--text-tertiary); }
</style>
