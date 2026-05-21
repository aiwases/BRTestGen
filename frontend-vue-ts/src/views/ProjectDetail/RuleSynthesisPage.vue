<template>
  <div class="project-detail-page">
    <!-- 页面顶部操作栏 -->
    <div class="page-header">
      <h2>Rule Synthesis</h2>
      <div class="page-actions">
        <StartRunButton :project-id="projectId" />
      </div>
    </div>
    
    <!-- 进度条组件 -->
    <ProgressBar status="stage3" :projectId="projectId" />
    
    <div class="document-detail-layout">
      <div class="left-panel">
        <AnnotationResult />
      </div>
      <div class="right-panel">
        <RuleSynthesisResult />
      </div>
    </div>
    
    <!-- 规则编辑区域 -->
    <div class="edit-section" v-if="selectedRuleId">
      <div class="edit-header">
        <h3>Edit Rule {{ selectedRuleId }}</h3>
        <div class="edit-controls">
          <el-button type="danger" size="small" @click="clearSelection">取消选择</el-button>
        </div>
      </div>
      
      <div class="edit-content">
        <div class="edit-tabs">
          <div class="tab-pane">
            <h4>Annotation Result Edit</h4>
            <AnnotationResultEdit :rule-id="selectedRuleId" />
          </div>
          <div class="tab-pane">
            <h4>Rule Synthesis Result Edit</h4>
            <RuleSynthesisResultEdit :rule-id="selectedRuleId" />
          </div>
        </div>
      </div>
    </div>
    
    <!-- 规则选择区域 -->
    <div class="rule-selection" v-if="availableRules.length > 0">
      <div class="selection-header">
        <h3>Select Rule to Edit</h3>
      </div>
      <div class="rule-list">
        <el-button 
          v-for="ruleId in availableRules" 
          :key="ruleId"
          type="primary" 
          size="small"
          :class="{ 'is-selected': selectedRuleId === ruleId }"
          @click="selectRule(ruleId)"
        >
          Rule {{ ruleId }}
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import ProgressBar from '@/components/ProgressBar.vue'
import AnnotationResult from '@/layouts/projectDetail/IntermediateResult/AnnotationResult.vue'
import RuleSynthesisResult from '@/layouts/projectDetail/IntermediateResult/RuleSynthesisResult.vue'
import StartRunButton from '@/layouts/projectDetail/StartRunButton.vue'
import AnnotationResultEdit from '@/layouts/projectDetail/edit/AnnotationResultEdit.vue'
import RuleSynthesisResultEdit from '@/layouts/projectDetail/edit/RuleSynthesisResultEdit.vue'
import { useDetailStore } from '@/store/detailStore'

const route = useRoute()
const projectId = route.params.id as string
const detailStore = useDetailStore()

// 规则选择状态
const selectedRuleId = ref<string>('')

// 计算可用的规则sourceId列表，使用规则的sourceId字段
const availableRules = computed(() => {
  // 从规则合成结果中提取唯一的sourceId
  const ruleSynthesisResult = detailStore.getRuleSynthesisResult
  // 使用Set确保sourceId唯一
  const uniqueSourceIds = new Set(ruleSynthesisResult.map(rule => rule.sourceId))
  return Array.from(uniqueSourceIds)
})

// 选择规则
const selectRule = (sourceId: string) => {
  selectedRuleId.value = sourceId
}

// 清除选择
const clearSelection = () => {
  selectedRuleId.value = ''
}

// 组件挂载时获取数据
onMounted(async () => {
  if (projectId) {
    try {
      await detailStore.fetchAnnotationResult(projectId)
      await detailStore.fetchRuleSynthesisResult(projectId)
    } catch (error) {
      console.error('获取数据失败:', error)
    }
  }
})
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

/* 左右分栏布局 */
.document-detail-layout {
  display: flex;
  gap: 20px;
  margin-top: 20px;
  height: calc(100vh - 200px);
}

/* 左侧原文面板 */
.left-panel {
  flex: 1;
  background-color: #fff;
  border-radius: 4px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

/* 右侧结果面板 */
.right-panel {
  flex: 1;
  background-color: #fff;
  border-radius: 4px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

/* 规则选择区域样式 */
.rule-selection {
  margin-top: 20px;
  padding: 16px;
  background-color: #ffffff;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.selection-header {
  margin-bottom: 12px;
}

.selection-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 500;
  color: #303133;
}

.rule-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.rule-list .el-button {
  margin-bottom: 8px;
}

.rule-list .el-button.is-selected {
  background-color: #67c23a;
  border-color: #67c23a;
}

/* 编辑区域样式 */
.edit-section {
  margin-top: 20px;
  padding: 16px;
  background-color: #ffffff;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.edit-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #e4e7ed;
}

.edit-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 500;
  color: #303133;
}

.edit-controls {
  display: flex;
  gap: 8px;
  align-items: center;
}

.edit-content {
  min-height: 300px;
}

/* 编辑标签页样式 */
.edit-tabs {
  display: flex;
  flex-direction: row;
  gap: 24px;
}

.tab-pane {
  flex: 1;
  background-color: #fafafa;
  padding: 16px;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  min-height: 400px;
  overflow-y: auto;
}

.tab-pane h4 {
  margin: 0 0 12px 0;
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  padding-bottom: 8px;
  border-bottom: 1px solid #e4e7ed;
  text-align: center;
}

/* 响应式布局 */
@media (max-width: 768px) {
  .document-detail-layout {
    flex-direction: column;
    height: auto;
  }
  
  .right-panel {
    width: 100%;
    margin-top: 20px;
  }
  
  .edit-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .edit-controls {
    width: 100%;
  }
  
  .rule-list {
    justify-content: center;
  }
  
  /* 小屏幕下编辑组件垂直显示 */
  .edit-tabs {
    flex-direction: column;
  }
  
  .tab-pane {
    min-height: 300px;
  }
}
</style>