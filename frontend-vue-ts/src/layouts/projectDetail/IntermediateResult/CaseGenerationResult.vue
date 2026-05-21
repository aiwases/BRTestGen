<template>
  <div class="case-generation-result">
    <div class="result-header">
      <h3>Test Data Generation</h3>
    </div>
    <div class="result-content" v-loading="detailStore.loading">
      <div v-if="detailStore.error" class="error-message">
        <el-alert type="error" :title="detailStore.error" show-icon />
      </div>
      <div v-else-if="!detailStore.caseGenerationResult || detailStore.caseGenerationResult.groups.length === 0" class="empty-message">
        <el-empty description="暂无数据" />
      </div>
      <div v-else>
        <div 
          v-for="group in caseGroups" 
          :key="group.rule" 
          class="rule-group"
          @click="openEditDialog(group)"
          style="cursor: pointer;"
        >
          <div class="group-header">
            <span class="group-rule">Rule {{ group.rule }}</span>
            <span class="group-count">{{ group.cases.length }} cases</span>
          </div>
          
          <div class="case-properties">
            <div 
              v-for="(caseItem, caseIndex) in group.cases" 
              :key="caseItem.testid || caseIndex" 
              class="property-group"
            >
              <div 
                v-for="(value, key) in caseItem" 
                :key="key" 
                class="property-item"
              >
                <span class="property-key">{{ key }}:</span>
                <span class="property-value">{{ value }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 编辑弹窗组件 -->
    <CaseGenerationResultEdit
      v-model:visible="dialogVisible"
      :editing-group="currentEditingGroup"
      @save="saveEditingGroup"
      @close="closeEditDialog"
    />
  </div>
</template>

<script setup lang="ts">
import { onMounted, computed, ref } from 'vue';
import { useRoute } from 'vue-router';
import { useDetailStore } from '@/store/detailStore';
import CaseGenerationResultEdit from '../edit/CaseGenerationResultEdit.vue';

// 获取路由参数
const route = useRoute();
const projectId = route.params.id as string;

// 使用store
const detailStore = useDetailStore();

// 使用groups数据
const caseGroups = computed(() => {
  return detailStore.caseGenerationResult?.groups || [];
});

// 弹窗可见性
const dialogVisible = ref(false);

// 当前编辑的规则组
const currentEditingGroup = ref<any>(null);

// 打开编辑弹窗
const openEditDialog = (group: any) => {
  currentEditingGroup.value = group;
  dialogVisible.value = true;
};

// 关闭编辑弹窗
const closeEditDialog = () => {
  dialogVisible.value = false;
  currentEditingGroup.value = null;
};

// 保存编辑的规则组
const saveEditingGroup = (updatedGroup: any) => {
  // 找到store中对应的组并更新
  if (detailStore.caseGenerationResult) {
    const groupIndex = detailStore.caseGenerationResult.groups.findIndex(
      (g: any) => g.rule === updatedGroup.rule
    );
    if (groupIndex !== -1) {
      detailStore.caseGenerationResult.groups[groupIndex] = updatedGroup;
    }
  }
};

// 组件挂载时获取数据
onMounted(async () => {
  if (projectId) {
    try {
      await detailStore.fetchCaseGenerationResult(projectId);
    } catch (error) {
      console.error('获取用例生成结果失败:', error);
    }
  }
});
</script>

<style scoped>
.case-generation-result {
  min-height: 200px;
  max-height: 750px;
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
  max-height: 700px;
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

/* 属性列表样式 */
.case-properties {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

/* 属性组样式 */
.property-group {
  padding: 12px;
  background-color: #ffffff;
  border: 1px solid #ebeef5;
  border-radius: 6px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
}

/* 属性组内的属性列表 */
.property-group .property-item {
  margin-bottom: 8px;
}

.property-group .property-item:last-child {
  margin-bottom: 0;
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
}

.property-value {
  font-size: 13px;
  color: #606266;
  flex: 1;
  word-break: break-word;
  line-height: 1.5;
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
}
</style>