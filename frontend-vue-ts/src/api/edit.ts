// src/api/edit.ts
import axios from "@/api";

// 筛选结果项接口
export interface FilterResultItem {
  id: string;
  label: string;
  text: string;
  type: string;
}

// 标注结果项接口
export interface AnnotationResultItem {
  id: string;
  text: string;
  entities: Array<{
    type: string;
    start: number;
    end: number;
  }>;
}

// 规则合成结果项接口
export interface RuleSynthesisResultItem {
  rule: string;
  sourceId: string;
  focus: string;
  if: Array<{
    field: string;
    value: string;
    type: string;
  }>;
  then: Array<{
    field: string;
    value: string;
    type: string;
  }>;
}

// Operationalize规则结果项接口
export interface OperationalizeRulesResultItem {
  rule: string;
  sourceId: string;
  focus: string;
  if: Array<{
    field: string;
    value: string;
    type: string;
  }>;
  then: Array<{
    field: string;
    value: string;
    type: string;
  }>;
}

// 更新单个筛选结果项
export const updateFilterResultItemApi = (projectId: number | string, itemId: string, data: Partial<FilterResultItem>) => {
  return axios.put(`/edit/${projectId}/intermediate2/${itemId}`, data);
};

// 更新单个标注结果项
export const updateAnnotationResultItemApi = (projectId: number | string, itemId: string, data: Partial<AnnotationResultItem>) => {
  return axios.put(`/edit/${projectId}/annotation/${itemId}`, data);
};

// 更新单个规则合成结果项
export const updateRuleSynthesisResultItemApi = (projectId: number | string, itemId: string, data: Partial<RuleSynthesisResultItem>) => {
  return axios.put(`/edit/${projectId}/rule-synthesis/${itemId}`, data);
};

// 更新单个Operationalize规则结果项
export const updateOperationalizeRulesResultItemApi = (projectId: number | string, itemId: string, data: Partial<OperationalizeRulesResultItem>) => {
  return axios.put(`/edit/${projectId}/operationalize-rules/${itemId}`, data);
};
