<template>
  <div class="annotation-result">
    <div class="result-header">
      <h3>Extract rule elements</h3>
    </div>
    <div class="result-content" v-loading="detailStore.loading">
      <div v-if="detailStore.error" class="error-message">
        <el-alert type="error" :title="detailStore.error" show-icon />
      </div>
      <div v-else-if="detailStore.getAnnotationResult.length === 0" class="empty-message">
        <el-empty description="暂无数据" />
      </div>
      <div v-else>
        <div 
          v-for="item in detailStore.getAnnotationResult[0].items" 
          :key="item.id" 
          class="result-item"
          @click="handleItemClick(item)"
        >
          <div class="item-id">{{ item.id }}</div>
          <div class="item-content">
            <div class="item-text">
              <span 
                v-for="(segment, index) in getAnnotatedText(item)" 
                :key="index"
                :class="{ 'entity-tag': segment.isEntity, [`tag-${segment.type}`]: segment.isEntity }"
              >
                {{ segment.text }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 编辑弹窗 -->
    <AnnotationResultEdit 
      v-model:visible="dialogVisible" 
      :editing-item="editingItem"
      @save="handleSave"
    />
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue';
import { useRoute } from 'vue-router';
import { useDetailStore } from '@/store/detailStore';
import AnnotationResultEdit from '../edit/AnnotationResultEdit.vue';

// 获取路由参数
const route = useRoute();
const projectId = route.params.id as string;

// 使用store
const detailStore = useDetailStore();

// 定义实体类型
interface Entity {
  type: string;
  start: number;
  end: number;
}

// 定义文本段类型
interface TextSegment {
  text: string;
  isEntity: boolean;
  type: string;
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

// 弹窗状态
const dialogVisible = ref(false);
// 当前编辑的项
const editingItem = ref<any>(null);

// 点击结果项触发编辑弹窗
const handleItemClick = (item: any) => {
  editingItem.value = item;
  dialogVisible.value = true;
};

// 保存编辑结果
const handleSave = (item: any) => {
  // 这里可以添加保存逻辑，例如更新store中的数据
  console.log('保存编辑结果:', item);
  // 可以在这里调用API保存数据
};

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
      type: entityTypeMap[entity.type] || '0'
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

// 组件挂载时获取数据
onMounted(async () => {
  if (projectId) {
    try {
      await detailStore.fetchAnnotationResult(projectId);
    } catch (error) {
      console.error('获取抽取标注结果失败:', error);
    }
  }
});
</script>

<style scoped>
.annotation-result {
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
  margin-bottom: 8px;
}

.section-title {
  font-weight: 500;
  color: #303133;
  font-size: 14px;
}

.section-content {
  padding: 8px 0;
}

.annotation-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

/* 结果项样式 */
.result-item {
  margin-bottom: 16px;
  padding: 12px;
  border-radius: 6px;
  background-color: #ffffff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  border: 1px solid #ebeef5;
  transition: all 0.3s ease;
}

.result-item:hover {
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

/* 实体标签样式 */
.entity-tag {
  padding: 2px 4px;
  border-radius: 3px;
  font-weight: 500;
  margin: 0 1px;
  cursor: pointer;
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
