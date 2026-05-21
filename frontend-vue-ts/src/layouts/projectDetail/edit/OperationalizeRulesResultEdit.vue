<template>
  <el-dialog
    v-model="dialogVisible"
    title="编辑规则"
    width="60%"
    @close="handleClose"
    fullscreenIcon
  >
    <div class="operationalize-rules-result-edit" v-loading="detailStore.loading">
      <div v-if="detailStore.error" class="error-message">
        <el-alert type="error" :title="detailStore.error" show-icon />
      </div>
      <div v-else-if="!editingRule" class="empty-message">
        <el-empty description="暂无数据" />
      </div>
      <div v-else>
        <!-- 添加Assemble rules参考组件 -->
        <OperationalizeRulesReference :rule="editingRule.rule" />
        
        <div class="rule-block">
          <div class="rule-header">
            <div class="rule-info">
              <span class="rule-id">{{ editingRule.rule }}</span>
              <div class="info-item">
                <span class="info-label">focus:</span>
                <el-input 
                  v-model="editingRule.focus" 
                  placeholder="Enter focus" 
                  size="small"
                  class="input-focus"
                />
              </div>
            </div>
            <div class="info-item">
              <span class="info-label">sourceId:</span>
              <el-input 
                v-model="editingRule.sourceId" 
                placeholder="Enter sourceId" 
                size="small"
                class="input-source-id"
              />
            </div>
          </div>
          <div class="rule-body">
            <!-- IF 部分 -->
            <div class="rule-section">
              <div class="section-title">
                <span>IF</span>
                <el-button type="primary" size="small" @click="addCondition(editingRule, 'if')">添加条件</el-button>
              </div>
              <div class="conditions-container">
                <div 
                  v-for="(condition, condIndex) in editingRule.if" 
                  :key="`if-${condIndex}`"
                  class="condition-item"
                >
                  <el-input 
                    v-model="condition.field" 
                    placeholder="Field" 
                    size="small"
                    class="input-field"
                  />
                  <span class="condition-operator">is</span>
                  <el-input 
                    v-model="condition.value" 
                    placeholder="Value" 
                    size="small"
                    class="input-value"
                  />
                  <el-button type="danger" size="small" @click="removeCondition(editingRule, 'if', condIndex)">删除</el-button>
                </div>
                <div v-if="!editingRule.if || editingRule.if.length === 0" class="empty-conditions">
                  <el-empty description="暂无条件" size="small" />
                </div>
              </div>
            </div>
            
            <!-- THEN 部分 -->
            <div class="rule-section">
              <div class="section-title">
                <span>THEN</span>
                <el-button type="primary" size="small" @click="addCondition(editingRule, 'then')">添加结果</el-button>
              </div>
              <div class="conditions-container">
                <div 
                  v-for="(condition, condIndex) in editingRule.then" 
                  :key="`then-${condIndex}`"
                  class="condition-item"
                >
                  <el-input 
                    v-model="condition.field" 
                    placeholder="Field" 
                    size="small"
                    class="input-field"
                  />
                  <span class="condition-operator">is</span>
                  <el-input 
                    v-model="condition.value" 
                    placeholder="Value" 
                    size="small"
                    class="input-value"
                  />
                  <el-button type="danger" size="small" @click="removeCondition(editingRule, 'then', condIndex)">删除</el-button>
                </div>
                <div v-if="!editingRule.then || editingRule.then.length === 0" class="empty-conditions">
                  <el-empty description="暂无结果" size="small" />
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <template #footer>
      <span class="dialog-footer">
        <el-button @click="handleCancel">取消</el-button>
        <el-button type="primary" @click="saveChanges" :loading="saving">保存修改</el-button>
      </span>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue';
import { useRoute } from 'vue-router';
import { useDetailStore } from '@/store/detailStore';
import { useEditStore } from '@/store/editStore';
import { ElMessage } from 'element-plus';
import OperationalizeRulesReference from './reference/OperationalizeRulesReference.vue';

// 组件属性
interface Props {
  visible?: boolean;
  editingRule?: any;
}

const props = withDefaults(defineProps<Props>(), {
  visible: false,
  editingRule: null
});

// 定义事件
const emit = defineEmits<{
  (e: 'update:visible', value: boolean): void;
  (e: 'save', rule: any): void;
}>();

// 获取路由参数
const route = useRoute();
const projectId = route.params.id as string;

// 使用store
const detailStore = useDetailStore();
const editStore = useEditStore();

// 弹窗可见性
const dialogVisible = computed({
  get: () => props.visible,
  set: (value) => emit('update:visible', value)
});

// 编辑状态
const saving = ref(false);

// 添加条件
const addCondition = (rule: any, type: 'if' | 'then') => {
  if (!rule[type]) {
    rule[type] = [];
  }
  rule[type].push({ field: '', value: '', type: '' });
};

// 删除条件
const removeCondition = (rule: any, type: 'if' | 'then', index: number) => {
  if (rule[type] && rule[type].length > index) {
    rule[type].splice(index, 1);
  }
};

// 保存修改
const saveChanges = async () => {
  saving.value = true;
  try {
    // 调用 editStore 的方法向后端发送请求
    await editStore.updateOperationalizeRulesResultItem(projectId, props.editingRule.rule, props.editingRule);
    ElMessage.success('保存成功');
    emit('save', props.editingRule);
    emit('update:visible', false);
  } catch (error) {
    console.error('保存operationalize rules结果失败:', error);
    ElMessage.error('保存失败');
  } finally {
    saving.value = false;
  }
};

// 处理弹窗关闭
const handleClose = () => {
  emit('update:visible', false);
};

// 处理取消
const handleCancel = () => {
  emit('update:visible', false);
};
</script>

<style scoped>
.operationalize-rules-result-edit {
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

/* 输入框样式 */
.input-focus {
  width: 150px;
}

.input-source-id {
  width: 150px;
}

.input-field {
  width: 120px;
}

.input-value {
  width: 120px;
  flex: 1;
}

.rule-id {
  font-size: 14px;
  font-weight: 600;
  color: #409eff;
  background-color: rgba(64, 158, 255, 0.1);
  padding: 2px 8px;
  border-radius: 4px;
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
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
  padding-bottom: 6px;
  border-bottom: 1px solid #e4e7ed;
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
}

.condition-item:hover {
  background-color: #ecf5ff;
  border-color: #409eff;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.2);
}

.condition-operator {
  font-size: 13px;
  font-weight: 500;
  color: #909399;
  font-style: italic;
}

/* 空条件提示 */
.empty-conditions {
  padding: 12px;
  text-align: center;
  color: #909399;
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
    flex-direction: column;
    align-items: flex-start;
    gap: 6px;
  }
  
  .condition-item {
    padding: 6px 10px;
    flex-direction: column;
    align-items: flex-start;
    gap: 6px;
  }
  
  .input-field,
  .input-value {
    width: 100%;
  }
  
  .input-focus,
  .input-source-id {
    width: 100%;
  }
  
  .rule-id {
    font-size: 13px;
  }
}
</style>