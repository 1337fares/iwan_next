import {
  computed,
  onBeforeUnmount,
  onMounted,
  ref,
  watch,
} from 'vue'

import {
  getInventoryItems,
  getInventorySummary,
  getItemStockDetails,
  saveItemReorderSettings,
} from '../services/inventory'

import type {
  InventoryItem,
  InventorySummary,
  StockStatus,
  ItemStockDetails,
  SaveReorderSettings,
  Warehouse,
  WarehouseStock,
  InventoryTotals,
} from '../services/inventory'

export function useInventory() {
  const summary = ref<InventorySummary | null>(null)
  const warehouses = ref<Warehouse[]>([])
  const items = ref<InventoryItem[]>([])

  const selectedItem = ref<ItemStockDetails | null>(null)
  const selectedItemWarehouses = ref<WarehouseStock[]>([])
  const selectedItemTotals = ref<InventoryTotals | null>(null)

  const search = ref('')
  const selectedWarehouse = ref('')
  const selectedStatus = ref<StockStatus | 'in_stock' | ''>('')
  const currentPage = ref(0)
  const pageSize = 20
  const totalItems = ref(0)

  const loadingSummary = ref(false)
  const loadingItems = ref(false)
  const loadingDetails = ref(false)
  const savingReorder = ref(false)

  const error = ref<string | null>(null)
  const detailsError = ref<string | null>(null)
  const reorderError = ref<string | null>(null)
  const reorderSuccess = ref<string | null>(null)

  let searchTimer: ReturnType<typeof setTimeout> | undefined
  let itemsRequestId = 0
  let detailsRequestId = 0

  const totalPages = computed(() =>
    Math.max(1, Math.ceil(totalItems.value / pageSize)),
  )

  async function loadSummary() {
    loadingSummary.value = true

    try {
      const result = await getInventorySummary()
      summary.value = result.summary
      warehouses.value = result.warehouses
    } catch (err) {
      error.value =
        err instanceof Error
          ? err.message
          : 'Unable to load inventory summary'
    } finally {
      loadingSummary.value = false
    }
  }

  async function loadItems() {
    const requestId = ++itemsRequestId

    loadingItems.value = true
    error.value = null

    try {
      const result = await getInventoryItems({
        search: search.value.trim(),
        warehouse: selectedWarehouse.value,
        stock_status: selectedStatus.value || undefined,
        limit: pageSize,
        start: currentPage.value * pageSize,
      })

      if (requestId !== itemsRequestId) return

      items.value = result.items
      totalItems.value = result.count
    } catch (err) {
      if (requestId !== itemsRequestId) return

      error.value =
        err instanceof Error
          ? err.message
          : 'Unable to load inventory items'

      items.value = []
      totalItems.value = 0
    } finally {
      if (requestId === itemsRequestId) {
        loadingItems.value = false
      }
    }
  }

  async function loadItemDetails(itemCode: string) {
    const requestId = ++detailsRequestId

    loadingDetails.value = true
    detailsError.value = null
    reorderError.value = null
    reorderSuccess.value = null

    selectedItem.value = null
    selectedItemWarehouses.value = []
    selectedItemTotals.value = null

    try {
      const result = await getItemStockDetails(itemCode)

      if (requestId !== detailsRequestId) return

      selectedItem.value = result.item
      selectedItemWarehouses.value = result.warehouses
      selectedItemTotals.value = result.totals
    } catch (err) {
      if (requestId !== detailsRequestId) return

      detailsError.value =
        err instanceof Error
          ? err.message
          : 'Unable to load item details'
    } finally {
      if (requestId === detailsRequestId) {
        loadingDetails.value = false
      }
    }
  }

  function closeDetails() {
    detailsRequestId++

    selectedItem.value = null
    selectedItemWarehouses.value = []
    selectedItemTotals.value = null

    loadingDetails.value = false
    savingReorder.value = false

    detailsError.value = null
    reorderError.value = null
    reorderSuccess.value = null
  }

  async function saveReorderLevel(settings: SaveReorderSettings) {
    savingReorder.value = true
    reorderError.value = null
    reorderSuccess.value = null

    try {
      await saveItemReorderSettings(settings)

      reorderSuccess.value = 'Reorder settings saved successfully'

      await Promise.all([
        loadItemDetails(settings.item_code),
        loadItems(),
        loadSummary(),
      ])

      return true
    } catch (err) {
      reorderError.value =
        err instanceof Error
          ? err.message
          : 'Unable to save reorder settings'

      return false
    } finally {
      savingReorder.value = false
    }
  }

  function toggleStatusFilter(status: StockStatus | 'in_stock' | '') {
    if (!status) {
      selectedStatus.value = ''
      return
    }

    selectedStatus.value =
      selectedStatus.value === status ? '' : status
  }

  function toggleWarehouseFilter(warehouse: string) {
    selectedWarehouse.value =
      selectedWarehouse.value === warehouse ? '' : warehouse
  }

  function goToPage(page: number) {
    if (page < 0 || page >= totalPages.value) return

    currentPage.value = page
    loadItems()
  }

  function refresh() {
    loadSummary()
    loadItems()
  }

  watch([search, selectedWarehouse, selectedStatus], () => {
    if (searchTimer) clearTimeout(searchTimer)

    currentPage.value = 0

    searchTimer = setTimeout(() => {
      loadItems()
    }, 350)
  })

  onMounted(() => {
    loadSummary()
    loadItems()
  })

  onBeforeUnmount(() => {
    if (searchTimer) clearTimeout(searchTimer)

    itemsRequestId++
    detailsRequestId++
  })

  return {
    summary,
    warehouses,
    items,
    search,
    selectedWarehouse,
    selectedStatus,
    toggleStatusFilter,
    toggleWarehouseFilter,
    currentPage,
    pageSize,
    totalItems,
    totalPages,
    loadingSummary,
    loadingItems,
    loadingDetails,
    savingReorder,
    error,
    detailsError,
    reorderError,
    reorderSuccess,
    selectedItem,
    selectedItemWarehouses,
    selectedItemTotals,
    loadSummary,
    loadItems,
    loadItemDetails,
    closeDetails,
    saveReorderLevel,
    goToPage,
    refresh,
  }
}
