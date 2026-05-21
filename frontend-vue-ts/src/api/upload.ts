import service from './index'

// 上传接口类型定义
export interface UploadResponse {
  success: boolean
  message?: string
  file_record_id?: number
  redirect_url?: string
}

export interface CheckNameResponse {
  exists: boolean
  files?: Array<{
    uploader: string
    upload_time: string
  }>
}

export interface CreateProjectResponse {
  success: boolean
  message?: string
  redirect_url?: string
}

// 检查文件名是否已存在
export const checkFileName = async (filename: string) => {
  return service.post('/check_name', { filename })
}

// 上传文件
export const uploadFile = async (file: File, onProgress?: (progress: number) => void) => {
  const formData = new FormData()
  formData.append('file', file)

  return service.post('/upload_file', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    },
    onUploadProgress: (progressEvent) => {
      if (onProgress && progressEvent.total) {
        const progress = Math.round((progressEvent.loaded / progressEvent.total) * 100)
        onProgress(progress)
      }
    },
    validateStatus: () => true
  })
}

// 创建项目
export const createProjectByFile = async (data: {
  name: string
  description: string
  file_record_id: number
}) => {
  return service.post('/create_project', {
      name: data.name,
      description: data.description,
      file_id: data.file_record_id.toString()
    })
}
