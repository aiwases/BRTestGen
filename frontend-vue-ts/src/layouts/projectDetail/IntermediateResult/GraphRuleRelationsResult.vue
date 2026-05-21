<template>
  <div class="graph-rule-relations-container">
    <div class="graph-header">
      <div class="header-left">
        <h3>规则前后关系图</h3>
        <div class="graph-stats">
          <span class="stat-item">
            <el-tag size="small" type="primary">节点: {{ graphStore.getGraphData.nodes.length }}</el-tag>
          </span>
          <span class="stat-item">
            <el-tag size="small" type="success">边: {{ graphStore.getGraphData.edges.length }}</el-tag>
          </span>
        </div>
      </div>
      <div class="graph-controls">
        <el-button type="primary" size="small" @click="resetZoom">重置视图</el-button>
        <el-button type="primary" size="small" @click="openFilterDialog">筛选节点</el-button>
        <el-button size="small" @click="resetFilter">重置筛选</el-button>
      </div>
    </div>
    
    <!-- 筛选对话框 -->
    <el-dialog
      v-model="showFilterDialog"
      title="筛选节点"
      width="600px"
      append-to-body
    >
      <div class="filter-dialog-content">
        <el-select
          v-model="selectedNodes"
          multiple
          filterable
          allow-create
          placeholder="选择要筛选的节点"
          class="filter-select"
          style="width: 100%;"
        >
          <el-option
            v-for="node in allNodes"
            :key="node.id"
            :label="node.label"
            :value="node.id"
          >
            <div class="option-content">
              <span class="node-id">{{ node.id }}</span>
              <span class="node-label">{{ node.label }}</span>
              <el-tag size="small" :type="node.type === 'rule' ? 'primary' : 'info'">
                {{ node.type }}
              </el-tag>
            </div>
          </el-option>
        </el-select>
      </div>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="showFilterDialog = false">取消</el-button>
          <el-button type="primary" @click="applyFilter">应用筛选</el-button>
        </div>
      </template>
    </el-dialog>
    
    <!-- ECharts 画布容器 -->
    <div v-loading="graphStore.loading" class="graph-container" ref="graphContainer"></div>
    
    <div v-if="graphStore.error" class="error-message">
      <el-alert type="error" :title="graphStore.error" show-icon />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch, onUnmounted, computed, nextTick } from 'vue';
import { useRoute } from 'vue-router';
import * as echarts from 'echarts';
import { useGraphStore } from '@/store/graphStore';

interface Props {
  projectId?: string | number;
}

const props = withDefaults(defineProps<Props>(), {
  projectId: undefined
});

const route = useRoute();
const graphStore = useGraphStore();
const graphContainer = ref<HTMLElement>();
let graphInstance: echarts.ECharts | null = null;

// 获取项目ID
const getProjectId = () => {
  return props.projectId || route.params.id as string;
};

// 筛选相关变量
const showFilterDialog = ref(false);
const selectedNodes = ref<string[]>([]);
const originalAllNodes = ref<typeof graphStore.getGraphData.nodes>([]);

// 获取所有节点，用于筛选选项
const allNodes = computed(() => {
  if (originalAllNodes.value.length === 0) return [];
  
  return originalAllNodes.value.filter(node => {
    const hasValidId = node.id && node.id.trim() !== '';
    const hasValidLabel = node.label && node.label.trim() !== '';
    return hasValidId && hasValidLabel;
  });
});

// 打开筛选对话框时，确保加载完整数据
const openFilterDialog = async () => {
  const projectId = getProjectId();
  if (projectId && originalAllNodes.value.length === 0) {
    await graphStore.fetchRuleGraph(projectId);
  }
  if (graphStore.getGraphData.nodes.length > 0) {
    originalAllNodes.value = graphStore.getGraphData.nodes;
  }
  showFilterDialog.value = true;
};

// 应用筛选
const applyFilter = async () => {
  const projectId = getProjectId();
  if (projectId && selectedNodes.value.length > 0) {
    try {
      await graphStore.fetchFilterRuleGraph(projectId, {
        nodes: selectedNodes.value
      });
      showFilterDialog.value = false;
    } catch (error) {
      console.error('筛选规则关系图失败:', error);
    }
  }
};

// 重置筛选
const resetFilter = async () => {
  const projectId = getProjectId();
  if (projectId) {
    try {
      await graphStore.fetchRuleGraph(projectId);
      selectedNodes.value = [];
      originalAllNodes.value = graphStore.getGraphData.nodes;
    } catch (error) {
      console.error('重置规则关系图失败:', error);
    }
  }
};

// 初始化ECharts图
const initGraph = async () => {
  if (!graphContainer.value) return;
  
  // 等待DOM更新
  await nextTick();
  
  // 清除旧实例
  if (graphInstance) {
    graphInstance.dispose();
  }
  
  // 创建新的ECharts实例
  graphInstance = echarts.init(graphContainer.value);
  
  // 设置响应式
  const resizeHandler = () => {
    graphInstance?.resize();
  };
  
  window.addEventListener('resize', resizeHandler);
  
  // 渲染图数据
  renderGraphData();
  
  return () => {
    window.removeEventListener('resize', resizeHandler);
  };
};

// 渲染图数据
const renderGraphData = () => {
  if (!graphInstance) return;
  
  const graphData = graphStore.getGraphData;
  
  // 转换为ECharts格式，确保节点不包含after/before属性
  const nodes = graphData.nodes.map(node => {
    // 创建新对象，只包含需要的属性，过滤掉可能存在的after/before
    const { after, before, ...cleanNode } = node;
    return {
      id: cleanNode.id,
      name: cleanNode.label,
      symbolSize: 50,
      itemStyle: {
        color: cleanNode.type === 'rule' ? '#409EFF' : '#909399',
        borderColor: '#fff',
        borderWidth: 2
      },
      label: {
        show: true,
        formatter: cleanNode.label,
        fontSize: 12,
        color: '#fff',
        fontWeight: 'bold'
      }
    };
  });
  
  const edges = graphData.edges.map(edge => ({
    source: edge.source,
    target: edge.target,
    lineStyle: {
      color: '#999',
      width: 2
    },
    symbol: ['none', 'arrow']
  }));
  
  // ECharts配置选项
  const option = {
    backgroundColor: '#ffffff',
    tooltip: {
      formatter: '{b}'
    },
    animationDurationUpdate: 1500,
    series: [
      {
        type: 'graph',
        layout: 'force',
        data: nodes,
        links: edges,
        roam: true,
        focusNodeAdjacency: true,
        lineStyle: {
          color: '#999',
          curveness: 0.3,
          width: 2
        },
        edgeSymbol: ['none', 'arrow'],
        edgeSymbolSize: [4, 10],
        emphasis: {
          focus: 'adjacency',
          lineStyle: {
            width: 4
          }
        },
        // 布局配置
        force: {
          repulsion: 1500,
          edgeLength: [100, 200],
          gravity: 0.1
        }
      }
    ]
  };
  
  // 设置配置
  graphInstance.setOption(option, true);
};

// 重置视图
const resetZoom = () => {
  if (!graphInstance) return;
  graphInstance.dispatchAction({
    type: 'restore'
  });
};



// 加载图数据
const loadGraphData = async () => {
  const projectId = getProjectId();
  if (projectId) {
    try {
      await graphStore.fetchRuleGraph(projectId);
    } catch (error) {
      console.error('加载规则关系图失败:', error);
    }
  }
};

// 监听图数据变化
watch(
  () => graphStore.getGraphData,
  () => {
    // 数据变化时重新渲染图
    renderGraphData();
  },
  { deep: true }
);

// 监听项目ID变化
watch(
  () => getProjectId(),
  () => {
    loadGraphData();
  }
);

onMounted(() => {
  // 初始化图
  initGraph();
  // 加载数据
  loadGraphData();
});

onUnmounted(() => {
  // 清理资源
  if (graphInstance) {
    graphInstance.dispose();
    graphInstance = null;
  }
  graphStore.resetRuleGraph();
});
</script>

<style scoped>
.graph-rule-relations-container {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  background-color: #f5f7fa;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.graph-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  background-color: #fff;
  border-bottom: 1px solid #e4e7ed;
  border-radius: 8px 8px 0 0;
}

.header-left {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.graph-stats {
  display: flex;
  gap: 10px;
}

.stat-item {
  display: inline-block;
}

.graph-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.graph-controls {
  display: flex;
  gap: 8px;
}

.graph-container {
  flex: 1;
  width: 100%;
  background-color: #fff;
  border-radius: 0 0 8px 8px;
  overflow: hidden;
  position: relative;
}

.error-message {
  padding: 16px;
  background-color: #fff;
  border-top: 1px solid #e4e7ed;
}

/* 筛选对话框样式 */
.filter-dialog-content {
  padding: 10px 0;
}

.filter-select {
  margin-bottom: 10px;
}

.option-content {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.node-id {
  font-weight: 600;
  color: #409eff;
  font-family: monospace;
  min-width: 100px;
}

.node-label {
  flex: 1;
  color: #303133;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}
</style>