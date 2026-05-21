<template>
  <div class="app-container">
    <!-- 搜索区域 - 顶部 -->
    <div class="search-container">
      <el-card class="ruoyi-card" shadow="never">
        <el-form :inline="true" :model="searchForm" class="ruoyi-search-form">
          <el-form-item label="搜索类型">
            <el-select v-model="fileStore.searchType" placeholder="请选择搜索类型" clearable class="ruoyi-select">
              <el-option label="按文件名" value="filename"></el-option>
              <el-option label="按上传者" value="uploader"></el-option>
            </el-select>
          </el-form-item>
          <el-form-item label="搜索内容">
            <el-input
              v-model="fileStore.searchKeyword"
              placeholder="请输入搜索内容"
              clearable
              @keyup.enter="performSearch"
              class="ruoyi-input"
            >
              <template #append>
                <el-button type="primary" @click="performSearch" plain>
                  <el-icon><Search /></el-icon>
                  搜索
                </el-button>
              </template>
            </el-input>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="performSearch" :icon="Search">
              查询
            </el-button>
            <el-button @click="clearFilters" :icon="RefreshRight">
              重置
            </el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </div>

    <!-- 文件列表表格 -->
    <div class="table-container">
      <el-card class="ruoyi-card" shadow="never">
        <template #header>
          <div class="card-header">
            <span>文件历史记录</span>
            <div class="header-actions">
              <!-- 这里可以添加顶部操作按钮 -->
            </div>
          </div>
        </template>
        <el-table
          v-loading="fileStore.loading"
          :data="records"
          stripe
          border
          style="width: 100%"
          @selection-change="handleSelectionChange"
          class="ruoyi-table"
        >
          <el-table-column type="selection" width="55" align="center"></el-table-column>
          <el-table-column prop="id" label="ID" width="80" align="center"></el-table-column>
          <el-table-column prop="filename" label="文件名" min-width="200" show-overflow-tooltip>
            <template #default="scope">
              <div class="file-name-wrapper">
                <el-icon v-if="scope.row.file_type === 'pdf'" class="file-icon text-danger"><Document /></el-icon>
                <span>{{ scope.row.filename }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="file_type" label="类型" width="100" align="center">
            <template #default="scope">
              <el-tag size="small">{{ scope.row.file_type?.toUpperCase() || '未知' }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="180" align="center">
            <template #default="scope">
              <el-tag
                v-if="scope.row.status === 'done'"
                type="success"
                size="small"
              >
                存在完成解析的项目
              </el-tag>
              <el-tag
                v-else-if="scope.row.status === 'processing'"
                type="info"
                size="small"
              >
                存在未完成解析的项目
              </el-tag>
              <el-tag
                v-else-if="scope.row.status === 'pending'"
                type="warning"
                size="small"
              >
                未创建项目
              </el-tag>
              <el-tag
                v-else
                type="info"
                size="small"
                effect="plain"
              >
                {{ scope.row.status }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="uploaded_at" label="上传时间" width="180" align="center">
            <template #default="scope">
              <span v-if="scope.row.uploaded_at" class="text-muted" :title="scope.row.uploaded_at">
                {{ formatDate(scope.row.uploaded_at) }}
              </span>
              <span v-else class="text-muted">-</span>
            </template>
          </el-table-column>
          <el-table-column prop="user.name" label="上传人" width="120" align="center">
            <template #default="scope">
              <span v-if="scope.row.user && scope.row.user.name">{{ scope.row.user.name }}</span>
              <span v-else class="text-muted">未知用户</span>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="480" align="center" fixed="right">
            <template #default="scope">
              <div class="operation-buttons">
                <!-- 预览按钮 -->
                <FilePreviewModal :file-id="scope.row.id" :file-name="scope.row.filename" />
                
                <!-- 相关项目按钮 -->
                <el-button
                  type="success"
                  size="small"
                  @click="$router.push({ name: 'ProjectManage', query: { file_id: scope.row.id } })"
                  class="ruoyi-btn"
                >
                  <el-icon><FolderOpened /></el-icon>
                  相关项目
                </el-button>
                
                <!-- 去解析按钮 -->
                <el-button
                  v-if="scope.row.status === 'pending'"
                  type="primary"
                  size="small"
                  plain
                  @click="$router.push({ name: 'create-project', query: { file_id: scope.row.id } })"
                  class="ruoyi-btn"
                >
                  <el-icon><Lightning /></el-icon>
                  去解析
                </el-button>
                
                <!-- 下载原文件按钮 -->
                <el-button
                  v-if="scope.row.upload_path"
                  type="info"
                  size="small"
                  @click="downloadFile(scope.row.id)"
                  class="ruoyi-btn"
                >
                  <el-icon><Download /></el-icon>
                  原文件
                </el-button>
                
                <!-- 删除按钮 -->
                <FileDeleteModal :file-id="scope.row.id" :file-name="scope.row.filename" />
              </div>
            </template>
          </el-table-column>
        </el-table>

        <!-- 分页 -->
        <div class="ruoyi-pagination-container">
          <el-pagination
            v-if="records.length > 0"
            background
            layout="total, sizes, prev, pager, next, jumper"
            :total="total"
            :page-size="perPage"
            :current-page="currentPage"
            :page-sizes="[10, 20, 30, 50]"
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          ></el-pagination>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useFileStore } from '@/store/fileStore'
import { downloadOriginalFile } from '@/api/file'
import { Search, Refresh, Document, FolderOpened, Lightning, Download, Delete, RefreshRight } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import FileDeleteModal from '@/layouts/fileManage/FileDeleteModal.vue'
import FilePreviewModal from '@/layouts/fileManage/FilePreviewModal.vue'

// 使用 Pinia store
const fileStore = useFileStore()

// 路由和路由器
const route = useRoute()
const router = useRouter()

// 搜索表单
const searchForm = ref({})

// 选择的行
const multipleSelection = ref([])

// 每页显示条数
const perPage = ref(20)

// 计算属性 - 从 store 获取
const records = computed(() => fileStore.records)
const total = computed(() => fileStore.total)
const currentPage = computed(() => fileStore.currentPage)
const totalPages = computed(() => fileStore.totalPages)

// 初始化
onMounted(() => {
  // 从URL参数初始化状态
  const query = route.query
  const perPageValue = parseInt(query.per_page as string) || 20
  perPage.value = perPageValue

  fileStore.setSearchParams({
    keyword: query.keyword as string || '',
    searchType: query.search_type as string || 'filename',
    status: query.status as string || '',
    page: parseInt(query.page as string) || 1,
    perPage: perPageValue
  })

  // 加载数据
  fileStore.loadData()
})

// 监听路由变化
watch(() => route.query, () => {
  const query = route.query
  const perPageValue = parseInt(query.per_page as string) || 20
  perPage.value = perPageValue

  fileStore.setSearchParams({
    keyword: query.keyword as string || '',
    searchType: query.search_type as string || 'filename',
    status: query.status as string || '',
    page: parseInt(query.page as string) || 1,
    perPage: perPageValue
  })
  fileStore.loadData()
})

// 工具函数
const formatDate = (dateStr: string) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 搜索功能
const performSearch = () => {
  fileStore.performSearch()
  updateQuery({
    keyword: fileStore.searchKeyword,
    search_type: fileStore.searchType,
    page: 1
  })
}

const clearFilters = () => {
  fileStore.clearFilters()
  updateQuery({
    keyword: '',
    search_type: 'filename',
    status: '',
    page: 1
  })
}

// 分页功能
const handleSizeChange = (size: number) => {
  perPage.value = size
  fileStore.changePerPage(size)
  updateQuery({ per_page: size, page: 1 })
}

const handleCurrentChange = (current: number) => {
  fileStore.goToPage(current)
  updateQuery({ page: current })
}

// 文件下载功能
const downloadFile = async (fileId: number) => {
  try {
    await downloadOriginalFile(fileId)
  } catch (error) {
    console.error('下载文件失败:', error)
    ElMessage.error('下载失败，请重试')
  }
}

// 选择行变化
const handleSelectionChange = (selection: any[]) => {
  multipleSelection.value = selection
}

// 更新路由查询参数
const updateQuery = (params: Record<string, any>) => {
  const query = { ...route.query, ...params }
  // 移除空值
  Object.keys(query).forEach(key => {
    if (!query[key]) delete query[key]
  })
  router.push({ query })
}



</script>



<style scoped>
.app-container {
  padding: 20px;
  min-height: calc(100vh - 60px);
  background-color: #f5f7fa;
  width: 100%;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.breadcrumb-container {
  width: 100%;
}

.search-container {
  width: 100%;
}

.ruoyi-card {
  background-color: #fff;
  border-radius: 4px;
  border: 1px solid #ebeef5;
}

.ruoyi-search-form {
  padding: 15px;
  width: 100%;
  box-sizing: border-box;
}

.ruoyi-input, .ruoyi-select {
  width: 200px;
  margin-right: 15px;
}

.table-container {
  flex: 1;
  width: 100%;
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.table-container .el-card {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.table-container .el-card__body {
  padding: 0;
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.ruoyi-pagination-container {
  padding: 15px 20px;
  background-color: #fff;
  border-radius: 0 0 4px 4px;
  border-top: 1px solid #ebeef5;
  flex-shrink: 0;
  display: flex;
  justify-content: flex-end;
  align-items: center;
}

.ruoyi-pagination-container .el-pagination {
  margin: 0;
}

.file-name-wrapper {
  display: flex;
  align-items: center;
  gap: 8px;
}

.file-icon {
  font-size: 16px;
  color: #ff6b6b;
}

.operation-buttons {
  display: flex;
  gap: 5px;
  flex-wrap: nowrap;
  justify-content: center;
  align-items: center;
  white-space: nowrap;
}

.ruoyi-btn {
    margin-bottom: 4px;
    min-width: 75px;
    border-radius: 4px;
    font-size: 11px;
    padding: 4px 8px;
    margin-right: 4px;
}

/* 表格样式 */
.ruoyi-table {
  border-radius: 4px;
}

.ruoyi-table th {
  background-color: #f5f7fa;
  font-weight: 500;
  color: #303133;
  border-bottom: 1px solid #e4e7ed;
}

.ruoyi-table td {
  border-bottom: 1px solid #ebeef5;
  color: #606266;
}

.ruoyi-table tr:hover {
  background-color: #f5f7fa;
}

/* 表格样式 */
:deep(.el-table) {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border-radius: 4px;
  border: 1px solid #ebeef5;
}

:deep(.el-table__header-wrapper) {
  background-color: #f5f7fa;
}

:deep(.el-table__header-wrapper th) {
  font-weight: 500;
  background-color: #f5f7fa;
  color: #303133;
  border-bottom: 1px solid #e4e7ed;
}

:deep(.el-table__body-wrapper) {
  overflow-x: auto;
  flex: 1;
}

:deep(.el-table__row) {
  height: 50px;
}

:deep(.el-table__row:hover) {
  background-color: #f5f7fa !important;
}

:deep(.el-table__cell) {
  border-bottom: 1px solid #ebeef5;
  color: #606266;
  padding: 12px 10px;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .app-container {
    padding: 10px;
  }
  
  .ruoyi-pagination-container {
    justify-content: center;
  }
  
  .ruoyi-input, .ruoyi-select {
    width: 160px;
    margin-right: 10px;
  }
  
  .operation-buttons {
    flex-direction: column;
    align-items: center;
  }
  
  .ruoyi-btn {
    margin-right: 0;
    margin-bottom: 8px;
    width: 100%;
  }
}
</style>
