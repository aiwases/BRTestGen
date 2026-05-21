<template>
  <div class="project-detail-page">
    <!-- 页面顶部操作栏 -->
    <div class="page-header">
      <h2>Test Data Generation</h2>
      <div class="page-actions">
        <StartRunButton :projectId="projectId" />
      </div>
    </div>
    
    <!-- 进度条组件 -->
    <ProgressBar status="completed" :projectId="projectId" />
    
    <div class="document-detail-layout">
      <div class="right-panel">
        <CaseGenerationResult />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRoute } from 'vue-router'
import ProgressBar from '@/components/ProgressBar.vue'
import CaseGenerationResult from '@/layouts/projectDetail/IntermediateResult/CaseGenerationResult.vue'
import StartRunButton from '@/layouts/projectDetail/StartRunButton.vue'

const route = useRoute()
const projectId = route.params.id as string
</script>

<style scoped>
.project-detail-page {
  padding: 20px;
  min-height: calc(100vh - 64px);
  background-color: #f5f7fa;
}

/* 页面顶部样式 */
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 1px solid #e4e7ed;
}

.page-header h2 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.page-actions {
  display: flex;
  gap: 10px;
}

/* 单栏布局 */
.document-detail-layout {
  margin-top: 20px;
  height: calc(100vh - 200px);
}

.right-panel {
  width: 100%;
  height: 100%;
  background-color: white;
  border-radius: 4px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .document-detail-layout {
    height: auto;
  }
  
  .right-panel {
    height: 400px;
  }
}
</style>