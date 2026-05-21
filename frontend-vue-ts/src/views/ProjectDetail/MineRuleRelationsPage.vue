<template>
  <div class="project-detail-page">
    <!-- 页面顶部操作栏 -->
    <div class="page-header">
      <h2>Mine Rule Relations</h2>
      <div class="page-actions">
        <StartRunButton :project-id="projectId" />
      </div>
    </div>
    
    <!-- 进度条组件 -->
    <ProgressBar status="stage5" :projectId="projectId" />
    
    <!-- 上下分栏布局 -->
    <div class="document-detail-layout">
      <!-- 下部分：图展示 -->
      <div class="bottom-panel">
        <GraphRuleRelationsResult />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import ProgressBar from '@/components/ProgressBar.vue'
import StartRunButton from '@/layouts/projectDetail/StartRunButton.vue'
import GraphRuleRelationsResult from '@/layouts/projectDetail/IntermediateResult/GraphRuleRelationsResult.vue'

const route = useRoute()
const projectId = computed(() => route.params.id as string)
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

/* 上下分栏布局 */
.document-detail-layout {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 180px);
  margin-top: 20px;
}

/* 下部分面板 - 图展示 */
.bottom-panel {
  background-color: #fff;
  border-radius: 4px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  height: 100%;
}

/* 响应式布局 */
@media (max-width: 768px) {
  .document-detail-layout {
    height: auto;
  }
  
  .bottom-panel {
    min-height: 500px;
  }
}
</style>