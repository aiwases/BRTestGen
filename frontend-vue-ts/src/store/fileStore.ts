import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { FileRecord, DeletePreviewResponse} from '@/api/file'
import { getFileList, getDeletePreview, deleteFile , getpreviewFile} from '@/api/file'

export const useFileStore = defineStore('file', () => {
  // 状态
  const records = ref<FileRecord[]>([])
  const total = ref(0)
  const currentPage = ref(1)
  const totalPages = ref(1)
  const perPage = ref(20)
  const searchKeyword = ref('')
  const searchType = ref('filename')
  const statusFilter = ref('')

  // 预览相关
  const previewUrl = ref('')

  // 删除相关
  const deleteFileId = ref<number | null>(null)
  const deleteMessage = ref('')
  const deleteProjects = ref<DeletePreviewResponse['projects']>([])

  // 计算属性
  const hasPrev = computed(() => currentPage.value > 1)
  const hasNext = computed(() => currentPage.value < totalPages.value)
  const prevNum = computed(() => currentPage.value - 1)
  const nextNum = computed(() => currentPage.value + 1)
  const pages = computed(() => {
    const pages = []
    const start = Math.max(1, currentPage.value - 2)
    const end = Math.min(totalPages.value, currentPage.value + 2)
    for (let i = start; i <= end; i++) {
      pages.push(i)
    }
    return pages
  })

  // Actions
  const loadData = async () => {
    try {
      const params = {
        page: currentPage.value,
        per_page: perPage.value,
        keyword: searchKeyword.value || undefined,
        search_type: searchType.value || undefined,
        status: statusFilter.value || undefined
      }

      const data = await getFileList(params)

      records.value = data.data.items || []
      total.value = data.data.total || 0
      totalPages.value = data.data.pages || 1
    } catch (error) {
      console.error('加载数据失败:', error)
      throw error
    }
  }

  const performSearch = () => {
    currentPage.value = 1
    loadData()
  }

  const clearFilters = () => {
    searchKeyword.value = ''
    searchType.value = 'filename'
    statusFilter.value = ''
    currentPage.value = 1
    loadData()
  }

  const changePerPage = (newPerPage: number) => {
    perPage.value = newPerPage
    currentPage.value = 1
    loadData()
  }

  const goToPage = (page: number) => {
    if (page >= 1 && page <= totalPages.value) {
      currentPage.value = page
      loadData()
    }
  }

  const jumpToPage = (page: number) => {
    if (page >= 1 && page <= totalPages.value) {
      currentPage.value = page
      loadData()
    }
  }

  const previewFile = async (fileId: number) => {
    try {
      const response = await getpreviewFile(fileId)
      return response
    } catch (error) {
      console.error('获取文件预览失败', error)
      throw error
    }
  }
  
  const showDeleteModal = async (fileId: number, fileName: string) => {
    try {
      const data = await getDeletePreview(fileId)

      if (!data.data.success) {
        throw new Error(data.data.message || '获取项目列表失败')
      }

      deleteFileId.value = fileId
      deleteMessage.value = `您确定要删除文件 "${fileName}" 吗？`
      deleteProjects.value = data.data.projects || []
    } catch (error) {
      console.error('获取删除预览失败:', error)
      throw error
    }
  }

  const confirmDelete = async () => {
    if (!deleteFileId.value) return

    try {
      const data = await deleteFile(deleteFileId.value)

      if (data.data.success) {
        // 重置删除状态
        deleteFileId.value = null
        deleteMessage.value = ''
        deleteProjects.value = []

        // 重新加载数据
        await loadData()

        return data.data.message
      } else {
        throw new Error(data.data.message)
      }
    } catch (error) {
      console.error('删除失败:', error)
      throw error
    }
  }

  const setSearchParams = (params: {
    keyword?: string
    searchType?: string
    status?: string
    page?: number
    perPage?: number
  }) => {
    if (params.keyword !== undefined) searchKeyword.value = params.keyword
    if (params.searchType !== undefined) searchType.value = params.searchType
    if (params.status !== undefined) statusFilter.value = params.status
    if (params.page !== undefined) currentPage.value = params.page
    if (params.perPage !== undefined) perPage.value = params.perPage
  }

  return {
    // 状态
    records,
    total,
    currentPage,
    totalPages,
    perPage,
    searchKeyword,
    searchType,
    statusFilter,
    previewUrl,
    deleteFileId,
    deleteMessage,
    deleteProjects,

    // 计算属性
    hasPrev,
    hasNext,
    prevNum,
    nextNum,
    pages,

    // Actions
    loadData,
    performSearch,
    clearFilters,
    changePerPage,
    goToPage,
    jumpToPage,
    previewFile,
    showDeleteModal,
    confirmDelete,
    setSearchParams
  }
})
