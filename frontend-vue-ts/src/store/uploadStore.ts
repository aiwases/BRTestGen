import { defineStore } from 'pinia'
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { checkFileName, uploadFile, createProjectByFile } from '@/api/upload'

export const useUploadStore = defineStore('upload', () => {
  const router = useRouter()

  // 状态
  const selectedFile = ref<File | null>(null)
  const isDragOver = ref(false)
  const progress = ref(0)
  const showProgress = ref(false)
  const statusMessage = ref('')
  const statusType = ref<'info' | 'success' | 'danger'>('info')
  const isUploading = ref(false)

  // Actions
  const setSelectedFile = (file: File | null) => {
    selectedFile.value = file
    console.log('setSelectedFile', selectedFile.value)
  }

  const setDragOver = (dragOver: boolean) => {
    isDragOver.value = dragOver
  }

  const setProgress = (uploadProgress: number) => {
    progress.value = uploadProgress
    showProgress.value = uploadProgress > 0
  }

  const setStatus = (message: string, type: 'info' | 'success' | 'danger' = 'info') => {
    statusMessage.value = message
    statusType.value = type
  }

  const clearStatus = () => {
    statusMessage.value = ''
    statusType.value = 'info'
  }

  const resetUpload = () => {
    selectedFile.value = null
    isDragOver.value = false
    progress.value = 0
    showProgress.value = false
    statusMessage.value = ''
    statusType.value = 'info'
    isUploading.value = false
  }

  const validateFileName = (filename: string): boolean => {
    const baseName = filename.substring(0, filename.lastIndexOf('.')) || filename
    const forbiddenRe = /[\\\/'".]/
    if (forbiddenRe.test(baseName)) {
      alert("文件名（不含扩展名）包含非法字符：\\ / ' \" . ，请重命名后再上传。")
      return false
    }
    if (!baseName.trim()) {
      alert("文件名不能为空，请重命名后再上传。")
      return false
    }
    return true
  }

  const checkFileExists = async (filename: string): Promise<boolean> => {
    try {
      const result = await checkFileName(filename)

      if (result.data.exists) {
        let fileInfoText = "数据库中已有同名文件：\n\n"
        result.data.files?.forEach((f: { uploader: string; upload_time: string }, idx: number) => {
          fileInfoText += `${idx + 1}. 上传人：${f.uploader}，上传时间：${f.upload_time}\n`
        })
        fileInfoText += "\n是否继续上传？"

        const userConfirmed = confirm(fileInfoText)
        if (!userConfirmed) {
          return false
        }
      }
      return true
    } catch (err) {
      console.error('检查同名文件失败：', err)
      if (!confirm("检查同名文件时出现网络错误，是否仍然继续上传？")) {
        return false
      }
      return true
    }
  }

  const performUpload = async (): Promise<void> => {
    if (!selectedFile.value) return

    const filename = selectedFile.value.name

    if (!validateFileName(filename)) return

    if (!(await checkFileExists(filename))) return

    isUploading.value = true
    setStatus('文件上传中，请稍候...', 'info')

    try {
      const response = await uploadFile(selectedFile.value, (progressValue: number) => {
        setProgress(progressValue)
      })

      if (!response.data.success) {
        setStatus(response.data.message || '上传失败', 'danger')
        return
      }

      setStatus('文件上传成功！', 'success')

      // 清空上传组件状态
      resetUpload()

      // 获取文件记录ID（兼容新的接口格式）
      const fileRecordId = response.data.file?.id

      // 询问是否创建项目，如果是则让用户输入项目名称
      try {
        // 如果用户点击创建项目
        const projectName = await ElMessageBox.prompt('请输入项目名称', '项目名称', {
          distinguishCancelAndClose: true,
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          inputValue: selectedFile.value?.name.split('.')[0] || '',  // 默认使用文件名（去扩展名）
          inputPattern: /^.{1,100}$/,
          inputErrorMessage: '项目名称不能为空且长度不能超过100个字符',
        })

        // 用户输入了有效的项目名称
        if (projectName.action !== 'confirm') {
          // 用户取消了输入，返回文件列表
          router.push('/file-manage')
          return
        }

        const projectData = {
          name: projectName.value.trim(),
          description: '',
          file_record_id: fileRecordId!
        }
        console.log(projectData)

        const createResult = await createProjectByFile(projectData)

        if (createResult.data.success) {
          // 跳转到项目详情页
          router.push({ name: 'ProjectDetail', params: { id: createResult.data.project?.id || createResult.data.project_id } })
        } else {
          ElMessageBox.alert(createResult.data.message || '创建项目失败', '错误', {
            confirmButtonText: '确定',
            type: 'error'
          })
          router.push('/file-manage')
        }

      } catch (err) {
        // 用户取消了创建项目对话框
        if (err !== 'cancel') {
          console.error('创建项目失败：', err)
          ElMessageBox.alert('创建项目过程中出现错误', '错误', {
            confirmButtonText: '确定',
            type: 'error'
          })
        }
        // 返回文件列表
        router.push('/file-manage')
      }
    } catch (error) {
      console.error('上传失败：', error)
      setStatus('上传过程中出现错误。', 'danger')
    } finally {
      isUploading.value = false
    }
  }

  return {
    // 状态
    selectedFile,
    isDragOver,
    progress,
    showProgress,
    statusMessage,
    statusType,
    isUploading,

    // Actions
    setSelectedFile,
    setDragOver,
    setProgress,
    setStatus,
    clearStatus,
    resetUpload,
    performUpload
  }
})
