<template>
  <div class="slice-filter-result">
    <div class="result-header">
      <h3>切片筛选</h3>
    </div>
    <div class="result-content" v-loading="detailStore.loading">
      <div v-if="detailStore.error" class="error-message">
        <el-alert type="error" :title="detailStore.error" show-icon />
      </div>
      <div v-else-if="detailStore.getFilterResult.length === 0" class="empty-message">
        <el-empty description="暂无数据" />
      </div>
      <div v-else>
        <div 
          v-for="sectionItem in detailStore.getFilterResult" 
          :key="sectionItem.section" 
          class="result-section"
        >
          <div class="section-header">
            <span class="section-title">{{ sectionItem.section }}</span>
          </div>
          <div 
            v-for="item in sectionItem.items" 
            :key="item.id" 
            class="result-item"
            @click="handleItemClick(item)"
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
      </div>
    </div>
    
    <!-- 编辑弹窗 -->
    <SliceFilterResultEdit 
      v-model:visible="editDialogVisible" 
      :item="selectedItem"
      @save="handleSave"
    />
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue';
import { useRoute } from 'vue-router';
import { useDetailStore } from '@/store/detailStore';
import SliceFilterResultEdit from '../edit/SliceFilterResultEdit.vue';

// 定义类型
interface FilterItem {
  id: string;
  type: string;
  text: string;
  label: string;
}

// 获取路由参数
const route = useRoute();
const projectId = route.params.id as string;

// 使用store
const detailStore = useDetailStore();

// 编辑弹窗状态
const editDialogVisible = ref(false);
const selectedItem = ref<FilterItem | null>(null);

// 获取类型标签
const getTypeLabel = (type: string): string => {
  const typeMap: { [key: string]: string } = {
    '0': '无法测试',
    '1': '可测试',
    '2': '领域知识'
  };
  return typeMap[type] || `类型 ${type}`;
};

// 点击项时显示编辑弹窗
const handleItemClick = (item: FilterItem) => {
  selectedItem.value = item;
  editDialogVisible.value = true;
};

// 处理保存事件
const handleSave = (updatedItem: FilterItem) => {
  // 找到并更新detailStore中的数据
  const filterResult = detailStore.getFilterResult;
  for (const section of filterResult) {
    for (let i = 0; i < section.items.length; i++) {
      if (section.items[i].id === updatedItem.id) {
        // 更新数据
        section.items[i] = updatedItem;
        break;
      }
    }
  }
  // 这里可以添加调用API保存数据的逻辑
  console.log('保存更新后的项:', updatedItem);
};

// 组件挂载时获取数据
onMounted(async () => {
  if (projectId) {
    try {
      await detailStore.fetchFilterResult(projectId);
    } catch (error) {
      console.error('获取筛选结果失败:', error);
    }
  }
});
</script>

<style scoped>
.slice-filter-result {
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

.result-section {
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

.section-tags {
  display: flex;
  gap: 6px;
}

.section-content p {
  margin: 0;
  color: #606266;
  font-size: 14px;
  line-height: 1.5;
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
/* 结果项样式 */
.result-item {
  position: relative;
  margin-bottom: 16px;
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

/* 错误和空数据样式 */
.error-message,
.empty-message {
  padding: 20px;
  text-align: center;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .result-header {
    padding: 8px 12px;
  }
  
  .result-header h3 {
    font-size: 14px;
  }
  
  .result-content {
    padding: 12px;
  }
  
  .result-item {
    padding: 10px;
  }
  
  .item-text {
    font-size: 13px;
  }
}
</style>
