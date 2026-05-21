<template>
  <div class="operationalize-rules-reference">
    <div class="reference-header">
      <h4>Assemble rules (过滤条件: {{ rulePrefix }})</h4>
    </div>
    <div class="reference-content" v-loading="detailStore.loading">
      <div v-if="detailStore.error" class="error-message">
        <el-alert type="error" :title="detailStore.error" show-icon />
      </div>
      <div v-else-if="filteredAssembleRules.length === 0" class="empty-message">
        <el-empty description="暂无匹配的Assemble rules" size="small" />
      </div>
      <div v-else>
        <div 
          v-for="rule in filteredAssembleRules" 
          :key="rule.rule" 
          class="rule-block"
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
              <div class="section-title">
                <div class="section-title-content">
                  <span class="section-title-text">IF</span>
                  <span class="section-title-count">({{ rule.if.length }})</span>
                </div>
              </div>
              <div class="conditions-container">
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
              <div class="section-title">
                <div class="section-title-content">
                  <span class="section-title-text">THEN</span>
                  <span class="section-title-count">({{ rule.then.length }})</span>
                </div>
              </div>
              <div class="conditions-container">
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
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import { useDetailStore } from '@/store/detailStore';

// 组件属性
interface Props {
  rule?: string;
}

const props = withDefaults(defineProps<Props>(), {
  rule: ''
});

// 获取路由参数
const route = useRoute();
const projectId = route.params.id as string;

// 使用store
const detailStore = useDetailStore();

// 计算规则前缀（前7位）
const rulePrefix = computed(() => {
  return props.rule.slice(0, 7);
});

// 过滤后的assemble rules
const filteredAssembleRules = computed(() => {
  if (!props.rule) {
    return [];
  }
  
  const assembleRules = detailStore.getRuleSynthesisResult;
  return assembleRules.filter(rule => rule.rule.startsWith(rulePrefix.value));
});

// 组件挂载时获取数据
onMounted(async () => {
  if (projectId) {
    try {
      await detailStore.fetchRuleSynthesisResult(projectId);
    } catch (error) {
      console.error('获取Assemble rules结果失败:', error);
    }
  }
});
</script>

<style scoped>
.operationalize-rules-reference {
  min-height: 150px;
  display: flex;
  flex-direction: column;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  overflow: hidden;
  background-color: #fafafa;
  margin-bottom: 16px;
}

.reference-header {
  padding: 8px 12px;
  border-bottom: 1px solid #e4e7ed;
  background-color: #f5f7fa;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.reference-header h4 {
  margin: 0;
  font-size: 14px;
  font-weight: 500;
  color: #303133;
}

.reference-content {
  max-height: 400px;
  overflow-y: auto;
  padding: 12px;
  background-color: #ffffff;
}

/* 规则块样式 */
.rule-block {
  margin-bottom: 12px;
  padding: 12px;
  border: 1px solid #ebeef5;
  border-radius: 6px;
  background-color: #ffffff;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
}

.rule-block:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  border-color: #409eff;
}

/* 规则头部样式 */
.rule-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  padding-bottom: 6px;
  border-bottom: 1px solid #e4e7ed;
  flex-wrap: wrap;
  gap: 8px;
}

.rule-info {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.info-label {
  font-size: 12px;
  font-weight: 600;
  color: #909399;
  text-transform: capitalize;
}

.rule-id {
  font-size: 12px;
  font-weight: 600;
  color: #409eff;
  background-color: rgba(64, 158, 255, 0.1);
  padding: 2px 6px;
  border-radius: 3px;
}

.rule-focus {
  font-size: 12px;
  font-weight: 600;
  color: #303133;
  background-color: #f0f9ff;
  padding: 2px 8px;
  border-radius: 4px;
  border: 1px solid #409eff;
  box-shadow: 0 1px 2px rgba(64, 158, 255, 0.1);
}

.source-id {
  font-size: 11px;
  font-weight: 500;
  color: #67c23a;
  font-family: monospace;
  background-color: rgba(103, 194, 58, 0.1);
  padding: 2px 6px;
  border-radius: 3px;
  border: 1px solid #67c23a;
  box-shadow: 0 1px 2px rgba(103, 194, 58, 0.1);
}

/* 规则主体样式 */
.rule-body {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

/* 规则部分样式（IF/THEN） */
.rule-section {
  background-color: #fafafa;
  border: 1px solid #ebeef5;
  border-radius: 4px;
  padding: 8px;
}

.section-title {
  font-size: 12px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
  padding-bottom: 4px;
  border-bottom: 1px solid #e4e7ed;
  display: flex;
  align-items: center;
}

.section-title-content {
  display: flex;
  align-items: center;
  gap: 4px;
}

.section-title-text {
  font-weight: 600;
  text-transform: uppercase;
}

.section-title-count {
  font-size: 10px;
  font-weight: 500;
  color: #909399;
  background-color: #f5f7fa;
  padding: 1px 6px;
  border-radius: 8px;
  border: 1px solid #ebeef5;
}

/* 条件容器样式 */
.conditions-container {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

/* 条件项样式 */
.condition-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 8px;
  background-color: #ffffff;
  border: 1px solid #ebeef5;
  border-radius: 3px;
  transition: all 0.3s ease;
  cursor: pointer;
  font-size: 12px;
}

.condition-item:hover {
  background-color: #ecf5ff;
  border-color: #409eff;
  box-shadow: 0 1px 4px rgba(64, 158, 255, 0.2);
}

.condition-field {
  font-size: 11px;
  font-weight: 600;
  color: #303133;
  background-color: #e6f7ff;
  padding: 1px 6px;
  border-radius: 3px;
  border: 1px solid #91d5ff;
}

.condition-operator {
  font-size: 11px;
  font-weight: 500;
  color: #909399;
  font-style: italic;
}

.condition-value {
  font-size: 11px;
  font-weight: 500;
  color: #303133;
  background-color: #f6ffed;
  padding: 1px 6px;
  border-radius: 3px;
  border: 1px solid #b7eb8f;
  flex: 1;
}

/* 错误和空数据样式 */
.error-message,
.empty-message {
  padding: 12px;
  text-align: center;
  font-size: 12px;
}

/* 自定义滚动条样式 */
.reference-content::-webkit-scrollbar {
  width: 4px;
}

.reference-content::-webkit-scrollbar-track {
  background: #f1f1f1;
}

.reference-content::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 2px;
}

.reference-content::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .reference-content {
    padding: 8px;
  }
  
  .rule-block {
    padding: 8px;
    margin-bottom: 8px;
  }
  
  .rule-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 6px;
  }
  
  .rule-info {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }
  
  .section-title {
    font-size: 11px;
  }
  
  .condition-item {
    padding: 3px 6px;
  }
  
  .condition-field,
  .condition-value {
    font-size: 10px;
  }
}
</style>