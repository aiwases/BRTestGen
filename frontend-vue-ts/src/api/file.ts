import service from './index'

// 文件接口类型定义
export interface FileRecord {
  id: number
  filename: string
  file_type: string
  status: string
  uploaded_at: string
  upload_path: string
  user: {
    name: string
  }
}

export interface FileListResponse {
  items: FileRecord[]
  total: number
  pages: number
  page: number
  per_page: number
}

export interface DeletePreviewResponse {
  success: boolean
  message?: string
  projects: Array<{
    id: number
    name: string
    status: string
    created_at: string
    updated_at: string
  }>
}

export interface DeleteResponse {
  success: boolean
  message: string
}

// 获取文件列表
export const getFileList = async (params: {
  page?: number
  per_page?: number
  keyword?: string
  search_type?: string
  status?: string
}) => {
  return service.get('/file', { params })
}

// 预览文件
export const getpreviewFile = async (fileId: number)=> {
  return service.get(`/preview/${fileId}`, {
    responseType: 'blob' // 非常关键
  })
}


// 获取删除预览（关联项目）
export const getDeletePreview = async (fileId: number) => {
  return service.get(`/delete_preview/${fileId}`)
}

// 删除文件
export const deleteFile = async (fileId: number) => {
  return service.delete(`/delete_file/${fileId}`)
}

// 下载文件
export const downloadOriginalFile = async (projectId: number) => {
  try {
    const response = await service.get(`/file/download_original/${projectId}`, {
      responseType: 'blob'
    });

    const url = window.URL.createObjectURL(response.data);
    const link = document.createElement('a');
    link.href = url;

    link.setAttribute('download', `original_file_${projectId}.pdf`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
  } catch (error) {
    console.error('下载原文件失败:', error);
    throw error;
  }
};