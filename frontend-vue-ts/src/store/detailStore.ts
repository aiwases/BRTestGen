import { defineStore } from "pinia";
import { 
  fetchProjectProgressApi, 
  fetchFilterResultApi,
  fetchUploadFileApi,
  fetchAnnotationResultApi,
  fetchRuleSynthesisResultApi,
  fetchOperationalizeRulesResultApi,
  fetchRuleRelationResultApi,
  fetchCaseGenerationResultApi,
  startProjectApi,
  type ProjectProgress, 
  type FilterResultItem,
  type RuleSynthesisItem,
  type OperationalizeRulesItem,
  type RuleRelationItem,
  type CaseGenerationResponse,
} from "@/api/detail";

// 定义标注结果项类型
interface AnnotationResultItem {
  id: string;
  text: string;
  entities: {
    type: string;
    start: number;
    end: number;
  }[];
}

interface DetailState {
  progress: ProjectProgress | null;
  filterResult: {
    section: string;
    items: FilterResultItem[];
  }[];
  annotationResult: {
    section: string;
    items: AnnotationResultItem[];
  }[];
  ruleSynthesisResult: RuleSynthesisItem[];
  operationalizeRulesResult: OperationalizeRulesItem[];
  ruleRelationResult: {
    rules: RuleRelationItem[];
    ruleTextMap: Record<string, string>;
  };
  caseGenerationResult: CaseGenerationResponse | null;
  uploadFile: {
    fileType: string;
    content: string | Blob;
    pdfUrl: string | null;
  };
  loading: boolean;
  error: string | null;
}

export const useDetailStore = defineStore("detail", {
  state: (): DetailState => ({
    progress: null,
    filterResult: [],
    annotationResult: [],
    ruleSynthesisResult: [],
    operationalizeRulesResult: [],
    ruleRelationResult: {
      rules: [],
      ruleTextMap: {}
    },
    caseGenerationResult: null,
    uploadFile: {
      fileType: '',
      content: '',
      pdfUrl: null
    },
    loading: false,
    error: null,
  }),

  getters: {
    getProjectProgress: (state) => state.progress,
    getCurrentStatus: (state) => state.progress?.status || 'pending',
    isLoading: (state) => state.loading,
    getFilterResult: (state) => state.filterResult,
    getAnnotationResult: (state) => state.annotationResult,
    getRuleSynthesisResult: (state) => state.ruleSynthesisResult,
    getOperationalizeRulesResult: (state) => state.operationalizeRulesResult,
    getRuleRelationResult: (state) => state.ruleRelationResult,
    getCaseGenerationResult: (state) => state.caseGenerationResult,
    getUploadFile: (state) => state.uploadFile,
  },

  actions: {
    // 获取项目进度
    async fetchProjectProgress(projectId: number | string) {
      this.loading = true;
      this.error = null;
      try {
        const response = await fetchProjectProgressApi(projectId);
        this.progress = response.data;
        return response.data;
      } catch (err: any) {
        console.error("❌ 获取项目进度失败:", err);
        this.error = err.response?.data?.message || "获取项目进度失败";
        throw err;
      } finally {
        this.loading = false;
      }
    },

    // 获取筛选结果
    async fetchFilterResult(projectId: number | string) {
      this.loading = true;
      this.error = null;
      try {
        const response = await fetchFilterResultApi(projectId);
        this.filterResult = response.data.data;
        return response.data.data;
      } catch (err: any) {
        console.error("❌ 获取筛选结果失败:", err);
        this.error = err.response?.data?.error || "获取筛选结果失败";
        throw err;
      } finally {
        this.loading = false;
      }
    },

    // 重置进度状态
    resetProgress() {
      this.progress = null;
      this.error = null;
    },

    // 重置筛选结果
    resetFilterResult() {
      this.filterResult = [];
      this.error = null;
    },

    // 获取标注结果
    async fetchAnnotationResult(projectId: number | string) {
      this.loading = true;
      this.error = null;
      try {
        const response = await fetchAnnotationResultApi(projectId);
        // 将section设置为空字符串，不显示标题
        this.annotationResult = [{
          section: '',
          items: response.data.data
        }];
        return this.annotationResult;
      } catch (err: any) {
        console.error("❌ 获取标注结果失败:", err);
        this.error = err.response?.data?.error || "获取标注结果失败";
        throw err;
      } finally {
        this.loading = false;
      }
    },

    // 重置标注结果
    resetAnnotationResult() {
      this.annotationResult = [];
      this.error = null;
    },

    // 获取规则合成结果
    async fetchRuleSynthesisResult(projectId: number | string) {
      this.loading = true;
      this.error = null;
      try {
        const response = await fetchRuleSynthesisResultApi(projectId);
        this.ruleSynthesisResult = response.data.rules;
        return this.ruleSynthesisResult;
      } catch (err: any) {
        console.error("❌ 获取规则合成结果失败:", err);
        this.error = err.response?.data?.error || "获取规则合成结果失败";
        throw err;
      } finally {
        this.loading = false;
      }
    },

    // 重置规则合成结果
    resetRuleSynthesisResult() {
      this.ruleSynthesisResult = [];
      this.error = null;
    },

    // 获取operationalize rules结果
    async fetchOperationalizeRulesResult(projectId: number | string) {
      this.loading = true;
      this.error = null;
      try {
        const response = await fetchOperationalizeRulesResultApi(projectId);
        this.operationalizeRulesResult = response.data.rules;
        return this.operationalizeRulesResult;
      } catch (err: any) {
        console.error("❌ 获取operationalize rules结果失败:", err);
        this.error = err.response?.data?.error || "获取operationalize rules结果失败";
        throw err;
      } finally {
        this.loading = false;
      }
    },

    // 重置operationalize rules结果
    resetOperationalizeRulesResult() {
      this.operationalizeRulesResult = [];
      this.error = null;
    },

    // 获取规则关系结果
    async fetchRuleRelationResult(projectId: number | string) {
      this.loading = true;
      this.error = null;
      try {
        const response = await fetchRuleRelationResultApi(projectId);
        this.ruleRelationResult = {
          rules: response.data.rules,
          ruleTextMap: response.data.ruleTextMap
        };
        return this.ruleRelationResult;
      } catch (err: any) {
        console.error("❌ 获取规则关系结果失败:", err);
        this.error = err.response?.data?.error || "获取规则关系结果失败";
        throw err;
      } finally {
        this.loading = false;
      }
    },

    // 重置规则关系结果
    resetRuleRelationResult() {
      this.ruleRelationResult = {
        rules: [],
        ruleTextMap: {}
      };
      this.error = null;
    },

    // 获取上传文件
    async fetchUploadFile(projectId: number | string) {
      this.loading = true;
      this.error = null;
      
      try {
        const response = await fetchUploadFileApi(projectId);
        const blob = response.data;
        const contentType = response.headers['content-type'] || '';
        
        if (contentType.includes('application/pdf')) {
          // PDF文件：直接使用blob
          const pdfUrl = URL.createObjectURL(blob);
          this.uploadFile = {
            fileType: 'pdf',
            content: blob,
            pdfUrl: pdfUrl
          };
        } else if (contentType.includes('application/json')) {
          // JSON响应：TXT文件或错误信息
          const text = await blob.text();
          const data = JSON.parse(text);
          
          // 检查是否是错误响应
          if (data.error) {
            throw new Error(data.error);
          }
          
          // TXT文件
          this.uploadFile = {
            fileType: data.file_type || 'txt',
            content: data.content,
            pdfUrl: null
          };
        } else {
          // 不支持的类型
          throw new Error('Unsupported content type');
        }
        
        return this.uploadFile;
      } catch (err: any) {
        console.error("❌ 获取上传文件失败:", err);
        this.error = err.message || "获取上传文件失败";
        throw err;
      } finally {
        this.loading = false;
      }
    },

    // 获取用例生成结果
    async fetchCaseGenerationResult(projectId: number | string) {
      this.loading = true;
      this.error = null;
      try {
        const response = await fetchCaseGenerationResultApi(projectId);
        this.caseGenerationResult = response.data;
        return this.caseGenerationResult;
      } catch (err: any) {
        console.error("❌ 获取用例生成结果失败:", err);
        this.error = err.response?.data?.error || "获取用例生成结果失败";
        throw err;
      } finally {
        this.loading = false;
      }
    },

    // 重置用例生成结果
    resetCaseGenerationResult() {
      this.caseGenerationResult = null;
      this.error = null;
    },

    // 重置所有状态
    resetAll() {
      this.progress = null;
      this.filterResult = [];
      this.annotationResult = [];
      this.ruleSynthesisResult = [];
      this.operationalizeRulesResult = [];
      this.ruleRelationResult = {
        rules: [],
        ruleTextMap: {}
      };
      this.caseGenerationResult = null;
      this.uploadFile = {
        fileType: '',
        content: '',
        pdfUrl: null
      };
      this.error = null;
    },

    // 启动项目
    async startProject(projectId: number | string) {
      this.loading = true;
      this.error = null;
      try {
        const response = await startProjectApi(projectId);
        return response.data;
      } catch (err: any) {
        console.error("❌ 启动项目失败:", err);
        this.error = err.response?.data?.message || "启动项目失败";
        throw err;
      } finally {
        this.loading = false;
      }
    },
  },
});
