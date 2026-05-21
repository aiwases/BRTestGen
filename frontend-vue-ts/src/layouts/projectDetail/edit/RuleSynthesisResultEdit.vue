<template>
  <el-dialog
    v-model="dialogVisible"
    title="编辑规则"
    width="800px"
    @close="handleClose"
  >
    <div class="rule-synthesis-result-edit" v-loading="detailStore.loading">
      <div v-if="detailStore.error" class="error-message">
        <el-alert type="error" :title="detailStore.error" show-icon />
      </div>
      <div v-else-if="!editingRule" class="empty-message">
        <el-empty description="暂无数据" />
      </div>
      <div v-else>
        <!-- 使用指定sourceId筛选的Extract rule elements -->
        <div class="extract-rule-elements">
          <h4>Extract rule elements (sourceId: {{ editingRule.sourceId }})</h4>
          <div class="elements-container">
            <div 
              v-for="item in filteredAnnotationItems" 
              :key="item.id" 
              class="element-item"
            >
              <div class="item-id">{{ item.id }}</div>
              <div class="item-content">
                <div class="item-text">
                  <span 
                    v-for="(segment, index) in getAnnotatedText(item)" 
                    :key="index"
                    :class="{
                      'entity-tag': segment.isEntity,
                      [`tag-${segment.type}`]: segment.isEntity
                    }"
                  >
                    {{ segment.text }}
                  </span>
                </div>
              </div>
            </div>
            <div v-if="filteredAnnotationItems.length === 0" class="no-elements">
              <el-empty description="暂无匹配的元素" size="small" />
            </div>
          </div>
        </div>
        
        <div class="rule-block">
          <div class="rule-header">
            <div class="rule-info">
              <span class="rule-id">Rule {{ editingRule.rule || '' }}</span>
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
import { ref, computed, watch, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import { useDetailStore } from '@/store/detailStore';
import { useEditStore } from '@/store/editStore';
import { ElMessage, ElEmpty } from 'element-plus';

// 定义文本段类型
interface TextSegment {
  text: string;
  isEntity: boolean;
  type: string;
  start?: number;
  end?: number;
  entityIndex?: number;
}

// 实体类型映射到tag类名
const entityTypeMap: Record<string, string> = {
  '操作人': '25',
  '交易品种': '5',
  '操作部分': '7',
  '操作': '3',
  '事件': '9',
  '状态': '11',
  '交易方式': '13',
  '时间': '15',
  '结合规则': '17',
  '结果': '19',
  '系统': '21',
  'or': '23',
  'key': '27',
  '价格': '29',
  'op': '31',
  '数量': '33',
  '条件': '35'
};

// 组件属性
interface Props {
  visible?: boolean;
  editingRule?: any;
  ruleId?: string;
}

const props = withDefaults(defineProps<Props>(), {
  visible: false,
  editingRule: null,
  ruleId: ''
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

// 生成带标注的文本
const getAnnotatedText = (item: any): TextSegment[] => {
  if (!item.entities || item.entities.length === 0) {
    return [{ text: item.text, isEntity: false, type: '' }];
  }

  const segments: TextSegment[] = [];
  const entities = [...item.entities].sort((a, b) => a.start - b.start);
  let lastIndex = 0;

  entities.forEach((entity, index) => {
    // 添加实体前的普通文本
    if (entity.start > lastIndex) {
      segments.push({
        text: item.text.slice(lastIndex, entity.start),
        isEntity: false,
        type: ''
      });
    }

    // 添加实体文本
    segments.push({
      text: item.text.slice(entity.start, entity.end),
      isEntity: true,
      type: entityTypeMap[entity.type] || '0',
      start: entity.start,
      end: entity.end,
      entityIndex: index
    });

    lastIndex = entity.end;

    // 处理最后一个实体后的文本
    if (index === entities.length - 1 && lastIndex < item.text.length) {
      segments.push({
        text: item.text.slice(lastIndex),
        isEntity: false,
        type: ''
      });
    }
  });

  return segments;
};

// 根据sourceId筛选的标注结果
const filteredAnnotationItems = computed(() => {
  if (!props.editingRule || !props.editingRule.sourceId) {
    return [];
  }
  
  const sourceId = props.editingRule.sourceId;
  const annotationResult = detailStore.getAnnotationResult;
  
  if (annotationResult.length === 0) {
    return [];
  }
  
  // 筛选出id中包含sourceId的标注项
  return annotationResult[0].items.filter(item => {
    // 假设item.id的格式包含sourceId，例如 "rule1_1" 或 "sourceId_itemId"
    return item.id.includes(sourceId);
  });
});

// 组件挂载时获取标注结果
const fetchAnnotationData = async () => {
  try {
    await detailStore.fetchAnnotationResult(projectId);
  } catch (error) {
    console.error('获取标注结果失败:', error);
  }
};

// 监听弹窗可见性变化，当弹窗打开时获取数据
watch(() => props.visible, (newVal) => {
  if (newVal) {
    fetchAnnotationData();
  }
});

// 初始获取数据（如果弹窗默认是打开的）
onMounted(() => {
  if (props.visible) {
    fetchAnnotationData();
  }
});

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
    await editStore.updateRuleSynthesisResultItem(projectId, props.editingRule.rule, props.editingRule);
    ElMessage.success('保存成功');
    emit('save', props.editingRule);
    emit('update:visible', false);
  } catch (error) {
    console.error('保存规则合成结果失败:', error);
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
.rule-synthesis-result-edit {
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

/* Extract rule elements 样式 */
.extract-rule-elements {
  margin-bottom: 16px;
  padding: 12px;
  border-radius: 6px;
  background-color: #ffffff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  border: 1px solid #ebeef5;
  transition: all 0.3s ease;
}

.extract-rule-elements:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  border-color: #409eff;
}

.extract-rule-elements h4 {
  margin: 0 0 12px 0;
  font-weight: 500;
  color: #303133;
  font-size: 14px;
  padding-bottom: 8px;
  border-bottom: 1px solid #ebeef5;
}

.elements-container {
  max-height: 200px;
  overflow-y: auto;
  padding: 0;
  background-color: #ffffff;
}

.element-item {
  margin-bottom: 16px;
  padding: 12px;
  border-radius: 6px;
  background-color: #ffffff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  border: 1px solid #ebeef5;
  transition: all 0.3s ease;
}

.element-item:last-child {
  margin-bottom: 0;
}

.element-item:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  border-color: #409eff;
}

.element-item .item-id {
  font-size: 14px;
  font-weight: 600;
  color: #409eff;
  background-color: rgba(64, 158, 255, 0.1);
  padding: 2px 8px;
  border-radius: 4px;
  margin-bottom: 6px;
}

.element-item .item-text {
  font-size: 14px;
  color: #303133;
  line-height: 1.6;
  margin-bottom: 8px;
  text-indent: 2em;
  white-space: pre-wrap;
  word-wrap: break-word;
}

.element-item .item-entities {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  margin-top: 8px;
}

/* 实体标签样式 */
.entity-tag {
  padding: 2px 4px;
  border-radius: 3px;
  font-weight: 500;
  margin: 0 1px;
  transition: all 0.3s ease;
  border: 1px solid transparent;
}

.entity-tag:hover {
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

/* 不同类型标签的颜色（浅色背景深色文字） */
/* O */
.tag-0 { background-color: transparent; color: inherit; }
/* B-value */
.tag-1 { background-color: #ecf5ff; color: #409eff; border: 1px solid #d9ecff; }
/* I-value */
.tag-2 { background-color: #ecf5ff; color: #409eff; border: 1px solid #d9ecff; }
/* B-操作 */
.tag-3 { background-color: #f0f9eb; color: #67c23a; border: 1px solid #e1f3d8; }
/* I-操作 */
.tag-4 { background-color: #f0f9eb; color: #67c23a; border: 1px solid #e1f3d8; }
/* B-交易品种 */
.tag-5 { background-color: #fdf6ec; color: #e6a23c; border: 1px solid #faecd8; }
/* I-交易品种 */
.tag-6 { background-color: #fdf6ec; color: #e6a23c; border: 1px solid #faecd8; }
/* B-操作部分 */
.tag-7 { background-color: #fef0f0; color: #f56c6c; border: 1px solid #fbc4c4; }
/* I-操作部分 */
.tag-8 { background-color: #fef0f0; color: #f56c6c; border: 1px solid #fbc4c4; }
/* B-事件 */
.tag-9 { background-color: #f4f4f5; color: #909399; border: 1px solid #e9e9eb; }
/* I-事件 */
.tag-10 { background-color: #f4f4f5; color: #909399; border: 1px solid #e9e9eb; }
/* B-状态 */
.tag-11 { background-color: #f0f0ff; color: #6f7ad3; border: 1px solid #e6e7ff; }
/* I-状态 */
.tag-12 { background-color: #f0f0ff; color: #6f7ad3; border: 1px solid #e6e7ff; }
/* B-交易方式 */
.tag-13 { background-color: #edfff7; color: #20c997; border: 1px solid #d1fae5; }
/* I-交易方式 */
.tag-14 { background-color: #edfff7; color: #20c997; border: 1px solid #d1fae5; }
/* B-时间 */
.tag-15 { background-color: #fff7e6; color: #ff7d00; border: 1px solid #ffe7ba; }
/* I-时间 */
.tag-16 { background-color: #fff7e6; color: #ff7d00; border: 1px solid #ffe7ba; }
/* B-结合规则 */
.tag-17 { background-color: #f0fff4; color: #51cf66; border: 1px solid #c3f6d9; }
/* I-结合规则 */
.tag-18 { background-color: #f0fff4; color: #51cf66; border: 1px solid #c3f6d9; }
/* B-结果 */
.tag-19 { background-color: #e6f7ff; color: #1890ff; border: 1px solid #b3d8ff; }
/* I-结果 */
.tag-20 { background-color: #e6f7ff; color: #1890ff; border: 1px solid #b3d8ff; }
/* B-系统 */
.tag-21 { background-color: #fff2e8; color: #fa541c; border: 1px solid #ffd8bf; }
/* I-系统 */
.tag-22 { background-color: #fff2e8; color: #fa541c; border: 1px solid #ffd8bf; }
/* B-or */
.tag-23 { background-color: #f9f0ff; color: #722ed1; border: 1px solid #efdbff; }
/* I-or */
.tag-24 { background-color: #f9f0ff; color: #722ed1; border: 1px solid #efdbff; }
/* B-操作人 */
.tag-25 { background-color: #e6fffb; color: #13c2c2; border: 1px solid #b5f5ec; }
/* I-操作人 */
.tag-26 { background-color: #e6fffb; color: #13c2c2; border: 1px solid #b5f5ec; }
/* B-key */
.tag-27 { background-color: #fffbe6; color: #faad14; border: 1px solid #fff1b8; }
/* I-key */
.tag-28 { background-color: #fffbe6; color: #faad14; border: 1px solid #fff1b8; }
/* B-价格 */
.tag-29 { background-color: #fff0f6; color: #eb2f96; border: 1px solid #ffadd2; }
/* I-价格 */
.tag-30 { background-color: #fff0f6; color: #eb2f96; border: 1px solid #ffadd2; }
/* B-op */
.tag-31 { background-color: #f5f5f5; color: #8c8c8c; border: 1px solid #d9d9d9; }
/* I-op */
.tag-32 { background-color: #f5f5f5; color: #8c8c8c; border: 1px solid #d9d9d9; }
/* B-数量 */
.tag-33 { background-color: #f6ffed; color: #52c41a; border: 1px solid #d9f7be; }
/* I-数量 */
.tag-34 { background-color: #f6ffed; color: #52c41a; border: 1px solid #d9f7be; }
/* B-条件 */
.tag-35 { background-color: #f0f5ff; color: #2f54eb; border: 1px solid #adc6ff; }
/* I-条件 */
.tag-36 { background-color: #f0f5ff; color: #2f54eb; border: 1px solid #adc6ff; }

.no-elements {
  padding: 20px;
  text-align: center;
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