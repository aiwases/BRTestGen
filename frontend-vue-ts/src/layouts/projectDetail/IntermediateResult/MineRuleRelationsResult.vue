<template>
  <div class="mine-rule-relations-result">
    <div class="result-header">
      <h3>Mine rule relations</h3>
    </div>
    <div class="result-content" v-loading="detailStore.loading">
      <div v-if="detailStore.error" class="error-message">
        <el-alert type="error" :title="detailStore.error" show-icon />
      </div>
      <div v-else-if="detailStore.getRuleRelationResult.rules.length === 0" class="empty-message">
        <el-empty description="暂无数据" />
      </div>
      <div v-else>
        <div 
          v-for="rule in detailStore.getRuleRelationResult.rules" 
          :key="rule.rule" 
          class="rule-relation-block"
        >
          <!-- 规则头部 -->
          <div class="rule-header">
            <div class="rule-id-container">
              <span class="rule-id">{{ rule.rule }}</span>
            </div>
            <div class="rule-info">
              <div class="info-item">
                <span class="info-label">focus:</span>
                <span class="rule-focus">{{ rule.focus }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">sourceId:</span>
                <span class="source-id">{{ rule.sourceId }}</span>
              </div>
            </div>
          </div>
          
          <!-- 规则文本 -->
          <div class="rule-text">
            {{ rule.text }}
          </div>
          
          <!-- 规则关系 -->
          <div class="rule-relations">
            <!-- 前置规则 -->
            <div class="relation-section" v-if="rule.before && rule.before.length > 0">
              <div class="relation-title">
                <el-icon class="relation-icon"><ArrowLeft /></el-icon>
                <span>BEFORE</span>
              </div>
              <div class="relation-list">
                <div 
                  v-for="(beforeRule, index) in rule.before" 
                  :key="`before-${index}`"
                  class="relation-item"
                >
                  <span class="relation-rule-id">{{ beforeRule }}</span>
                  <span class="relation-text">{{ detailStore.getRuleRelationResult.ruleTextMap[beforeRule] || 'No text available' }}</span>
                </div>
              </div>
            </div>
            
            <!-- 后置规则 -->
            <div class="relation-section" v-if="rule.after && rule.after.length > 0">
              <div class="relation-title">
                <el-icon class="relation-icon"><ArrowRight /></el-icon>
                <span>AFTER</span>
              </div>
              <div class="relation-list">
                <div 
                  v-for="(afterRule, index) in rule.after" 
                  :key="`after-${index}`"
                  class="relation-item"
                >
                  <span class="relation-rule-id">{{ afterRule }}</span>
                  <span class="relation-text">{{ detailStore.getRuleRelationResult.ruleTextMap[afterRule] || 'No text available' }}</span>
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
import { onMounted } from 'vue';
import { useRoute } from 'vue-router';
import { useDetailStore } from '@/store/detailStore';
import { ArrowLeft, ArrowRight } from '@element-plus/icons-vue';

// 获取路由参数
const route = useRoute();
const projectId = route.params.id as string;

// 使用store
const detailStore = useDetailStore();

// 组件挂载时获取数据
onMounted(async () => {
  if (projectId) {
    try {
      await detailStore.fetchRuleRelationResult(projectId);
    } catch (error) {
      console.error('获取规则关系结果失败:', error);
    }
  }
});
</script>

<style scoped>
.mine-rule-relations-result {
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

/* 规则关系块样式 */
.rule-relation-block {
  margin-bottom: 24px;
  padding: 20px;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  background-color: #fafafa;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  transition: all 0.3s ease;
}

.rule-relation-block:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  border-color: #409eff;
}

/* 规则头部样式 */
.rule-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #e4e7ed;
  flex-wrap: wrap;
  gap: 12px;
}

.rule-id-container {
  flex: 0 0 auto;
}

.rule-id {
  font-size: 16px;
  font-weight: 700;
  color: #409eff;
  background-color: rgba(64, 158, 255, 0.1);
  padding: 6px 12px;
  border-radius: 6px;
  border: 1px solid #91d5ff;
  font-family: monospace;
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

.rule-focus {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  background-color: #f0f9ff;
  padding: 4px 12px;
  border-radius: 4px;
  border: 1px solid #409eff;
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
}

/* 规则文本样式 */
.rule-text {
  margin-bottom: 16px;
  padding: 12px;
  background-color: #ffffff;
  border: 1px solid #ebeef5;
  border-radius: 6px;
  font-size: 14px;
  line-height: 1.6;
  color: #303133;
  white-space: pre-wrap;
  word-break: break-word;
}

/* 规则关系样式 */
.rule-relations {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* 关系部分样式 */
.relation-section {
  background-color: #ffffff;
  border: 1px solid #ebeef5;
  border-radius: 6px;
  padding: 12px;
}

.relation-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
  padding-bottom: 6px;
  border-bottom: 1px solid #e4e7ed;
}

.relation-icon {
  font-size: 16px;
  color: #409eff;
}

/* 关系列表样式 */
.relation-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

/* 关系项样式 */
.relation-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 8px 12px;
  background-color: #f5f7fa;
  border: 1px solid #ebeef5;
  border-radius: 4px;
  transition: all 0.3s ease;
}

.relation-item:hover {
  background-color: #ecf5ff;
  border-color: #409eff;
}

.relation-rule-id {
  flex: 0 0 auto;
  font-size: 13px;
  font-weight: 600;
  color: #409eff;
  background-color: rgba(64, 158, 255, 0.1);
  padding: 2px 8px;
  border-radius: 4px;
  border: 1px solid #91d5ff;
  font-family: monospace;
  min-width: 120px;
  text-align: center;
}

.relation-text {
  flex: 1;
  font-size: 13px;
  color: #606266;
  line-height: 1.5;
  white-space: pre-wrap;
  word-break: break-word;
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
  
  .rule-relation-block {
    padding: 16px;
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
  
  .relation-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 6px;
  }
  
  .relation-rule-id {
    min-width: auto;
  }
  
  .rule-id {
    font-size: 14px;
  }
  
  .rule-text {
    font-size: 13px;
  }
  
  .relation-text {
    font-size: 12px;
  }
}
</style>