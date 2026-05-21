// src/store/editStore.ts
import { defineStore } from "pinia";
import { useDetailStore } from "./detailStore";
import { updateFilterResultItemApi, updateAnnotationResultItemApi, updateRuleSynthesisResultItemApi, updateOperationalizeRulesResultItemApi } from "@/api/edit";

interface EditState {
  loading: boolean;
  error: string | null;
}

export const useEditStore = defineStore("edit", {
  state: (): EditState => ({
    loading: false,
    error: null,
  }),

  getters: {
    isLoading: (state) => state.loading,
    getError: (state) => state.error,
  },

  actions: {
    // 重置错误状态
    resetError() {
      this.error = null;
    },

    // 更新单个筛选结果项
    async updateFilterResultItem(projectId: number | string, itemId: string, data: any) {
      this.loading = true;
      this.error = null;
      try {
        const response = await updateFilterResultItemApi(projectId, itemId, data);
        // 更新detailStore中的数据
        const detailStore = useDetailStore();
        const filterResult = detailStore.getFilterResult;
        for (const section of filterResult) {
          for (let i = 0; i < section.items.length; i++) {
            if (section.items[i].id === itemId) {
              // 更新数据
              section.items[i] = { ...section.items[i], ...data };
              break;
            }
          }
        }
        return response.data;
      } catch (err: any) {
        console.error("❌ 更新筛选结果失败:", err);
        this.error = err.response?.data?.message || "更新筛选结果失败";
        throw err;
      } finally {
        this.loading = false;
      }
    },

    // 更新单个标注结果项
    async updateAnnotationResultItem(projectId: number | string, itemId: string, data: any) {
      this.loading = true;
      this.error = null;
      try {
        const response = await updateAnnotationResultItemApi(projectId, itemId, data);
        // 更新detailStore中的数据
        const detailStore = useDetailStore();
        const annotationResult = detailStore.getAnnotationResult;
        for (const section of annotationResult) {
          for (let i = 0; i < section.items.length; i++) {
            if (section.items[i].id === itemId) {
              // 更新数据
              section.items[i] = { ...section.items[i], ...data };
              break;
            }
          }
        }
        return response.data;
      } catch (err: any) {
        console.error("❌ 更新标注结果失败:", err);
        this.error = err.response?.data?.message || "更新标注结果失败";
        throw err;
      } finally {
        this.loading = false;
      }
    },

    // 更新单个规则合成结果项
    async updateRuleSynthesisResultItem(projectId: number | string, itemId: string, data: any) {
      this.loading = true;
      this.error = null;
      try {
        const response = await updateRuleSynthesisResultItemApi(projectId, itemId, data);
        // 更新detailStore中的数据
        const detailStore = useDetailStore();
        const ruleSynthesisResult = detailStore.getRuleSynthesisResult;
        for (let i = 0; i < ruleSynthesisResult.length; i++) {
          if (ruleSynthesisResult[i].rule === itemId) {
            // 更新数据
            ruleSynthesisResult[i] = { ...ruleSynthesisResult[i], ...data };
            break;
          }
        }
        return response.data;
      } catch (err: any) {
        console.error("❌ 更新规则合成结果失败:", err);
        this.error = err.response?.data?.message || "更新规则合成结果失败";
        throw err;
      } finally {
        this.loading = false;
      }
    },

    // 更新单个Operationalize规则结果项
    async updateOperationalizeRulesResultItem(projectId: number | string, itemId: string, data: any) {
      this.loading = true;
      this.error = null;
      try {
        const response = await updateOperationalizeRulesResultItemApi(projectId, itemId, data);
        // 更新detailStore中的数据
        const detailStore = useDetailStore();
        const operationalizeRulesResult = detailStore.getOperationalizeRulesResult;
        for (let i = 0; i < operationalizeRulesResult.length; i++) {
          if (operationalizeRulesResult[i].rule === itemId) {
            // 更新数据
            operationalizeRulesResult[i] = { ...operationalizeRulesResult[i], ...data };
            break;
          }
        }
        return response.data;
      } catch (err: any) {
        console.error("❌ 更新Operationalize规则结果失败:", err);
        this.error = err.response?.data?.message || "更新Operationalize规则结果失败";
        throw err;
      } finally {
        this.loading = false;
      }
    },
  },
});
