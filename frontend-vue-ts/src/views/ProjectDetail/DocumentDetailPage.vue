<template>
  <div class="trace-page">
    <div class="page-header">
      <h2>文档详情</h2>
      <div class="page-actions">
        <StartRunButton :project-id="projectId" workflow="generation" />
      </div>
    </div>

    <ProgressBar :projectId="projectId" />

    <div class="case-result-section">
      <CaseGenerationResult />
    </div>

    <div class="trace-graph-section">
      <TraceGraph :project-id="projectId" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue';
import { useRoute } from 'vue-router';
import ProgressBar from '@/components/ProgressBar.vue';
import TraceGraph from '@/layouts/projectDetail/TraceGraph.vue';
import StartRunButton from '@/layouts/projectDetail/StartRunButton.vue';
import CaseGenerationResult from '@/layouts/projectDetail/IntermediateResult/CaseGenerationResult.vue';

const route = useRoute();

const projectId = computed(() => {
  const id = route.params.id;
  if (Array.isArray(id)) {
    return parseInt(id[0], 10)
  }
  return typeof id === 'string' ? parseInt(id, 10) : Number(id)
});
</script>

<style scoped>
.trace-page {
  height: 100%;
  padding: 20px;
  background-color: #f5f7fa;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 1px solid #e4e7ed;
}

.page-header h2 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.page-actions {
  display: flex;
  gap: 10px;
}

.case-result-section {
  margin-top: 20px;
}

.trace-graph-section {
  margin-top: 20px;
  min-height: 760px;
}
</style>