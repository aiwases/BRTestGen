// src/api/detail.ts
import axios from "@/api";

// 定义项目状态类型（匹配后端模型）
export type ProjectStatus = 'ready' | 'stage1' | 'stage2' | 'stage3' | 'stage4' | 'stage5' | 'completed' | 'failed';

// 项目进度接口（匹配后端模型）
export interface ProjectProgress {
  id: number | string;
  name: string;
  description: string;
  status: ProjectStatus;
  process_type: string;
  is_running: boolean;
  current_step: number;
  steps: {
    id: number;
    name: string;
    status: ProjectStatus;
    completed: boolean;
  }[];
  created_at: string;
  updated_at: string;
  started_at?: string;
  completed_at?: string;
  upload_path?: string;
  intermediate_path1?: string;
  intermediate_path2?: string;
  intermediate_path3?: string;
  result_path?: string;
  log_info?: string;
  excel_path?: string;
}

// 获取项目进度
export const fetchProjectProgressApi = (projectId: number | string) => {
  return axios.get(`/projects/${projectId}/progress`);
};



// 筛选结果项接口
export interface FilterResultItem {
  id: string;
  label: string;
  text: string;
  type: string;
}

// 筛选结果响应接口
export interface FilterResultResponse {
  project_id: number;
  intermediate_path1: string;
  data: {
    section: string;
    items: FilterResultItem[];
  }[];
}

// 获取筛选结果（使用intermediate2）
export const fetchFilterResultApi = (projectId: number | string) => {
  return axios.get<FilterResultResponse>(`/project/${projectId}/intermediate2`);
};


// 获取标注结果响应接口
export interface AnnotationResultResponse {
  project_id: number;
  intermediate_path3: string;
  data: {
    id: string;
    text: string;
    entities: {
      type: string;
      start: number;
      end: number;
    }[];
  }[];
}

// 获取标注结果
export const fetchAnnotationResultApi = (projectId: number | string) => {
  return axios.get<AnnotationResultResponse>(`/project/${projectId}/intermediate3`);
};

// 获取上传文件响应接口
export interface UploadFileResponse {
  project_id: number;
  file_type: string;
  content: string;
}

// 获取上传文件
export const fetchUploadFileApi = (projectId: number | string) => {
  return axios.get(`/project/${projectId}/upload_file`, {
    responseType: 'blob', // 始终返回blob，让前端处理
  });
};

// 更新项目信息
export const updateProjectInfoApi = (projectId: number | string, name: string, description: string) => {
  return axios.post(`/update_info/${projectId}`, {
    name,
    description
  });
};

// 规则合成条件项接口
export interface RuleCondition {
  type: string;
  value: string;
  operator?: string;
  field?: string;
}

// 规则合成结果项接口
export interface RuleSynthesisItem {
  rule: string;
  focus: string;
  sourceId: string;
  if: RuleCondition[];
  then: RuleCondition[];
}

// 规则合成结果响应接口
export interface RuleSynthesisResponse {
  project_id: number;
  rules: RuleSynthesisItem[];
}

// 获取规则合成结果
export const fetchRuleSynthesisResultApi = (projectId: number | string) => {
  return axios.get<RuleSynthesisResponse>(`/project/${projectId}/intermediate4`);
};

// 获取operationalize rules结果
export interface OperationalizeRulesItem {
  rule: string;
  focus: string;
  sourceId: string;
  if: RuleCondition[];
  then: RuleCondition[];
}

export interface OperationalizeRulesResponse {
  project_id: number;
  rules: OperationalizeRulesItem[];
}

// 获取operationalize rules结果
export const fetchOperationalizeRulesResultApi = (projectId: number | string) => {
  return axios.get<OperationalizeRulesResponse>(`/project/${projectId}/intermediate5`);
};

// 规则关系项接口
export interface RuleRelationItem {
  rule: string;
  before: string[];
  after: string[];
  focus: string;
  sourceId: string;
  text: string;
}

// 规则关系响应接口
export interface RuleRelationResponse {
  project_id: number;
  intermediate_path6: string;
  rules: RuleRelationItem[];
  ruleTextMap: Record<string, string>;
}

// 获取规则关系结果
export const fetchRuleRelationResultApi = (projectId: number | string) => {
  return axios.get<RuleRelationResponse>(`/project/${projectId}/intermediate6`);
};

// 用例生成结果项接口
export interface CaseGenerationItem {
  rule: string;
  testid: string;
  [key: string]: any; // 支持其他动态字段
}

// 用例分组接口
export interface CaseGroup {
  rule: string;
  cases: CaseGenerationItem[];
}

// 用例生成结果响应接口
export interface CaseGenerationResponse {
  project_id: number;
  result_path: string;
  groups: CaseGroup[];
}

// 获取用例生成结果
export const fetchCaseGenerationResultApi = (projectId: number | string) => {
  return axios.get<CaseGenerationResponse>(`/project/${projectId}/result`);
};

// 启动项目
export const startProjectApi = (projectId: number | string) => {
  return axios.post(`/start/${projectId}`);
};
