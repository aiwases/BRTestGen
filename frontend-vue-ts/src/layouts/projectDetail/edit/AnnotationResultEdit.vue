<template>
  <el-dialog
    v-model="dialogVisible"
    title="编辑规则元素"
    width="800px"
    @close="handleClose"
  >
    <div class="annotation-result-edit" v-loading="detailStore.loading">
      <div v-if="detailStore.error" class="error-message">
        <el-alert type="error" :title="detailStore.error" show-icon />
      </div>
      <div v-else-if="!editingItemRef" class="empty-message">
        <el-empty description="暂无数据" />
      </div>
      <div v-else>
        <!-- 显示切片筛选中相同大块id的所有项 -->
        <div v-if="sameIdFilterItems.length > 0" class="same-id-filter-items">
          <h4>来源ID: {{ editingItemRef.id.split('_')[0] }}</h4>
          <div 
            v-for="item in sameIdFilterItems" 
            :key="item.id" 
            class="result-item"
          >
            <div class="item-type-badge" :class="`type-${item.type}`">
              {{ getTypeLabel(item.type) }}
            </div>
            <div class="item-content">
              <div class="item-id">{{ item.id }}</div>
              <div class="item-text">{{ item.text }}</div>
              <div v-if="item.label" class="item-label">{{ item.label }}</div>
            </div>
          </div>
        </div>
        
        <div class="edit-item">
          <p>编辑框</p>
          <div class="item-id">{{ editingItemRef.id }}</div>
          <div class="item-content">
            <div 
              class="item-text"
              @mouseup="handleTextSelect"
            >
              <span 
                v-for="(segment, index) in getAnnotatedText(editingItemRef)" 
                :key="index"
                :class="{
                  'entity-tag': segment.isEntity,
                  [`tag-${segment.type}`]: segment.isEntity,
                  'editable-entity': segment.isEntity
                }"
                @click="segment.isEntity && startEditingEntity(editingItemRef, segment)"
              >
                {{ segment.text }}
              </span>
            </div>
            <div class="item-actions">
              <el-button size="small" type="primary" @click="addEntity(editingItemRef)">添加实体</el-button>
            </div>
            
            <!-- 实体编辑表单 -->
            <div v-if="isEditingEntity" class="entity-edit-form">
              <h4 class="entity-edit-title">{{ editingEntity.entityIndex >= 0 ? '编辑实体' : '添加实体' }}</h4>
              <el-form :model="editingEntity" label-width="80px">
                <el-form-item label="实体类型">
                  <el-select v-model="editingEntity.type" placeholder="请选择实体类型">
                    <el-option 
                      v-for="type in entityTypes" 
                      :key="type.value" 
                      :label="type.label" 
                      :value="type.value"
                    />
                  </el-select>
                </el-form-item>
                <el-form-item label="实体文本">
                  <el-input 
                    v-model="editingEntity.text" 
                    placeholder="实体文本将根据开始和结束位置自动生成" 
                    :disabled="true" 
                  />
                </el-form-item>
                <!-- 仅在添加实体时显示开始和结束位置输入框 -->
                <template v-if="editingEntity.entityIndex < 0">
                  <el-form-item label="开始位置">
                    <el-input-number 
                      v-model="editingEntity.start" 
                      :min="0" 
                      :max="currentItem ? currentItem.text.length : 1" 
                      @change="updateEntityText"
                    />
                  </el-form-item>
                  <el-form-item label="结束位置">
                    <el-input-number 
                      v-model="editingEntity.end" 
                      :min="editingEntity.start + 1" 
                      :max="Math.max(editingEntity.start + 1, currentItem ? currentItem.text.length : 1)" 
                      @change="updateEntityText"
                    />
                  </el-form-item>
                </template>
              </el-form>
              <div class="entity-edit-footer">
                <el-button @click="cancelEditingEntity">取消</el-button>
                <el-button type="primary" @click="saveEntity">保存</el-button>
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
import { ref, reactive, computed } from 'vue';
import { useRoute } from 'vue-router';
import { useDetailStore } from '@/store/detailStore';
import { useEditStore } from '@/store/editStore';
import { ElMessage } from 'element-plus';

// 组件属性
interface Props {
  visible?: boolean;
  editingItem?: any;
  ruleId?: string;
}

const props = withDefaults(defineProps<Props>(), {
  visible: false,
  editingItem: null,
  ruleId: ''
});

// 定义事件
const emit = defineEmits<{
  (e: 'update:visible', value: boolean): void;
  (e: 'save', item: any): void;
}>();

// 弹窗可见性
const dialogVisible = computed({
  get: () => props.visible,
  set: (value) => emit('update:visible', value)
});

// 当前编辑的项
const editingItemRef = computed({
  get: () => props.editingItem,
  set: () => {
    // 这里可以添加逻辑来更新编辑项
  }
});

// 获取路由参数
const route = useRoute();
const projectId = route.params.id as string;

// 使用store
const detailStore = useDetailStore();
const editStore = useEditStore();

// 获取切片筛选中相同大块id的所有项（匹配大块id，如1.1_0匹配1.1）
const sameIdFilterItems = computed(() => {
  if (!editingItemRef.value) {
    return [];
  }
  
  const filterResult = detailStore.getFilterResult;
  if (filterResult.length === 0) {
    return [];
  }
  
  const editingItemId = editingItemRef.value.id;
  // 提取大块id，如从"1.1_0"中提取"1.1"
  const largeBlockId = editingItemId.split('_')[0];
  
  const matchingItems: any[] = [];
  
  // 遍历所有筛选结果项，查找所有匹配的大块id的项
  for (const section of filterResult) {
    for (const item of section.items) {
      // 提取筛选项的大块id进行匹配
      const filterItemLargeId = item.id.split('_')[0];
      if (filterItemLargeId === largeBlockId) {
        matchingItems.push(item);
      }
    }
  }
  
  return matchingItems;
});

// 定义实体类型
interface Entity {
  type: string;
  start: number;
  end: number;
}

// 定义结果项类型
interface ResultItem {
  id: string;
  text: string;
  entities: Entity[];
}

// 定义文本段类型
interface TextSegment {
  text: string;
  isEntity: boolean;
  type: string;
  start?: number;
  end?: number;
  entityIndex?: number;
}

// 实体类型列表
const entityTypes = [
  { label: '无', value: '' },
  { label: '操作人', value: '操作人' },
  { label: '交易品种', value: '交易品种' },
  { label: '操作部分', value: '操作部分' },
  { label: '操作', value: '操作' },
  { label: '事件', value: '事件' },
  { label: '状态', value: '状态' },
  { label: '交易方式', value: '交易方式' },
  { label: '时间', value: '时间' },
  { label: '结合规则', value: '结合规则' },
  { label: '结果', value: '结果' },
  { label: '系统', value: '系统' },
  { label: 'or', value: 'or' },
  { label: 'key', value: 'key' },
  { label: '价格', value: '价格' },
  { label: 'op', value: 'op' },
  { label: '数量', value: '数量' },
  { label: '条件', value: '条件' }
];

// 定义实体类型映射到tag类名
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

// 获取类型标签
const getTypeLabel = (type: string): string => {
  const typeMap: { [key: string]: string } = {
    '0': '无法测试',
    '1': '可测试',
    '2': '领域知识'
  };
  return typeMap[type] || `类型 ${type}`;
};

// 编辑状态
const isEditingEntity = ref(false);
const currentItem = ref<ResultItem | null>(null);
const editingEntity = reactive({
  type: '',
  text: '',
  start: 0,
  end: 0,
  entityIndex: -1
});
const saving = ref(false);

// 生成带标注的文本
const getAnnotatedText = (item: ResultItem): TextSegment[] => {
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

// 开始编辑实体
const startEditingEntity = (item: ResultItem, segment: TextSegment) => {
  currentItem.value = item;
  if (segment.entityIndex !== undefined && segment.start !== undefined && segment.end !== undefined) {
    const entity = item.entities[segment.entityIndex];
    editingEntity.type = entity.type;
    editingEntity.text = segment.text;
    editingEntity.start = segment.start;
    editingEntity.end = segment.end;
    editingEntity.entityIndex = segment.entityIndex;
    isEditingEntity.value = true;
  }
};

// 取消编辑实体
const cancelEditingEntity = () => {
  resetEditingEntity();
  currentItem.value = null;
  isEditingEntity.value = false;
};

// 重置编辑实体表单
const resetEditingEntity = () => {
  editingEntity.type = '';
  editingEntity.text = '';
  editingEntity.start = 0;
  editingEntity.end = 1;
  editingEntity.entityIndex = -1;
};

// 添加实体
const addEntity = (item: ResultItem) => {
  currentItem.value = item;
  resetEditingEntity();
  editingEntity.start = 0;
  editingEntity.end = Math.min(5, item.text.length);
  editingEntity.text = item.text.slice(editingEntity.start, editingEntity.end);
  isEditingEntity.value = true;
};

// 根据开始和结束位置更新实体文本
const updateEntityText = () => {
  if (!currentItem.value) return;
  editingEntity.text = currentItem.value.text.slice(editingEntity.start, editingEntity.end);
};

// 处理文本选择
const handleTextSelect = () => {
  if (!currentItem.value) return;
  
  // 只有在添加实体模式下才处理文本选择
  if (editingEntity.entityIndex >= 0) return;
  
  // 获取用户选择的文本
  const selection = window.getSelection();
  if (!selection || selection.isCollapsed) return;
  
  // 获取选择的范围
  const range = selection.getRangeAt(0);
  const selectedText = range.toString();
  if (!selectedText) return;
  
  // 获取完整文本
  const fullText = currentItem.value.text;
  
  // 计算选择范围在完整文本中的位置
  // 注意：这种方法只适用于简单的文本选择，对于包含HTML标记的复杂文本可能需要更复杂的处理
  const selectionStart = fullText.indexOf(selectedText);
  if (selectionStart !== -1) {
    // 更新编辑实体的开始和结束位置
    editingEntity.start = selectionStart;
    editingEntity.end = selectionStart + selectedText.length;
    // 更新实体文本
    editingEntity.text = selectedText;
  }
};

// 检查文本范围是否与现有实体重叠
const isTextRangeOverlapping = (start: number, end: number): boolean => {
  if (!currentItem.value || !currentItem.value.entities) return false;
  
  // 检查除当前编辑实体外的所有实体
  return currentItem.value.entities.some((entity, index) => {
    // 如果是当前编辑的实体，则跳过检查
    if (editingEntity.entityIndex === index) return false;
    
    // 检查两个范围是否重叠
    return (start < entity.end && end > entity.start);
  });
};

// 保存实体
const saveEntity = () => {
  if (!currentItem.value) return;
  
  if (editingEntity.type === '') {
    // 如果实体类型为"无"，则删除该实体
    if (editingEntity.entityIndex >= 0) {
      // 删除现有实体
      currentItem.value.entities.splice(editingEntity.entityIndex, 1);
    }
    // 新增实体且类型为"无"时，不保存
  } else {
    // 添加新实体时，检查文本范围是否重叠
    if (editingEntity.entityIndex < 0) {
      if (isTextRangeOverlapping(editingEntity.start, editingEntity.end)) {
        ElMessage.warning('当前选择的文本范围内已存在实体，请选择其他范围');
        return;
      }
    }
    
    const entity: Entity = {
      type: editingEntity.type,
      start: editingEntity.start,
      end: editingEntity.end
    };
    
    if (editingEntity.entityIndex >= 0) {
      // 更新现有实体
      currentItem.value.entities[editingEntity.entityIndex] = entity;
    } else {
      // 添加新实体
      currentItem.value.entities.push(entity);
    }
    
    // 保存后对实体数组按start位置排序，确保索引正确
    currentItem.value.entities.sort((a, b) => a.start - b.start);
  }
  
  isEditingEntity.value = false;
  currentItem.value = null;
  resetEditingEntity();
};

// 处理弹窗关闭
const handleClose = () => {
  emit('update:visible', false);
};

// 处理取消
const handleCancel = () => {
  emit('update:visible', false);
};

// 保存修改
const saveChanges = async () => {
  saving.value = true;
  try {
    // 调用 editStore 的方法向后端发送请求
    await editStore.updateAnnotationResultItem(projectId, editingItemRef.value.id, editingItemRef.value);
    ElMessage.success('保存成功');
    emit('save', editingItemRef.value);
    emit('update:visible', false);
  } catch (error) {
    console.error('保存标注结果失败:', error);
    ElMessage.error('保存失败');
  } finally {
    saving.value = false;
  }
};
</script>

<style scoped>
.annotation-result-edit {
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

.edit-section {
  margin-bottom: 16px;
  padding: 12px;
  border-radius: 4px;
  background-color: #fafafa;
  border: 1px solid #ebeef5;
}

.section-header {
  margin-bottom: 8px;
}

.section-title {
  font-weight: 500;
  color: #303133;
  font-size: 14px;
}

/* 切片筛选相同id项样式（与SliceFilterResult.vue保持一致） */
.same-id-filter-items {
  margin-bottom: 20px;
  padding: 12px;
  border-radius: 6px;
  background-color: #fafafa;
  border: 1px solid #ebeef5;
}

.same-id-filter-items h4 {
  margin: 0 0 12px 0;
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  padding-bottom: 8px;
  border-bottom: 1px solid #ebeef5;
}

/* 结果项样式 */
.result-item {
  position: relative;
  padding: 12px;
  background-color: #ffffff;
  border-radius: 6px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  border: 1px solid #ebeef5;
  transition: all 0.3s ease;
}

.result-item:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  border-color: #409eff;
}

/* 类型标签样式 */
.item-type-badge {
  position: absolute;
  top: -8px;
  left: -8px;
  padding: 4px 8px;
  font-size: 12px;
  font-weight: 500;
  border-radius: 4px;
  color: #ffffff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.15);
  z-index: 10;
}

/* 不同类型的颜色 */
.type-0 {
  background-color: #67c23a;
}

.type-1 {
  background-color: #409eff;
}

.type-2 {
  background-color: #e6a23c;
}

/* 内容容器 */
.item-content {
  margin-left: 8px;
  margin-top: 8px;
}

/* ID样式 */
.item-id {
  font-size: 12px;
  color: #909399;
  margin-bottom: 6px;
  font-family: monospace;
}

/* 文本样式 */
.item-text {
  font-size: 14px;
  color: #303133;
  line-height: 1.6;
  margin-bottom: 8px;
  text-indent: 2em;
}

/* 标签样式 */
.item-label {
  font-size: 13px;
  color: #606266;
  background-color: #f5f7fa;
  padding: 4px 8px;
  border-radius: 4px;
  display: inline-block;
}

/* 结果项样式 */
.edit-item {
  margin-bottom: 16px;
  padding: 12px;
  border-radius: 6px;
  background-color: #ffffff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  border: 1px solid #ebeef5;
  transition: all 0.3s ease;
}

.edit-item:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  border-color: #409eff;
}

/* ID样式 */
.item-id {
  font-size: 14px;
  font-weight: 600;
  color: #409eff;
  background-color: rgba(64, 158, 255, 0.1);
  padding: 2px 8px;
  border-radius: 4px;
  margin-bottom: 6px;
}

/* 文本内容样式 */
.item-text {
  font-size: 14px;
  color: #303133;
  line-height: 1.6;
  margin-bottom: 8px;
  text-indent: 2em;
  white-space: pre-wrap;
  word-wrap: break-word;
}

/* 可编辑实体样式 */
.editable-entity {
  cursor: pointer;
  position: relative;
}

.editable-entity::after {
  content: '✎';
  font-size: 10px;
  margin-left: 2px;
  opacity: 0;
  transition: opacity 0.3s ease;
  color: inherit;
}

.editable-entity:hover::after {
  opacity: 0.7;
}

/* 实体编辑表单样式 */
.entity-edit-form {
  margin-top: 16px;
  padding: 16px;
  background-color: #fafafa;
  border: 1px solid #ebeef5;
  border-radius: 6px;
}

.entity-edit-title {
  margin: 0 0 16px 0;
  font-size: 14px;
  font-weight: 500;
  color: #303133;
}

.entity-edit-footer {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
  gap: 8px;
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
  .edit-header {
    padding: 8px 12px;
  }
  
  .edit-header h3 {
    font-size: 14px;
  }
  
  .edit-content {
    padding: 12px;
  }
  
  .edit-item {
    padding: 10px;
  }
  
  .item-text {
    font-size: 13px;
  }
}
</style>