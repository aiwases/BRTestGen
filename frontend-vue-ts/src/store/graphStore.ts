import { defineStore } from "pinia";
import { 
  fetchFilterRuleGraphApi,
  type RuleGraphResponse,
  type FilterRequest
} from "@/api/graph";

interface GraphState {
  ruleGraph: RuleGraphResponse | null;
  loading: boolean;
  error: string | null;
}

export const useGraphStore = defineStore("graph", {
  state: (): GraphState => ({
    ruleGraph: null,
    loading: false,
    error: null,
  }),

  getters: {
    getRuleGraph: (state) => state.ruleGraph,
    getGraphData: (state) => state.ruleGraph?.graph || { nodes: [], edges: [] },
    isLoading: (state) => state.loading,
    getFilteredNodes: (state) => state.ruleGraph?.graph?.nodes || [],
  },

  actions: {
    // 获取规则关系图（默认不筛选）
    async fetchRuleGraph(projectId: number | string) {
      return this.fetchFilterRuleGraph(projectId, { nodes: [] });
    },

    // 筛选规则关系图
    async fetchFilterRuleGraph(projectId: number | string, filter: FilterRequest) {
      this.loading = true;
      this.error = null;
      try {
        const response = await fetchFilterRuleGraphApi(projectId, filter);
        
        this.ruleGraph = response.data;
        
        return this.ruleGraph;
      } catch (err: any) {
        console.error("❌ 获取规则关系图失败:", err);
        this.error = err.response?.data?.error || "获取规则关系图失败";
        throw err;
      } finally {
        this.loading = false;
      }
    },

    // 重置规则关系图
    resetRuleGraph() {
      this.ruleGraph = null;
      this.error = null;
    },

    // 重置所有状态
    resetAll() {
      this.ruleGraph = null;
      this.error = null;
    },
  },
});
