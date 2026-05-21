<template>
  <el-dialog
    v-model="dialogVisible"
    title="编辑切片筛选结果"
    width="600px"
    @close="handleClose"
  >
    <div class="slice-filter-result-edit" v-loading="detailStore.loading">
      <div v-if="detailStore.error" class="error-message">
        <el-alert type="error" :title="detailStore.error" show-icon />
      </div>
      <div v-else-if="!editingItem" class="empty-message">
        <el-empty description="暂无数据" />
      </div>
      <div v-else>
        <div class="edit-item">
          <div class="item-content-edit">
            <div class="item-id">{{ editingItem.id }}</div>
            <el-input 
              v-model="editingItem.text" 
              placeholder="输入文本" 
              type="textarea" 
              :rows="4"
              resize="vertical"
              class="textarea-text"
            />
            <!-- 类型选择框放在编辑框下面 -->
            <div class="type-selection">
              <span class="type-label">类型：</span>
              <el-select v-model="editingItem.type" placeholder="选择类型" size="small" class="select-type">
                <el-option label="无法测试" value="0" />
                <el-option label="可测试" value="1" />
                <el-option label="领域知识" value="2" />
              </el-select>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <template #footer>
      <span class="dialog-footer">
        <el-button @click="handleCancel">取消</el-button>
        <el-button type="primary" @click="saveChanges" :loading="editStore.isLoading">保存修改</el-button>
      </span>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import { ElMessage } from 'element-plus';
import { useDetailStore } from '@/store/detailStore';
import { useEditStore } from '@/store/editStore';

// 组件属性
interface FilterItem {
  id: string;
  type: string;
  text: string;
  label: string;
}

interface Props {
  visible: boolean;
  item: FilterItem | null;
}

const props = defineProps<Props>();

// 组件事件
const emit = defineEmits<{
  (e: 'update:visible', value: boolean): void;
  (e: 'save', item: FilterItem): void;
}>();

// 使用store
const detailStore = useDetailStore();
const editStore = useEditStore();

// 获取路由参数
const route = useRoute();
const projectId = route.params.id as string;

// 弹窗可见性
const dialogVisible = ref(false);

// 编辑的副本，避免直接修改原始数据
const editingItem = ref<FilterItem | null>(null);

// 监听props变化，更新弹窗状态和编辑数据
watch(() => props.visible, (newVisible) => {
  dialogVisible.value = newVisible;
  if (newVisible && props.item) {
    // 创建一个副本，避免直接修改props
    editingItem.value = JSON.parse(JSON.stringify(props.item));
  }
});

watch(() => props.item, (newItem) => {
  if (dialogVisible.value && newItem) {
    editingItem.value = JSON.parse(JSON.stringify(newItem));
  }
});

// 保存修改
const saveChanges = async () => {
  if (!editingItem.value) return;
  
  try {
    // 调用editStore保存修改后的结果，label固定为空字符串
    await editStore.updateFilterResultItem(projectId, editingItem.value.id, {
      label: '',
      text: editingItem.value.text,
      type: editingItem.value.type
    });
    
    // 触发保存事件，将修改后的item传递给父组件
    emit('save', editingItem.value);
    // 关闭弹窗
    emit('update:visible', false);
    ElMessage.success('保存成功');
  } catch (error) {
    console.error('保存筛选结果失败:', error);
    ElMessage.error(editStore.error || '保存失败');
  }
};

// 关闭弹窗
const handleClose = () => {
  emit('update:visible', false);
};

// 取消编辑
const handleCancel = () => {
  emit('update:visible', false);
};
</script>

<style scoped>
.slice-filter-result-edit {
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
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.section-title {
  font-weight: 500;
  color: #303133;
  font-size: 14px;
}

/* 编辑项样式 */
.edit-item {
  position: relative;
  margin-bottom: 16px;
  padding: 20px 12px 12px;
  background-color: #ffffff;
  border-radius: 6px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  border: 1px solid #ebeef5;
  transition: all 0.3s ease;
}

.edit-item:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  border-color: #409eff;
}

/* 类型选择区域样式 */
.type-selection {
  display: flex;
  align-items: center;
  margin-top: 12px;
}

.type-label {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  margin-right: 8px;
}

.select-type {
  width: 120px;
}

/* 内容编辑容器 */
.item-content-edit {
  margin-top: 8px;
}

/* ID样式 */
.item-id {
  font-size: 12px;
  color: #909399;
  margin-bottom: 6px;
  font-family: monospace;
}

/* 文本编辑样式 */
.textarea-text {
  width: 100%;
  margin-bottom: 8px;
}

/* 标签编辑样式 */
.input-label {
  width: 100%;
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
  
  .edit-section {
    padding: 10px;
    margin-bottom: 14px;
  }
  
  .edit-item {
    padding: 16px 10px 10px;
    margin-bottom: 14px;
  }
  
  .item-type-edit {
    top: -6px;
    left: -6px;
  }
  
  .select-type {
    width: 100px;
    font-size: 12px;
  }
  
  .textarea-text {
    font-size: 13px;
  }
}
</style>