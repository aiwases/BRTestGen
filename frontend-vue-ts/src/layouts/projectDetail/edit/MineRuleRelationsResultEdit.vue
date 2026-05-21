<template>
  <div class="mine-rule-relations-result-edit">
    <div class="edit-header">
      <h3>Edit rule relations</h3>
      <div class="header-actions">
        <el-button type="primary" @click="saveChanges" :loading="saving">保存修改</el-button>
        <el-button @click="cancelEdit">取消编辑</el-button>
      </div>
    </div>
    <div class="edit-content" v-loading="detailStore.loading">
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
                <el-input 
                  v-model="rule.focus" 
                  placeholder="Enter focus" 
                  size="small"
                  class="input-focus"
                />
              </div>
              <div class="info-item">
                <span class="info-label">sourceId:</span>
                <el-input 
                  v-model="rule.sourceId" 
                  placeholder="Enter sourceId" 
                  size="small"
                  class="input-source-id"
                />
              </div>
            </div>
          </div>
          
          <!-- 规则文本 -->
          <div class="rule-text-edit">
            <el-input 
              v-model="rule.text" 
              placeholder="Enter rule text" 
              type="textarea" 
              :rows="3"
              resize="vertical"
              class="textarea-rule-text"
            />
          </div>
          
          <!-- 规则关系 -->
          <div class="rule-relations">
            <!-- 前置规则 -->
            <div class="relation-section" v-if="true">
              <div class="relation-title">
                <el-icon class="relation-icon"><ArrowLeft /></el-icon>
                <span>BEFORE</span>
                <el-button type="primary" size="small" @click="addRelation(rule, 'before')">添加</el-button>
              </div>
              <div class="relation-list">
                <div 
                  v-for="(beforeRule, index) in rule.before" 
                  :key="`before-${index}`"
                  class="relation-item"
                >
                  <el-select 
                    v-model="rule.before[index]" 
                    placeholder="Select rule"
                    size="small"
                    class="select-relation-rule"
                  >
                    <el-option 
                      v-for="optionRule in allRuleIds" 
                      :key="optionRule" 
                      :label="optionRule" 
                      :value="optionRule"
                    />
                  </el-select>
                  <el-button type="danger" size="small" @click="removeRelation(rule, 'before', index)">删除</el-button>
                </div>
                <div v-if="!rule.before || rule.before.length === 0" class="empty-relation">
                  <el-empty description="暂无前置规则" size="small" />
                </div>
              </div>
            </div>
            
            <!-- 后置规则 -->
            <div class="relation-section" v-if="true">
              <div class="relation-title">
                <el-icon class="relation-icon"><ArrowRight /></el-icon>
                <span>AFTER</span>
                <el-button type="primary" size="small" @click="addRelation(rule, 'after')">添加</el-button>
              </div>
              <div class="relation-list">
                <div 
                  v-for="(afterRule, index) in rule.after" 
                  :key="`after-${index}`"
                  class="relation-item"
                >
                  <el-select 
                    v-model="rule.after[index]" 
                    placeholder="Select rule"
                    size="small"
                    class="select-relation-rule"
                  >
                    <el-option 
                      v-for="optionRule in allRuleIds" 
                      :key="optionRule" 
                      :label="optionRule" 
                      :value="optionRule"
                    />
                  </el-select>
                  <el-button type="danger" size="small" @click="removeRelation(rule, 'after', index)">删除</el-button>
                </div>
                <div v-if="!rule.after || rule.after.length === 0" class="empty-relation">
                  <el-empty description="暂无后置规则" size="small" />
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
import { onMounted, computed, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useDetailStore } from '@/store/detailStore';
import { ArrowLeft, ArrowRight } from '@element-plus/icons-vue';
import { ElMessage } from 'element-plus';

// 获取路由参数
const route = useRoute();
const router = useRouter();
const projectId = route.params.id as string;

// 使用store
const detailStore = useDetailStore();

// 编辑状态
const saving = ref(false);

// 计算所有规则ID，用于下拉选择
const allRuleIds = computed(() => {
  return detailStore.getRuleRelationResult.rules.map(rule => rule.rule);
});

// 添加关系
const addRelation = (rule: any, type: 'before' | 'after') => {
  if (!rule[type]) {
    rule[type] = [];
  }
  // 添加一个空规则ID作为默认值
  rule[type].push('');
};

// 删除关系
const removeRelation = (rule: any, type: 'before' | 'after', index: number) => {
  if (rule[type] && rule[type].length > index) {
    rule[type].splice(index, 1);
  }
};

// 保存修改
const saveChanges = async () => {
  saving.value = true;
  try {
    // 这里需要调用API保存修改后的结果
    // 目前detailStore中没有提供保存规则关系结果的方法，需要根据实际情况添加
    console.log('保存规则关系结果:', detailStore.getRuleRelationResult.rules);
    // 模拟保存成功
    setTimeout(() => {
      saving.value = false;
      ElMessage.success('保存成功');
    }, 1000);
  } catch (error) {
    console.error('保存规则关系结果失败:', error);
    ElMessage.error('保存失败');
    saving.value = false;
  }
};

// 取消编辑
const cancelEdit = () => {
  // 重置所有修改
  // 这里可以重新获取数据或直接返回
  router.back();
};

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
.mine-rule-relations-result-edit {
  min-height: 200px;
  display: flex;
  flex-direction: column;
  border: 1px solid #e4e7ed;
  border-radius: 4px;
  overflow: hidden;
  background-color: #ffffff;
}

.edit-header {
  padding: 12px 16px;
  border-bottom: 1px solid #e4e7ed;
  background-color: #f5f7fa;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.edit-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 500;
  color: #303133;
}

.edit-content {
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
  font-size: 14px;
  font-weight: 600;
  color: #409eff;
  background-color: rgba(64, 158, 255, 0.1);
  padding: 2px 8px;
  border-radius: 4px;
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

/* 输入框样式 */
.input-focus {
  width: 150px;
}

.input-source-id {
  width: 150px;
}

/* 规则文本编辑样式 */
.rule-text-edit {
  margin-bottom: 16px;
}

.textarea-rule-text {
  width: 100%;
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
  align-items: center;
  gap: 8px;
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

/* 选择器样式 */
.select-relation-rule {
  flex: 1;
  min-width: 150px;
}

/* 空关系提示 */
.empty-relation {
  padding: 12px;
  text-align: center;
  color: #909399;
  font-size: 13px;
}

/* 错误和空数据样式 */
.error-message,
.empty-message {
  padding: 20px;
  text-align: center;
}

/* 自定义滚动条样式 */
.edit-content::-webkit-scrollbar {
  width: 6px;
}

.edit-content::-webkit-scrollbar-track {
  background: #f1f1f1;
}

.edit-content::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.edit-content::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .edit-content {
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
  
  .select-relation-rule {
    width: 100%;
    min-width: auto;
  }
  
  .input-focus,
  .input-source-id {
    width: 100%;
  }
  
  .rule-id {
    font-size: 14px;
  }
  
  .relation-title {
    flex-direction: column;
    align-items: flex-start;
    gap: 6px;
  }
}
</style>