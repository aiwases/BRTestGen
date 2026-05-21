<template>
  <el-dialog
    v-model="props.visible"
    title="编辑测试数据"
    width="90%"
    @close="handleClose"
    fullscreenIcon
  >
    <div class="case-generation-result-edit">
      <div v-if="!props.editingGroup" class="empty-message">
        <el-empty description="暂无数据" />
      </div>
      <div v-else>
        <div class="rule-group">
          <div class="group-header">
            <span class="group-rule">Rule {{ props.editingGroup.rule }}</span>
            <span class="group-count">{{ props.editingGroup.cases.length }} cases</span>
          </div>
          
          <div class="case-properties">
            <div 
              v-for="(caseItem, caseIndex) in props.editingGroup.cases" 
              :key="caseItem.testid || caseIndex" 
              class="property-group"
            >
              <div 
                v-for="(value, key) in caseItem" 
                :key="key" 
                class="property-item"
              >
                <div class="property-key">
                  <span>{{ key }}:</span>
                  <el-button 
                    size="small" 
                    type="danger" 
                    @click="deleteProperty(caseItem, key)"
                    style="margin-left: 10px;"
                  >
                    删除
                  </el-button>
                </div>
                <div class="property-edit">
                  <el-input 
                    v-model="caseItem[key]" 
                    :placeholder="`Enter ${key}`"
                    size="small"
                    clearable
                  />
                </div>
              </div>
              
              <div class="property-group-actions">
                <div class="add-property-form">
                  <el-select 
                    v-model="selectedPropertyType[caseItem.testid || caseIndex]" 
                    placeholder="选择属性类型" 
                    size="small"
                    style="width: 180px; margin-right: 10px;"
                  >
                    <el-option 
                      v-for="type in getAvailablePropertyTypes(caseItem)" 
                      :key="type" 
                      :label="type" 
                      :value="type" 
                    />
                  </el-select>
                  <el-button 
                    size="small" 
                    type="primary" 
                    @click="addProperty(caseItem, caseItem.testid || caseIndex)"
                    :disabled="!selectedPropertyType[caseItem.testid || caseIndex]"
                  >
                    添加属性
                  </el-button>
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
import { ref, computed } from 'vue';
import { ElMessage } from 'element-plus';

// 定义组件的属性
const props = defineProps<{
  visible: boolean;
  editingGroup: any;
}>();

// 定义组件的事件
const emit = defineEmits<{
  (e: 'close'): void;
  (e: 'save', group: any): void;
}>();

// 编辑状态
const saving = ref(false);

// 当前选择的属性类型，为每个用例单独维护
const selectedPropertyType = ref<Record<string, string>>({});

// 可用的属性类型列表（只保留唯一的属性名称）
const propertyNames = [
  'value',
  '操作',
  '交易品种',
  '操作部分',
  '事件',
  '状态',
  '交易方式',
  '时间',
  '结合规则',
  '结果',
  '系统',
  'or',
  '操作人',
  'key',
  '价格',
  'op',
  '数量',
  '条件'
];

// 处理弹窗关闭
const handleClose = () => {
  emit('close');
};

// 处理取消按钮
const handleCancel = () => {
  emit('close');
};

// 从属性类型中提取属性名（去掉 B- 或 I- 前缀）
const extractPropertyName = (propertyType: string) => {
  return propertyType.replace(/^(B-|I-)/, '');
};

// 获取可用的属性类型（排除已使用的）
const getAvailablePropertyTypes = (caseItem: any) => {
  // 获取当前用例已使用的属性名（去掉前缀）
  const usedPropertyNames = new Set(
    Object.keys(caseItem).map(extractPropertyName)
  );
  // 返回可用的属性名
  return propertyNames.filter(name => !usedPropertyNames.has(name));
};

// 添加属性
const addProperty = (caseItem: any, caseId: string | number) => {
  const propertyName = selectedPropertyType.value[caseId];
  
  if (!propertyName) {
    ElMessage.warning('请选择属性类型');
    return;
  }
  
  // 检查是否已存在相同名称的属性（不管前缀是 B- 还是 I-）
  const usedPropertyNames = new Set(
    Object.keys(caseItem).map(extractPropertyName)
  );
  
  if (usedPropertyNames.has(propertyName)) {
    ElMessage.warning('该属性类型已存在');
    return;
  }
  
  // 添加新属性，默认使用 B- 前缀
  const newPropertyType = `B-${propertyName}`;
  caseItem[newPropertyType] = '';
  
  // 清空选择
  selectedPropertyType.value[caseId] = '';
};

// 删除属性
const deleteProperty = (caseItem: any, propertyName: string) => {
  // 不允许删除 testid 和 rule 属性
  if (propertyName !== 'testid' && propertyName !== 'rule') {
    delete caseItem[propertyName];
  }
};

// 保存修改
const saveChanges = async () => {
  saving.value = true;
  try {
    // 触发save事件，将修改后的组数据传递给父组件
    emit('save', props.editingGroup);
    saving.value = false;
    ElMessage.success('保存成功');
    emit('close');
  } catch (error) {
    console.error('保存用例生成结果失败:', error);
    ElMessage.error('保存失败');
    saving.value = false;
  }
};
</script>

<style scoped>
.case-generation-result-edit {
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

/* 规则组样式 */
.rule-group {
  margin-bottom: 20px;
  padding: 16px;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  background-color: #fafafa;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.group-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e4e7ed;
}

.group-rule {
  font-size: 14px;
  font-weight: 600;
  color: #409eff;
  background-color: rgba(64, 158, 255, 0.1);
  padding: 2px 8px;
  border-radius: 4px;
}

.group-count {
  font-size: 13px;
  color: #909399;
}

/* 用例容器样式 */






/* 属性列表样式 */
.case-properties {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

/* 属性项样式 */
.property-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 6px 10px;
  background-color: #f5f7fa;
  border-radius: 4px;
  border: 1px solid #ebeef5;
}

.property-key {
  font-size: 13px;
  font-weight: 600;
  color: #303133;
  flex: 0 0 100px;
  white-space: nowrap;
  display: flex;
  align-items: center;
}

.property-edit {
  flex: 1;
}

.property-edit .el-input {
  width: 100%;
}

/* 属性组样式 */
.property-group {
  padding: 12px;
  background-color: #ffffff;
  border: 1px solid #ebeef5;
  border-radius: 6px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
  position: relative;
}

/* 属性组内的属性列表 */
.property-group .property-item {
  margin-bottom: 8px;
}

.property-group .property-item:last-child {
  margin-bottom: 10px;
}

/* 属性组操作按钮 */
.property-group-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 12px;
}

/* 添加属性表单样式 */
.add-property-form {
  display: flex;
  align-items: center;
  gap: 10px;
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
  
  .rule-group {
    padding: 12px;
    margin-bottom: 16px;
  }
  
  .case-item {
    padding: 10px;
  }
  
  .property-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }
  
  .property-key {
    flex: none;
    width: auto;
  }
  
  .group-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 6px;
  }
  
  .case-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 6px;
  }
}
</style>