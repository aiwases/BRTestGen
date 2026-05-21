<template>
  <div class="progress-bar-container">
    <div class="progress-steps">
      <div 
        v-for="step in displaySteps" 
        :key="step.id"
        class="progress-step"
        :class="{ 
          'active': isStepActive(step.id),
          'completed': isStepCompleted(step.id)
        }"
      >
        <span class="step-number">{{ step.id }}</span>
        <span class="step-text">{{ step.text }}</span>
      </div>
    </div>
    <div v-if="loading" class="progress-loading">加载中...</div>
    <div v-if="error" class="progress-error">{{ error }}</div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useDetailStore } from '@/store/detailStore'
import { type ProjectStatus } from '@/api/detail'

// 组件属性
interface Props {
  status?: ProjectStatus
  projectId: number | string
  autoFetch?: boolean // 是否自动获取进度数据
}

const props = withDefaults(defineProps<Props>(), {
  status: 'ready',
  autoFetch: true
})

// 进度步骤定义
const progressSteps = [
  { id: 1, text: 'Ready', status: 'ready' },
  { id: 2, text: 'Filter rules', status: 'stage1' },
  { id: 3, text: 'Extract rule elements', status: 'stage2' },
  { id: 4, text: 'Assemble rules', status: 'stage3' },
  { id: 5, text: 'Operationalize rules', status: 'stage4' },
  { id: 6, text: 'Mine rule relations', status: 'stage5' },
  { id: 7, text: 'Test Data Generation', status: 'completed' }
]

// 使用store
const detailStore = useDetailStore()

// 本地状态
const loading = ref(false)
const error = ref<string | null>(null)

// 计算属性
const progressData = computed(() => detailStore.progress)

// 显示的步骤（始终使用本地定义的步骤名称）
const displaySteps = computed(() => {
  return progressSteps
})

// 检查步骤是否激活
const isStepActive = (stepId: number): boolean => {
  // 获取当前状态（优先使用store中的状态）
  const currentStatus = progressData.value?.status || props.status
  
  const stepMap: Record<ProjectStatus, number> = {
    ready: 1,
    stage1: 2,
    stage2: 3,
    stage3: 4,
    stage4: 5,
    stage5: 6,
    completed: 7,
    failed: 7
  }
  return stepId === (stepMap[currentStatus] || 1)
}

// 检查步骤是否已完成
const isStepCompleted = (stepId: number): boolean => {
  // 获取当前状态（优先使用store中的状态）
  const currentStatus = progressData.value?.status || props.status
  
  const stepMap: Record<ProjectStatus, number> = {
    ready: 1,
    stage1: 2,
    stage2: 3,
    stage3: 4,
    stage4: 5,
    stage5: 6,
    completed: 7,
    failed: 7
  }
  return stepId < (stepMap[currentStatus] || 1)
}

// 获取进度数据
const fetchProgress = async () => {
  if (!props.projectId) return
  
  loading.value = true
  error.value = null
  try {
    await detailStore.fetchProjectProgress(props.projectId)
  } catch (err: any) {
    error.value = err.response?.data?.message || "获取进度失败"
    console.error("获取进度失败:", err)
  } finally {
    loading.value = false
  }
}

// 监听项目ID变化
watch(() => props.projectId, (newId) => {
  if (newId && props.autoFetch) {
    fetchProgress()
  }
})

// 监听状态变化
watch(() => props.status, (newStatus) => {
  if (newStatus && props.projectId && props.autoFetch) {
    // 如果状态变化，可以选择更新进度
    // detailStore.updateProjectProgress(props.projectId, newStatus)
  }
})

// 组件挂载时获取进度
onMounted(() => {
  if (props.autoFetch) {
    fetchProgress()
  }
})

// 暴露方法
defineExpose({
  fetchProgress
})
</script>

<style scoped>
.progress-bar-container {
  width: 100%;
  margin: 20px 0;
  padding: 15px;
  background-color: #fafafa;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.progress-steps {
  display: flex;
  justify-content: space-between;
  margin-bottom: 10px;
}

.progress-step {
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  flex: 1;
}

.progress-step:not(:last-child)::after {
  content: '';
  position: absolute;
  top: 12px;
  left: 50%;
  width: calc(100% - 20px);
  height: 2px;
  background-color: #e6e6e6;
  z-index: 0;
}

.progress-step.completed:not(:last-child)::after {
  background-color: #67C23A;
}

.progress-step.active:not(:last-child)::after {
  background-color: #409EFF;
  width: calc(50% - 10px);
}

.step-number {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background-color: #e6e6e6;
  color: #909399;
  font-size: 12px;
  display: flex;
  justify-content: center;
  align-items: center;
  margin-bottom: 6px;
  transition: all 0.3s ease;
  position: relative;
  z-index: 1;
}

.step-text {
  font-size: 12px;
  color: #909399;
  transition: color 0.3s ease;
  text-align: center;
}

.progress-step.active .step-number {
  background-color: #409EFF;
  color: #fff;
  box-shadow: 0 0 0 3px rgba(64, 158, 255, 0.2);
}

.progress-step.active .step-text {
  color: #409EFF;
  font-weight: 500;
}

.progress-step.completed .step-number {
  background-color: #67C23A;
  color: #fff;
}

.progress-step.completed .step-text {
  color: #67C23A;
  font-weight: 500;
}

.progress-loading {
  text-align: center;
  font-size: 12px;
  color: #909399;
  margin-top: 10px;
}

.progress-error {
  text-align: center;
  font-size: 12px;
  color: #F56C6C;
  margin-top: 10px;
}
</style>