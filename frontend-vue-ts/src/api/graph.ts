// src/api/graph.ts
import axios from "@/api";

// 图节点接口
export interface GraphNode {
  id: string;
  type: string;
  label: string;
  raw?: {
    rule: string;
    focus?: string;
    sourceId?: string;
    text?: string;
  };
  // 确保节点不包含after/before属性
  after?: never;
  before?: never;
}

// 图边接口
export interface GraphEdge {
  source: string;
  target: string;
}

// 图数据接口
export interface GraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

// 筛选请求接口
export interface FilterRequest {
  nodes: string[];
}

// 规则关系图响应接口
export interface RuleGraphResponse {
  project_id: number;
  intermediate_path6: string;
  graph: GraphData;
}

// 筛选规则关系图
export const fetchFilterRuleGraphApi = (projectId: number | string, filter: FilterRequest = { nodes: [] }) => {
  return axios.post<RuleGraphResponse>(`/project/${projectId}/rule-filter-graph`, filter);
};
