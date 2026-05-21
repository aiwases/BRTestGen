<template>
  <div class="operationalize-rules-result">
    <div class="result-header">
      <h3>Operationalize rules</h3>
    </div>
    <div class="result-content" v-loading="detailStore.loading">
      <div v-if="detailStore.error" class="error-message">
        <el-alert type="error" :title="detailStore.error" show-icon />
      </div>
      <div v-else-if="detailStore.getOperationalizeRulesResult.length === 0" class="empty-message">
        <el-empty description="暂无数据" />
      </div>
      <div v-else>
        <div 
          v-for="(rule, index) in detailStore.getOperationalizeRulesResult" 
          :key="index" 
          class="rule-block"
          @click="openEditDialog(rule)"
        >
          <div class="rule-header">
            <div class="rule-info">
              <span class="rule-id">{{ rule.rule }}</span>
              <div class="info-item">
                <span class="info-label">focus:</span>
                <span class="rule-focus">{{ rule.focus }}</span>
              </div>
            </div>
            <div class="info-item">
              <span class="info-label">sourceId:</span>
              <span class="source-id">{{ rule.sourceId }}</span>
            </div>
          </div>
          <div class="rule-body">
            <!-- IF 部分 -->
            <div class="rule-section">
              <div 
                class="section-title" 
                @click="toggleCollapse(index, 'if')"
              >
                <div class="section-title-content">
                  <span class="section-title-text">IF</span>
                  <span class="section-title-count">({{ rule.if.length }})</span>
                </div>
                <span 
                  class="collapse-icon" 
                  :class="{ 'collapsed': getCollapsedState(index, 'if') }"
                >
                  ▼
                </span>
              </div>
              <div 
                class="conditions-container" 
                v-show="!getCollapsedState(index, 'if')"
              >
                <div 
                  v-for="(condition, condIndex) in rule.if" 
                  :key="`if-${condIndex}`"
                  class="condition-item"
                >
                  <span class="condition-field">{{ condition.field }}</span>
                  <span class="condition-operator">is</span>
                  <span class="condition-value">{{ condition.value }}</span>
                </div>
              </div>
            </div>
            
            <!-- THEN 部分 -->
            <div class="rule-section">
              <div 
                class="section-title" 
                @click="toggleCollapse(index, 'then')"
              >
                <div class="section-title-content">
                  <span class="section-title-text">THEN</span>
                  <span class="section-title-count">({{ rule.then.length }})</span>
                </div>
                <span 
                  class="collapse-icon" 
                  :class="{ 'collapsed': getCollapsedState(index, 'then') }"
                >
                  ▼
                </span>
              </div>
              <div 
                class="conditions-container" 
                v-show="!getCollapsedState(index, 'then')"
              >
                <div 
                  v-for="(condition, condIndex) in rule.then" 
                  :key="`then-${condIndex}`"
                  class="condition-item"
                >
                  <span class="condition-field">{{ condition.field }}</span>
                  <span class="condition-operator">is</span>
                  <span class="condition-value">{{ condition.value }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 编辑弹窗 -->
    <OperationalizeRulesResultEdit 
      v-model:visible="editDialogVisible" 
      :editing-rule="selectedRule"
      @save="handleSave"
    />
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue';
import { useRoute } from 'vue-router';
import { useDetailStore } from '@/store/detailStore';
import OperationalizeRulesResultEdit from '../edit/OperationalizeRulesResultEdit.vue';

// 获取路由参数
const route = useRoute();
const projectId = route.params.id as string;

// 使用store
const detailStore = useDetailStore();

// 折叠状态管理，使用Map来存储每个规则的if和then的折叠状态
const collapsedStates = ref(new Map());

// 编辑弹窗状态
const editDialogVisible = ref(false);
const selectedRule = ref<any>(null);

// 切换折叠状态
const toggleCollapse = (ruleIndex: number, section: 'if' | 'then') => {
  const key = `${ruleIndex}-${section}`;
  const currentState = collapsedStates.value.get(key) ?? true; // 默认折叠
  collapsedStates.value.set(key, !currentState);
};

// 获取折叠状态
const getCollapsedState = (ruleIndex: number, section: 'if' | 'then'): boolean => {
  const key = `${ruleIndex}-${section}`;
  return collapsedStates.value.get(key) ?? true; // 默认折叠
};

// 打开编辑弹窗
const openEditDialog = (rule: any) => {
  selectedRule.value = rule;
  editDialogVisible.value = true;
};

// 处理保存事件
const handleSave = (updatedRule: any) => {
  // 找到并更新detailStore中的数据
  const rules = detailStore.getOperationalizeRulesResult;
  const index = rules.findIndex(rule => rule.rule === updatedRule.rule);
  if (index !== -1) {
    rules[index] = updatedRule;
  }
};

// 组件挂载时获取数据
onMounted(async () => {
  if (projectId) {
    try {
      await detailStore.fetchOperationalizeRulesResult(projectId);
    } catch (error) {
      console.error('获取operationalize rules结果失败:', error);
    }
  }
});
</script>

<style scoped>
.operationalize-rules-result {
  min-height: 200px;
  display: flex;
  flex-direction: column;
  border: 1px solid #e4e7ed;
  border-radius: 4px;
  overflow: hidden;
  background-color: #ffffff;
}

.result-header {
  padding: 12px 16px;
  border-bottom: 1px solid #e4e7ed;
  background-color: #f5f7fa;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.result-actions {
  display: flex;
  gap: 8px;
}

.result-actions .el-button {
  padding: 4px 12px;
  font-size: 12px;
}

.result-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 500;
  color: #303133;
}

.result-content {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  background-color: #ffffff;
}

/* 规则块样式 */
.rule-block {
  margin-bottom: 20px;
  padding: 16px;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  background-color: #fafafa;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  transition: all 0.3s ease;
}

.rule-block:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  border-color: #409eff;
}

/* 规则头部样式 */
.rule-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e4e7ed;
  flex-wrap: wrap;
  gap: 12px;
}

.rule-info {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 6px;
}

.info-label {
  font-size: 13px;
  font-weight: 600;
  color: #909399;
  text-transform: capitalize;
}

.rule-id {
  font-size: 14px;
  font-weight: 600;
  color: #409eff;
  background-color: rgba(64, 158, 255, 0.1);
  padding: 2px 8px;
  border-radius: 4px;
}

.rule-focus {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  background-color: #f0f9ff;
  padding: 4px 12px;
  border-radius: 6px;
  border: 1px solid #409eff;
  box-shadow: 0 2px 4px rgba(64, 158, 255, 0.1);
}

.source-id {
  font-size: 13px;
  font-weight: 500;
  color: #67c23a;
  font-family: monospace;
  background-color: rgba(103, 194, 58, 0.1);
  padding: 4px 10px;
  border-radius: 4px;
  border: 1px solid #67c23a;
  box-shadow: 0 2px 4px rgba(103, 194, 58, 0.1);
}

/* 规则主体样式 */
.rule-body {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* 规则部分样式（IF/THEN） */
.rule-section {
  background-color: #ffffff;
  border: 1px solid #ebeef5;
  border-radius: 6px;
  padding: 12px;
}

.section-title {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
  padding-bottom: 6px;
  border-bottom: 1px solid #e4e7ed;
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  transition: all 0.3s ease;
  user-select: none;
}

.section-title:hover {
  color: #409eff;
  border-color: #c6e2ff;
}

.section-title-content {
  display: flex;
  align-items: center;
  gap: 6px;
}

.section-title-text {
  font-weight: 600;
  text-transform: uppercase;
}

.section-title-count {
  font-size: 12px;
  font-weight: 500;
  color: #909399;
  background-color: #f5f7fa;
  padding: 2px 8px;
  border-radius: 10px;
  border: 1px solid #ebeef5;
}

.collapse-icon {
  font-size: 10px;
  color: #909399;
  transition: transform 0.3s ease;
  display: inline-block;
  vertical-align: middle;
}

.collapse-icon.collapsed {
  transform: rotate(-90deg);
  color: #409eff;
}

/* 条件容器样式 */
.conditions-container {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

/* 条件项样式 */
.condition-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background-color: #f5f7fa;
  border: 1px solid #ebeef5;
  border-radius: 4px;
  transition: all 0.3s ease;
  cursor: pointer;
}

.condition-item:hover {
  background-color: #ecf5ff;
  border-color: #409eff;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.2);
}

.condition-field {
  font-size: 13px;
  font-weight: 600;
  color: #303133;
  background-color: #e6f7ff;
  padding: 2px 8px;
  border-radius: 4px;
  border: 1px solid #91d5ff;
}

.condition-operator {
  font-size: 13px;
  font-weight: 500;
  color: #909399;
  font-style: italic;
}

.condition-value {
  font-size: 13px;
  font-weight: 500;
  color: #303133;
  background-color: #f6ffed;
  padding: 2px 8px;
  border-radius: 4px;
  border: 1px solid #b7eb8f;
  flex: 1;
}

/* 错误和空数据样式 */
.error-message,
.empty-message {
  padding: 20px;
  text-align: center;
}

/* 自定义滚动条样式 */
.result-content::-webkit-scrollbar {
  width: 6px;
}

.result-content::-webkit-scrollbar-track {
  background: #f1f1f1;
}

.result-content::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.result-content::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .result-content {
    padding: 12px;
  }
  
  .rule-block {
    padding: 12px;
    margin-bottom: 16px;
  }
  
  .rule-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
  
  .rule-info {
    flex-direction: column;
    align-items: flex-start;
    gap: 6px;
  }
  
  .section-title {
    font-size: 13px;
  }
  
  .condition-item {
    padding: 6px 10px;
  }
  
  .condition-field,
  .condition-value {
    font-size: 12px;
  }
}
</style>